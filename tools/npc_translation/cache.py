"""與 map.cpp 相容的 UTF-8 NPC 快取讀寫。"""
from __future__ import annotations

import os
from pathlib import Path


TARGET = "zh-TW"


def escape_field(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace("|", "\\p")
        .replace("\n", "\\n")
        .replace("\r", "\\r")
    )


def unescape_field(value: str) -> str:
    output: list[str] = []
    pos = 0
    while pos < len(value):
        if value[pos] != "\\" or pos + 1 >= len(value):
            output.append(value[pos])
            pos += 1
            continue

        pos += 1
        escaped = value[pos]
        mapping = {"\\": "\\", "p": "|", "n": "\n", "r": "\r"}
        if escaped in mapping:
            output.append(mapping[escaped])
        else:
            output.extend(("\\", escaped))
        pos += 1
    return "".join(output)


class TranslationCache:
    def __init__(self, path: Path, target: str = TARGET) -> None:
        if target != TARGET:
            raise ValueError("NPC 快取只允許 zh-TW")
        self.path = path
        self.target = target
        self.entries: dict[str, str] = {}

    def load(self) -> int:
        self.entries.clear()
        if not self.path.exists():
            return 0

        with self.path.open("r", encoding="utf-8", newline="") as handle:
            for raw_line in handle:
                line = raw_line.rstrip("\r\n")
                parts = line.split("|", 2)
                if len(parts) != 3 or parts[1] != self.target:
                    continue
                source = unescape_field(parts[0])
                translated = unescape_field(parts[2])
                self.entries[source] = translated
        return len(self.entries)

    def append(self, rows: list[tuple[str, str]]) -> int:
        changed = [
            (source, translated)
            for source, translated in rows
            if source and translated and self.entries.get(source) != translated
        ]
        if not changed:
            return 0

        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="\n") as handle:
            for source, translated in changed:
                handle.write(
                    f"{escape_field(source)}|{self.target}|{escape_field(translated)}\n"
                )
            handle.flush()
            os.fsync(handle.fileno())

        for source, translated in changed:
            self.entries[source] = translated
        return len(changed)

    def get(self, source: str) -> str | None:
        return self.entries.get(source)
