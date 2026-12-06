"""翻譯結果驗證，避免破壞 NPC 格式與選單結構。"""
from __future__ import annotations

import ctypes
import re
import sys
import unicodedata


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
_LEFTOVER_MARKER = re.compile(r"ZXQHPQ[A-Za-z0-9_]+QZX")


def _system_codepage() -> int | None:
    if sys.platform != "win32":
        return None
    try:
        return int(ctypes.windll.kernel32.GetACP())
    except Exception:
        return None


def normalize_translation_for_system_encoding(translated: str) -> str:
    """Remove invisible Unicode format controls that legacy ACP parsers cannot encode."""
    return "".join(
        char
        for char in translated
        if unicodedata.category(char) != "Cf"
        and not (0xFE00 <= ord(char) <= 0xFE0F)
        and not (0xE0100 <= ord(char) <= 0xE01EF)
    )


def validate_translation(source: str, translated: str, kind: str = "mes") -> tuple[bool, str]:
    if not translated or not translated.strip():
        return False, "翻譯結果為空"

    if _LEFTOVER_MARKER.search(translated):
        return False, "翻譯結果殘留保護標記"

    source_tokens = _PROTECTED.findall(source)
    translated_tokens = _PROTECTED.findall(translated)
    if source_tokens != translated_tokens:
        return False, "顏色碼、標籤、變數或換行格式不一致"

    if kind == "menu" and source.count(":") != translated.count(":"):
        return False, "選單分隔符號數量改變"

    if "\x00" in translated:
        return False, "翻譯結果含有空字元"

    codepage = _system_codepage()
    if codepage:
        try:
            translated.encode(f"cp{codepage}", errors="strict")
        except UnicodeEncodeError as exc:
            unsupported = []
            for char in translated[exc.start:exc.end]:
                label = unicodedata.name(char, "UNKNOWN")
                item = f"U+{ord(char):04X} {label}"
                if item not in unsupported:
                    unsupported.append(item)
            detail = "、".join(unsupported[:8])
            if len(unsupported) > 8:
                detail += f" 等 {len(unsupported)} 種"
            return False, (
                f"翻譯包含 Windows 字碼頁 {codepage} 無法表示的字元：{detail}"
            )

    return True, ""
