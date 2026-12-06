"""安全解析 rAthena NPC 腳本中的靜態 mes/menu 文字。"""
from __future__ import annotations

from dataclasses import dataclass
from bisect import bisect_right
import re


_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


@dataclass(frozen=True)
class Dialogue:
    kind: str
    text: str
    line: int


_SCRIPT_DECLARATION = re.compile(
    r"^[ 	]*(?:[^,\s]+[ 	]*,[ 	]*-?\d+[ 	]*,[ 	]*-?\d+[ 	]*,[ 	]*-?\d+|-[ 	]*)"
    r"[ 	]+script[ 	]+(.+?)[ 	]+(?:-?\d+|[A-Za-z_][A-Za-z0-9_]*)[ 	]*,[ 	]*\{",
    re.IGNORECASE | re.MULTILINE,
)


def parse_npc_names(source: str) -> list[Dialogue]:
    """?? NPC ???? script ????????????????"""
    found: list[Dialogue] = []
    line_starts = [0]
    line_starts.extend(index + 1 for index, char in enumerate(source) if char == "\n")
    cleaned = _strip_comments(source)
    for match in _SCRIPT_DECLARATION.finditer(cleaned):
        raw_name = match.group(1).strip()
        value = _exact_string_argument(raw_name)
        if value is None:
            value = raw_name
        # npc_parsename() treats the portion after :: as the internal unique
        # event name. Only the portion before :: is shown to players.
        value = value.split("::", 1)[0].strip()
        if value:
            found.append(Dialogue("npc_name", value, bisect_right(line_starts, match.start())))
    return found


def _skip_comment(source: str, pos: int) -> int:
    if source.startswith("//", pos):
        end = source.find("\n", pos + 2)
        return len(source) if end < 0 else end
    if source.startswith("/*", pos):
        end = source.find("*/", pos + 2)
        return len(source) if end < 0 else end + 2
    return pos


def _skip_trivia(source: str, pos: int) -> int:
    while pos < len(source):
        if source[pos].isspace():
            pos += 1
            continue
        end = _skip_comment(source, pos)
        if end != pos:
            pos = end
            continue
        break
    return pos


def _read_quoted(source: str, pos: int) -> tuple[str, int] | None:
    if pos >= len(source) or source[pos] != '"':
        return None

    pos += 1
    output: list[str] = []
    simple = {
        "a": "\a",
        "b": "\b",
        "f": "\f",
        "n": "\n",
        "r": "\r",
        "t": "\t",
        "v": "\v",
        "\\": "\\",
        '"': '"',
        "'": "'",
        "?": "?",
    }

    while pos < len(source):
        char = source[pos]
        if char == '"':
            return "".join(output), pos + 1
        if char in "\r\n":
            return None
        if char != "\\":
            output.append(char)
            pos += 1
            continue

        pos += 1
        if pos >= len(source):
            return None
        escaped = source[pos]

        if escaped in simple:
            output.append(simple[escaped])
            pos += 1
            continue

        if escaped == "x":
            pos += 1
            start = pos
            while pos < len(source) and source[pos] in "0123456789abcdefABCDEF":
                pos += 1
            if start == pos:
                output.append("x")
            else:
                output.append(chr(int(source[start:pos], 16) & 0xFF))
            continue

        if escaped in "01234567":
            start = pos
            pos += 1
            while pos < len(source) and pos - start < 3 and source[pos] in "01234567":
                pos += 1
            output.append(chr(int(source[start:pos], 8) & 0xFF))
            continue

        # Match the server parser's C-style unescape behavior for unknown escapes.
        output.append(escaped)
        pos += 1

    return None


def _strip_comments(source: str) -> str:
    output: list[str] = []
    pos = 0
    while pos < len(source):
        if source[pos] == '"':
            parsed = _read_quoted(source, pos)
            if parsed is None:
                output.append(source[pos])
                pos += 1
            else:
                _, end = parsed
                output.append(source[pos:end])
                pos = end
            continue
        end = _skip_comment(source, pos)
        if end != pos:
            output.append(" ")
            pos = end
            continue
        output.append(source[pos])
        pos += 1
    return "".join(output)


