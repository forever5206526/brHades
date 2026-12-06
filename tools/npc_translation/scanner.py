"""掃描 NPC 腳本並建立可與 C++ 快取鍵對應的翻譯單位。"""
from __future__ import annotations

from dataclasses import dataclass, field
import ctypes
import locale
from pathlib import Path
import re
import sys

from .parser import parse_dialogue, parse_npc_names


_CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
_JAPANESE = re.compile(r"[\u3040-\u30ff]")
_KOREAN = re.compile(r"[\uac00-\ud7af]")
_LATIN_WORD = re.compile(r"[A-Za-z]{2,}")
_MARKUP = re.compile(
    r"</?[^>]+>"
    r"|\^[A-Fa-f0-9]{6}"
    r"|%[-+#0 ]*\d*(?:\.\d+)?\$?[A-Za-z]"
    r"|%%"
    r"|\$\([^)]*\)"
    r"|\$\{[^}]*\}"
    r"|\{[A-Za-z0-9_.-]+\}"
)


@dataclass
class TranslationUnit:
    kind: str
    key: str
    segments: tuple[str, ...]
    files: set[str] = field(default_factory=set)
    lines: set[int] = field(default_factory=set)


@dataclass
class ScanResult:
    files_scanned: int = 0
    occurrences: int = 0
    units: dict[str, TranslationUnit] = field(default_factory=dict)
    unsupported_files: list[str] = field(default_factory=list)
    unreadable_files: list[str] = field(default_factory=list)


def system_codepage() -> int | None:
    if sys.platform == "win32":
        try:
            return int(ctypes.windll.kernel32.GetACP())
        except Exception:
            return None
    encoding = locale.getpreferredencoding(False).lower().replace("-", "")
    aliases = {
        "utf8": 65001,
        "big5": 950,
        "cp950": 950,
        "gbk": 936,
        "cp936": 936,
        "cp932": 932,
        "shiftjis": 932,
        "euckr": 949,
        "cp949": 949,
        "cp1250": 1250,
        "cp1251": 1251,
        "cp1252": 1252,
        "cp1253": 1253,
        "cp1254": 1254,
        "cp1255": 1255,
        "cp1256": 1256,
        "cp1257": 1257,
        "cp1258": 1258,
        "cp874": 874,
    }
    return aliases.get(encoding)


def decode_npc_file(path: Path, acp: int | None) -> tuple[str | None, str, bool]:
    raw = path.read_bytes()

    if raw.startswith(b"\xef\xbb\xbf"):
        try:
            return raw.decode("utf-8-sig"), "utf-8-bom", True
        except UnicodeDecodeError:
            return None, "invalid-utf8-bom", False

    if raw.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        try:
            return raw.decode("utf-32"), "utf-32", True
        except UnicodeDecodeError:
            return None, "invalid-utf32", False

    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        try:
            return raw.decode("utf-16"), "utf-16", True
        except UnicodeDecodeError:
            return None, "invalid-utf16", False

    try:
        return raw.decode("utf-8"), "utf-8", True
    except UnicodeDecodeError:
        pass

    if acp:
        try:
            encoding = f"cp{acp}"
            return raw.decode(encoding), encoding, True
        except (UnicodeDecodeError, LookupError):
            pass

    # Legacy source files remain byte-preserved by npc.cpp. map_get_translate
    # tries these code pages when it builds the UTF-8 cache lookup key.
    for encoding in ("cp950", "cp949", "cp932", "cp936", "cp1252"):
        try:
            return raw.decode(encoding), encoding, True
        except (UnicodeDecodeError, LookupError):
            continue

    return None, "unknown", False


def should_translate(text: str, kind: str = "mes") -> bool:
    if not text or not text.strip():
        return False
    if kind == "mes" and text.startswith("["):
        return False

    visible = _MARKUP.sub("", text)
    visible = visible.replace("\r", "").replace("\n", "").replace("\t", "")
    if not any(char.isalpha() for char in visible):
        return False

    # Chinese text is already in the requested target language. Japanese and
    # Korean contain CJK characters too, but must still be translated.
    if _CJK.search(visible) and not (_JAPANESE.search(visible) or _KOREAN.search(visible)):
        # Mixed Chinese/English dialogue may still contain untranslated words.
        if not _LATIN_WORD.search(visible):
            return False

    return True


def scan_npc(npc_root: Path, project_root: Path) -> ScanResult:
    result = ScanResult()
    acp = system_codepage()

    for path in sorted(npc_root.rglob("*.txt")):
        if not path.is_file():
            continue
        result.files_scanned += 1
        relative = str(path.relative_to(project_root)).replace("\\", "/")

        try:
            text, encoding, runtime_compatible = decode_npc_file(path, acp)
        except OSError:
            result.unreadable_files.append(relative)
            continue

        if text is None:
            result.unreadable_files.append(relative)
            continue
        if not runtime_compatible:
            result.unsupported_files.append(f"{relative} ({encoding})")
            continue

        parsed_entries = parse_dialogue(text) + parse_npc_names(text)
        for dialogue in parsed_entries:
            result.occurrences += 1
            key = dialogue.text
            unit = result.units.get(key)
            segments = tuple(key.split(":")) if dialogue.kind == "menu" else (key,)

            if unit is None:
                unit = TranslationUnit(dialogue.kind, key, segments)
                result.units[key] = unit
            elif dialogue.kind == "menu" and unit.kind != "menu":
                unit.kind = "menu"
                unit.segments = segments
            elif dialogue.kind == "npc_name" and unit.kind == "mes":
                unit.kind = "npc_name"

            unit.files.add(relative)
            unit.lines.add(dialogue.line)

    return result
