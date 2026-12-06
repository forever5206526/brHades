"""翻譯進度檢查點；完成項目以正式快取為準。"""
from __future__ import annotations

import json
import os
from pathlib import Path
from datetime import datetime, timezone


def new_state() -> dict:
    return {
        "version": 2,
        "target": "zh-TW",
        "completed_units": 0,
        "completed_segments": 0,
        "failed_segments": 0,
        "skipped_segments": 0,
        "last_batch": 0,
        "last_error": "",
        "last_run": "",
        "failed_samples": [],
    }


def load_state(path: Path) -> dict:
    if not path.exists():
        return new_state()
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(state, dict) or state.get("target") != "zh-TW":
            return new_state()
        defaults = new_state()
        defaults.update(state)
        return defaults
    except (OSError, ValueError, TypeError):
        return new_state()


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    state["last_run"] = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    temporary = path.with_suffix(path.suffix + ".tmp")
    payload = json.dumps(state, ensure_ascii=False, indent=2)
    with temporary.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(payload)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(path)


def add_failed_sample(
    state: dict,
    source: str,
    reason: str,
    translated: str = "",
) -> None:
    sample = {"source": source[:300], "reason": reason[:300]}
    if translated:
        sample["translated"] = translated[:500]
    samples = state.setdefault("failed_samples", [])
    if len(samples) < 100:
        samples.append(sample)

    # Keep a rolling diagnostic window so old failures do not hide new causes.
    recent = state.setdefault("recent_failed_samples", [])
    recent.append(sample)
    del recent[:-50]