def _read_command_body(source: str, pos: int) -> tuple[str, int] | None:
    pos = _skip_trivia(source, pos)

    if pos < len(source) and source[pos] == "(":
        start = pos + 1
        pos += 1
        depth = 1
        while pos < len(source):
            if source[pos] == '"':
                parsed = _read_quoted(source, pos)
                if parsed is None:
                    return None
                pos = parsed[1]
                continue
            end = _skip_comment(source, pos)
            if end != pos:
                pos = end
                continue
            if source[pos] == "(":
                depth += 1
            elif source[pos] == ")":
                depth -= 1
                if depth == 0:
                    body = source[start:pos]
                    pos += 1
                    pos = _skip_trivia(source, pos)
                    if pos < len(source) and source[pos] == ";":
                        pos += 1
                    return body, pos
            pos += 1
        return None

    start = pos
    depth = 0
    while pos < len(source):
        if source[pos] == '"':
            parsed = _read_quoted(source, pos)
            if parsed is None:
                return None
            pos = parsed[1]
            continue
        end = _skip_comment(source, pos)
        if end != pos:
            pos = end
            continue
        if source[pos] == "(":
            depth += 1
        elif source[pos] == ")" and depth:
            depth -= 1
        elif source[pos] == ";" and depth == 0:
            return source[start:pos], pos + 1
        pos += 1
    return None


def _split_arguments(body: str) -> list[str]:
    arguments: list[str] = []
    start = 0
    pos = 0
    paren = bracket = brace = 0

    while pos < len(body):
        if body[pos] == '"':
            parsed = _read_quoted(body, pos)
            if parsed is None:
                return []
            pos = parsed[1]
            continue
        end = _skip_comment(body, pos)
        if end != pos:
            pos = end
            continue

        char = body[pos]
        if char == "(":
            paren += 1
        elif char == ")" and paren:
            paren -= 1
        elif char == "[":
            bracket += 1
        elif char == "]" and bracket:
            bracket -= 1
        elif char == "{":
            brace += 1
        elif char == "}" and brace:
            brace -= 1
        elif char == "," and paren == 0 and bracket == 0 and brace == 0:
            arguments.append(body[start:pos])
            start = pos + 1
        pos += 1

    arguments.append(body[start:])
    return arguments


def _exact_string_argument(argument: str) -> str | None:
    cleaned = _strip_comments(argument)
    pos = _skip_trivia(cleaned, 0)
    parsed = _read_quoted(cleaned, pos)
    if parsed is None:
        return None
    value, end = parsed
    if _skip_trivia(cleaned, end) != len(cleaned):
        return None
    return value


def parse_dialogue(source: str) -> list[Dialogue]:
    """回傳靜態對話；動態運算式一律略過，避免快取鍵與執行結果不一致。"""
    found: list[Dialogue] = []
    line_starts = [0]
    line_starts.extend(index + 1 for index, char in enumerate(source) if char == "\n")
    pos = 0

    while pos < len(source):
        if source[pos] == '"':
            parsed = _read_quoted(source, pos)
            if parsed is None:
                pos += 1
            else:
                pos = parsed[1]
            continue

        end = _skip_comment(source, pos)
        if end != pos:
            pos = end
            continue

        if source[pos].isalpha() or source[pos] == "_":
            match = _IDENTIFIER.match(source, pos)
            if match is None:
                pos += 1
                continue
            command = match.group(0).lower()
            after_word = match.end()

            if command not in {"mes", "menu"}:
                pos = after_word
                continue

            parsed_body = _read_command_body(source, after_word)
            if parsed_body is None:
                pos = after_word
                continue

            body, next_pos = parsed_body
            args = _split_arguments(body)

            if command == "mes":
                for argument in args:
                    value = _exact_string_argument(argument)
                    if value and value.strip() and not value.startswith("["):
                        found.append(Dialogue("mes", value, bisect_right(line_starts, pos)))

            elif args and len(args) % 2 == 0:
                options: list[str] = []
                valid = True
                for index in range(0, len(args), 2):
                    value = _exact_string_argument(args[index])
                    if value is None:
                        valid = False
                        break
                    if value:
                        options.append(value)
                if valid and options:
                    # buildin_menu joins every non-empty option with a colon.
                    found.append(Dialogue("menu", ":".join(options), bisect_right(line_starts, pos)))

            pos = next_pos
            continue

        pos += 1

    return found
