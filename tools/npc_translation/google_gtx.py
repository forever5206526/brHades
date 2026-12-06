"""免費 Google gtx 翻譯用戶端；不使用 API Key 或付費服務。"""
from __future__ import annotations

import random
import re
import time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from math import ceil
from typing import Callable, Iterable

import requests


ENDPOINT = "https://translate.googleapis.com/translate_a/single"
TARGET = "zh-TW"
MAX_RETRY_WAIT_SECONDS = 900.0
RETRY_LOG_INTERVAL_SECONDS = 15.0


def calculate_retry_wait(
    status_code: int,
    attempt: int,
    retry_after: str = "",
    now: datetime | None = None,
) -> float:
    """Calculate bounded backoff for Retry-After seconds or HTTP dates."""
    if status_code == 429:
        fallback = min(MAX_RETRY_WAIT_SECONDS, 60.0 * (2.0 ** min(attempt, 4)))
    else:
        fallback = min(120.0, 2.0 ** (min(attempt, 5) + 1) * 2.0)

    requested: float | None = None
    value = retry_after.strip()
    if value:
        if value.isdigit():
            requested = float(value)
        else:
            try:
                retry_time = parsedate_to_datetime(value)
                if retry_time.tzinfo is None:
                    retry_time = retry_time.replace(tzinfo=timezone.utc)
                current = now or datetime.now(timezone.utc)
                if current.tzinfo is None:
                    current = current.replace(tzinfo=timezone.utc)
                requested = max(0.0, (retry_time - current).total_seconds())
            except (TypeError, ValueError, OverflowError):
                requested = None

    return min(
        MAX_RETRY_WAIT_SECONDS,
        max(fallback, requested if requested is not None else 0.0),
    )

_PROTECTED = re.compile(
    r"</?[^>]+>"
    r"|\^[A-Fa-f0-9]{6}"
    r"|%[-+#0 ]*\d*(?:\.\d+)?\$?[A-Za-z]"
    r"|%%"
    r"|\$\([^)]*\)"
    r"|\$\{[^}]*\}"
    r"|\{[A-Za-z0-9_.-]+\}"
    r"|\|"
    r"|\r\n|\r|\n|\t"
)


class GoogleGtxError(RuntimeError):
    pass


