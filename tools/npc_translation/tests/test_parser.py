import tempfile
import unittest
from pathlib import Path

from tools.npc_translation.parser import parse_dialogue, parse_npc_names
from tools.npc_translation.cache import escape_field, unescape_field
from tools.npc_translation.progress import add_failed_sample
from tools.npc_translation.validator import normalize_translation_for_system_encoding, validate_translation
from tools.npc_translation.scanner import decode_npc_file, should_translate, scan_npc
from tools.npc_translation.google_gtx import GoogleGtxClient


class ParserTests(unittest.TestCase):
    def test_mes_multiple_static_arguments(self):
        rows = parse_dialogue('mes "Hello", "Welcome back";')
        self.assertEqual([row.text for row in rows], ["Hello", "Welcome back"])

    def test_menu_builds_runtime_colon_string(self):
        rows = parse_dialogue('menu "Open shop",L_Shop,"Leave",L_Leave;')
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].kind, "menu")
        self.assertEqual(rows[0].text, "Open shop:Leave")
        self.assertEqual(rows[0].text.split(":"), ["Open shop", "Leave"])

    def test_menu_preserves_embedded_colon_options(self):
        rows = parse_dialogue('menu "Buy:Sell",L_Trade,"Cancel",L_Cancel;')
        self.assertEqual(rows[0].text, "Buy:Sell:Cancel")

    def test_menu_skips_dynamic_options(self):
        rows = parse_dialogue('menu .@option$,L_Dynamic,"Static",L_Static;')
        self.assertEqual(rows, [])

    def test_mes_skips_dynamic_concatenation(self):
        rows = parse_dialogue('mes "Hello " + .@name$;')
        self.assertEqual(rows, [])

    def test_comments_and_strings_are_not_commands(self):
        source = '''
            // mes "comment";
            /* menu "comment",L_End; */
            mes "Real text";
            mes "A string containing mes \\" words";
        '''
        rows = parse_dialogue(source)
        self.assertEqual([row.text for row in rows], ["Real text", 'A string containing mes " words'])

    def test_escaped_newline_and_quote(self):
        rows = parse_dialogue(r'mes "Line one\nLine two: \"quoted\"";')
        self.assertEqual(rows[0].text, 'Line one\nLine two: "quoted"')

    def test_name_heading_is_skipped(self):
        rows = parse_dialogue('mes "[Kafra]"; mes "Welcome";')
        self.assertEqual([row.text for row in rows], ["Welcome"])

    def test_script_declaration_npc_name_is_extracted(self):
        source = "mosk_in,21,246,5\tscript\tPinkamenia\t71,{\n\tmes \"Hello\";\n}\n"
        rows = parse_npc_names(source)
        self.assertEqual([row.text for row in rows], ["Pinkamenia"])
        self.assertEqual(rows[0].kind, "npc_name")

    def test_global_script_npc_name_is_extracted(self):
        rows = parse_npc_names("- script Test Guide -1,{\n}")
        self.assertEqual([row.text for row in rows], ["Test Guide"])

    def test_internal_unique_name_suffix_is_not_translated(self):
        rows = parse_npc_names("prontera,1,2,3 script Guard::OnInit 100,{")
        self.assertEqual([row.text for row in rows], ["Guard"])

    def test_empty_display_name_is_skipped(self):
        rows = parse_npc_names("prontera,1,2,3 script ::InternalOnly 100,{")
        self.assertEqual(rows, [])

    def test_script_name_in_comment_is_ignored(self):
        rows = parse_npc_names("// mosk_in,21,246,5 script FakeName 71,{\n")
        self.assertEqual(rows, [])


class CacheTests(unittest.TestCase):
    def test_recent_failed_samples_keep_latest_translation_diagnostics(self):
        state = {"failed_samples": []}
        add_failed_sample(state, "source", "CP950", "譯文")
        self.assertEqual(state["recent_failed_samples"][-1]["translated"], "譯文")
        for index in range(55):
            add_failed_sample(state, f"source-{index}", "CP950", f"譯文-{index}")
        self.assertEqual(len(state["recent_failed_samples"]), 50)
        self.assertEqual(state["recent_failed_samples"][-1]["source"], "source-54")

    def test_cache_escape_round_trip(self):
        source = "line|one\\two\nthree\r"
        self.assertEqual(unescape_field(escape_field(source)), source)


