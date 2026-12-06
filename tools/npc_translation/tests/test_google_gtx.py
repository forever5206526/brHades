import unittest
import io
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from email.utils import format_datetime

from tools.npc_translation.google_gtx import (
    GoogleGtxClient,
    calculate_retry_wait,
)


class FakeResponse:
    def __init__(self, status_code, payload=None, headers=None):
        self.status_code = status_code
        self.payload = payload
        self.headers = headers or {}
        self.closed = False

    def json(self):
        return self.payload

    def raise_for_status(self):
        if self.status_code >= 400:
            from requests import HTTPError
            raise HTTPError(f"HTTP {self.status_code}")

    def close(self):
        self.closed = True


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.headers = {}

    def post(self, *args, **kwargs):
        return self.responses.pop(0)

    def close(self):
        pass


class RetryAfterTests(unittest.TestCase):
    def test_numeric_retry_after_is_capped_at_15_minutes(self):
        self.assertEqual(calculate_retry_wait(429, 0, "999999"), 900.0)

    def test_http_date_retry_after_is_supported(self):
        now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
        future = format_datetime(now + timedelta(seconds=120), usegmt=True)
        self.assertEqual(calculate_retry_wait(429, 0, future, now), 120.0)

    def test_expired_http_date_uses_backoff(self):
        now = datetime(2026, 12, 5, 12, 0, tzinfo=timezone.utc)
        past = format_datetime(now - timedelta(seconds=30), usegmt=True)
        self.assertEqual(calculate_retry_wait(429, 0, past, now), 60.0)

    def test_wait_status_is_traditional_chinese_and_visible(self):
        client = GoogleGtxClient(delay=0, retries=1)
        output = io.StringIO()
        try:
            with redirect_stdout(output):
                client._wait_with_progress(0, 1, 429)
        finally:
            client.close()
        self.assertIn("\u56de\u50b3 HTTP 429", output.getvalue())
        self.assertNotIn("?", output.getvalue())

    def test_429_stops_after_one_retry_when_service_stays_limited(self):
        first = FakeResponse(429)
        second = FakeResponse(429)
        client = GoogleGtxClient(delay=0, retries=1, max_rate_limit_retries=1)
        client.session.close()
        client.session = FakeSession([first, second])
        waits = []
        statuses = []
        client.status_callback = statuses.append
        client._wait_with_progress = lambda seconds, attempt, status: waits.append(
            (seconds, attempt, status)
        )
        try:
            with self.assertRaisesRegex(RuntimeError, "持續回傳 HTTP 429"):
                client._request("Hello")
        finally:
            client.close()
        self.assertEqual(len(waits), 1)
        self.assertEqual(statuses[-1]["state"], "rate_limited")
        self.assertTrue(first.closed)
        self.assertTrue(second.closed)

    def test_429_retries_until_service_recovers(self):
        first = FakeResponse(429, headers={"Retry-After": "75"})
        second = FakeResponse(200, payload=[[["??", None, None]]])
        client = GoogleGtxClient(delay=0, retries=1)
        client.session.close()
        client.session = FakeSession([first, second])
        waits = []
        statuses = []
        client.status_callback = statuses.append
        client._wait_with_progress = lambda seconds, attempt, status: waits.append(
            (seconds, attempt, status)
        )
        try:
            self.assertEqual(client._request("Hello"), "??")
        finally:
            client.close()
        self.assertEqual(waits, [(75.0, 1, 429)])
        self.assertEqual([item["state"] for item in statuses], ["waiting", "recovered"])
        self.assertEqual(statuses[0]["wait_seconds"], 60)
        self.assertTrue(first.closed)
        self.assertTrue(second.closed)


if __name__ == "__main__":
    unittest.main()