class GoogleGtxClient:
    def __init__(
        self,
        target: str = TARGET,
        delay: float = 1.2,
        retries: int = 5,
        timeout: tuple[int, int] = (10, 30),
        status_callback: Callable[[dict], None] | None = None,
        max_rate_limit_retries: int = 1,
    ) -> None:
        if target != TARGET:
            raise ValueError("HadePanda NPC 翻譯目標固定為 zh-TW")
        self.target = target
        self.delay = max(0.0, delay)
        self.retries = max(1, retries)
        self.timeout = timeout
        self.status_callback = status_callback
        # Do not let a free upstream 429 stall server startup indefinitely.
        # One delayed retry is allowed; a second 429 checkpoints and returns control.
        self.max_rate_limit_retries = max(0, max_rate_limit_retries)
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 Chrome/120 Safari/537.36"
            )
        })
        self.last_request = 0.0

    def close(self) -> None:
        self.session.close()

    def _notify_status(self, status: dict) -> None:
        if self.status_callback is not None:
            self.status_callback(status)

    def _throttle(self) -> None:
        elapsed = time.monotonic() - self.last_request
        if elapsed < self.delay:
            time.sleep(self.delay - elapsed)

    def _wait_with_progress(self, seconds: float, attempt: int, status_code: int) -> None:
        remaining = max(0.0, min(MAX_RETRY_WAIT_SECONDS, seconds))
        print(
            f"Google gtx \u56de\u50b3 HTTP {status_code}\uff0c\u7b2c {attempt} \u6b21\u7b49\u5f85 "
            f"{ceil(remaining)} \u79d2\u5f8c\u91cd\u8a66\uff1b\u55ae\u6b21\u7b49\u5f85\u4e0a\u9650\u70ba "
            f"{int(MAX_RETRY_WAIT_SECONDS)} \u79d2\u3002",
            flush=True,
        )
        while remaining > 0:
            interval = min(RETRY_LOG_INTERVAL_SECONDS, remaining)
            time.sleep(interval)
            remaining -= interval
            if remaining > 0:
                print(
                    f"Google gtx \u9650\u6d41\u7b49\u5f85\u4e2d\uff0c\u7d04\u5269 {ceil(remaining)} \u79d2\u3002",
                    flush=True,
                )

    def _request(self, text: str) -> str:
        if not text.strip():
            return text

        params = {
            "client": "gtx",
            "sl": "auto",
            "tl": self.target,
            "dt": "t",
            "q": text,
        }
        transient_attempt = 0
        rate_limit_attempt = 0

        while True:
            self._throttle()
            try:
                response = self.session.post(
                    ENDPOINT,
                    data=params,
                    timeout=self.timeout,
                )
            except requests.RequestException as exc:
                if transient_attempt >= self.retries:
                    raise GoogleGtxError(
                        f"\u514d\u8cbb Google gtx \u7db2\u8def\u8acb\u6c42\u5931\u6557\uff1a{exc}"
                    ) from exc
                wait = min(60.0, 2.0 ** (min(transient_attempt, 5) + 1))
                transient_attempt += 1
                print(
                    f"Google gtx \u7db2\u8def\u66ab\u6642\u7570\u5e38\uff0c{wait:.0f} \u79d2\u5f8c\u91cd\u8a66"
                    f"\uff08{transient_attempt}/{self.retries}\uff09\u3002",
                    flush=True,
                )
                time.sleep(wait + random.uniform(0.1, 0.5))
                continue

            self.last_request = time.monotonic()
            status_code = response.status_code

            if status_code == 429:
                retry_after = response.headers.get("Retry-After", "")
                response.close()
                if rate_limit_attempt >= self.max_rate_limit_retries:
                    self._notify_status({
                        "state": "rate_limited",
                        "http_status": status_code,
                        "attempt": rate_limit_attempt + 1,
                        "wait_seconds": 0,
                    })
                    raise GoogleGtxError(
                        "免費 Google gtx 持續回傳 HTTP 429；已停止本次翻譯並保留進度，"
                        "避免無限等待。稍後可由啟動流程安全續翻。"
                    )
                wait = min(60.0, calculate_retry_wait(
                    status_code,
                    rate_limit_attempt,
                    retry_after,
                ))
                rate_limit_attempt += 1
                self._notify_status({
                    "state": "waiting",
                    "http_status": status_code,
                    "attempt": rate_limit_attempt,
                    "wait_seconds": ceil(wait),
                })
                self._wait_with_progress(wait, rate_limit_attempt, status_code)
                # HTTP 429 is retried independently from ordinary transient errors.
                continue

            if status_code >= 500:
                response.close()
                if transient_attempt >= self.retries:
                    raise GoogleGtxError(
                        f"\u514d\u8cbb Google gtx \u670d\u52d9\u66ab\u6642\u7121\u6cd5\u4f7f\u7528\uff08HTTP {status_code}\uff09"
                    )
                wait = calculate_retry_wait(status_code, transient_attempt)
                transient_attempt += 1
                print(
                    f"Google gtx \u670d\u52d9\u66ab\u6642\u7570\u5e38\uff08HTTP {status_code}\uff09\uff0c"
                    f"{wait:.0f} \u79d2\u5f8c\u91cd\u8a66\uff08{transient_attempt}/{self.retries}\uff09\u3002",
                    flush=True,
                )
                time.sleep(wait + random.uniform(0.1, 0.5))
                continue

            try:
                response.raise_for_status()
                payload = response.json()
            except (requests.RequestException, ValueError) as exc:
                response.close()
                if transient_attempt >= self.retries:
                    raise GoogleGtxError(
                        f"\u514d\u8cbb Google gtx \u56de\u61c9\u8655\u7406\u5931\u6557\uff1a{exc}"
                    ) from exc
                wait = min(60.0, 2.0 ** (min(transient_attempt, 5) + 1))
                transient_attempt += 1
                print(
                    f"Google gtx \u56de\u61c9\u66ab\u6642\u7570\u5e38\uff0c{wait:.0f} \u79d2\u5f8c\u91cd\u8a66"
                    f"\uff08{transient_attempt}/{self.retries}\uff09\u3002",
                    flush=True,
                )
                time.sleep(wait + random.uniform(0.1, 0.5))
                continue
            finally:
                response.close()

            fragments = payload[0] if isinstance(payload, list) and payload else None
            if not isinstance(fragments, list):
                raise GoogleGtxError("Google gtx \u56de\u50b3\u683c\u5f0f\u4e0d\u7b26\u5408\u9810\u671f")

            translated = "".join(
                item[0]
                for item in fragments
                if isinstance(item, list)
                and item
                and isinstance(item[0], str)
            )
            if rate_limit_attempt:
                self._notify_status({
                    "state": "recovered",
                    "http_status": 429,
                    "attempts": rate_limit_attempt,
                    "wait_seconds": 0,
                })
            return translated

    @staticmethod
    def _mask(text: str, prefix: str) -> tuple[str, list[tuple[str, str]]]:
        tokens: list[tuple[str, str]] = []

        def replace(match: re.Match[str]) -> str:
            marker = f"ZXQHPQ{prefix}_{len(tokens):04d}QZX"
            tokens.append((marker, match.group(0)))
            return marker

        return _PROTECTED.sub(replace, text), tokens

    @staticmethod
    def _restore(text: str, tokens: list[tuple[str, str]]) -> str | None:
        for marker, original in tokens:
            if text.count(marker) != 1:
                return None
            text = text.replace(marker, original)
        return text

    def _translate_single(self, text: str) -> str:
        masked, tokens = self._mask(text, "SINGLE")
        translated = self._request(masked)
        restored = self._restore(translated, tokens)
        if restored is not None:
            return restored

        # If the endpoint altered a protected marker, translate only the
        # ordinary text fragments and retain every protected token verbatim.
        pieces: list[str] = []
        cursor = 0
        for match in _PROTECTED.finditer(text):
            if match.start() > cursor:
                pieces.append(self._request(text[cursor:match.start()]))
            pieces.append(match.group(0))
            cursor = match.end()
        if cursor < len(text):
            pieces.append(self._request(text[cursor:]))
        return "".join(pieces) if pieces else text

    def translate_batch(self, texts: Iterable[str]) -> list[str]:
        values = list(texts)
        if not values:
            return []
        return self._translate_batch(values, depth=0)

    def _translate_batch(self, values: list[str], depth: int) -> list[str]:
        masked_items: list[str] = []
        token_sets: list[list[tuple[str, str]]] = []

        for index, value in enumerate(values):
            masked, tokens = self._mask(value, f"B{index:04d}")
            masked_items.append(masked)
            token_sets.append(tokens)

        combined = "\n\n".join(masked_items)
        translated = self._request(combined)
        parts = translated.split("\n\n")

        if len(parts) != len(values):
            if len(values) == 1:
                return [self._translate_single(values[0])]
            if depth >= 8:
                midpoint = len(values) // 2
            else:
                midpoint = max(1, len(values) // 2)
            return (
                self._translate_batch(values[:midpoint], depth + 1)
                + self._translate_batch(values[midpoint:], depth + 1)
            )

        results: list[str] = []
        for original, part, tokens in zip(values, parts, token_sets):
            restored = self._restore(part.strip(), tokens)
            if restored is None:
                results.append(self._translate_single(original))
            else:
                results.append(restored)
        return results