class ValidationTests(unittest.TestCase):
    def test_zero_width_and_format_controls_are_removed(self):
        source = "Hello"
        translated = "你\u200b好\u2060！"
        normalized = normalize_translation_for_system_encoding(translated)
        self.assertEqual(normalized, "你好！")
        ok, reason = validate_translation(source, normalized)
        self.assertTrue(ok, reason)

    def test_variation_selectors_are_removed_but_visible_symbols_are_not(self):
        translated = normalize_translation_for_system_encoding("你好\ufe0f")
        self.assertEqual(translated, "你好")

    def test_unrepresentable_character_is_reported_with_codepoint(self):
        from unittest.mock import patch

        with patch("tools.npc_translation.validator._system_codepage", return_value=950):
            ok, reason = validate_translation("Hello", "你好😀")
        self.assertFalse(ok)
        self.assertIn("U+1F600", reason)

    def test_menu_separator_count_must_match(self):
        ok, _ = validate_translation("Yes:No:Cancel", "是:否:取消", "menu")
        self.assertTrue(ok)
        ok, reason = validate_translation("Yes:No:Cancel", "是：否：取消", "menu")
        self.assertFalse(ok)
        self.assertIn("分隔符號", reason)

    def test_format_and_script_placeholders_are_protected(self):
        source = "Value %0.2f {player} $(.@name$) %1$s"
        translated = "數值 %0.2f {player} $(.@name$) %1$s"
        ok, reason = validate_translation(source, translated)
        self.assertTrue(ok, reason)

    def test_google_mask_restores_script_placeholders(self):
        source = "Value %0.2f {player} $(.@name$) %1$s"
        masked, tokens = GoogleGtxClient._mask(source, "TEST")
        restored = GoogleGtxClient._restore(masked, tokens)
        self.assertEqual(restored, source)

    def test_color_and_placeholder_tokens_are_preserved(self):
        source = "^FF0000Hello %s^000000"
        translated = "^FF0000你好 %s^000000"
        ok, reason = validate_translation(source, translated)
        self.assertTrue(ok, reason)


class ScannerFilterTests(unittest.TestCase):
    def test_scan_includes_npc_display_name(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            npc = project / "npc"
            npc.mkdir()
            (npc / "names.txt").write_text(
                "mosk_in,21,246,5\tscript\tPinkamenia\t71,{\n}",
                encoding="utf-8",
            )
            result = scan_npc(npc, project)
            self.assertIn("Pinkamenia", result.units)
            self.assertEqual(result.units["Pinkamenia"].kind, "npc_name")

    def test_chinese_is_skipped(self):
        self.assertFalse(should_translate("歡迎來到普隆德拉"))

    def test_japanese_is_not_skipped(self):
        self.assertTrue(should_translate("ようこそ"))

    def test_english_is_translated(self):
        self.assertTrue(should_translate("Welcome to Prontera."))

    def test_mixed_chinese_english_is_translated(self):
        self.assertTrue(should_translate("歡迎來到 Prontera，請選擇地點。"))

    def test_cp949_npc_file_is_readable_for_runtime_lookup(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "korean.txt"
            expected = 'mes "' + chr(0xBDC1) + '";'
            path.write_bytes(expected.encode("cp949"))
            text, encoding, compatible = decode_npc_file(path, 950)
            self.assertEqual(text, expected)
            self.assertEqual(encoding, "cp949")
            self.assertTrue(compatible)

    def test_utf8_bom_file_is_supported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "utf8_bom.txt"
            expected = 'mes "繁體中文";'
            path.write_bytes(bytes.fromhex("efbbbf") + expected.encode("utf-8"))
            text, encoding, compatible = decode_npc_file(path, 950)
            self.assertEqual(text, expected)
            self.assertEqual(encoding, "utf-8-bom")
            self.assertTrue(compatible)


if __name__ == "__main__":
    unittest.main()
