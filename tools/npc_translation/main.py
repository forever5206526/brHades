"""HadePanda NPC 繁體中文預翻譯引擎。"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import sys
import time
from pathlib import Path

from .cache import TranslationCache
from .google_gtx import GoogleGtxClient, GoogleGtxError
from .progress import add_failed_sample, load_state, save_state
from .scanner import ScanResult, TranslationUnit, scan_npc, should_translate
from .validator import normalize_translation_for_system_encoding, validate_translation

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")


ROOT = Path(__file__).resolve().parents[2]
PACKAGE = Path(__file__).resolve().parent
CONFIG_PATH = PACKAGE / "config.json"


def load_config() -> dict:
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    if config.get("target_language") != "zh-TW":
        raise RuntimeError("翻譯目標必須固定為 zh-TW")
    if config.get("provider") != "google_gtx_free":
        raise RuntimeError("只允許免費 Google gtx 翻譯端點")
    return config


class ProcessLock:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.owned = False

    @staticmethod
    def _is_running(pid: int) -> bool:
        if pid <= 0:
            return False
        if os.name == "nt":
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.OpenProcess.argtypes = [ctypes.c_ulong, ctypes.c_int, ctypes.c_ulong]
            kernel32.OpenProcess.restype = ctypes.c_void_p
            kernel32.GetExitCodeProcess.argtypes = [
                ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong)
            ]
            kernel32.GetExitCodeProcess.restype = ctypes.c_int
            kernel32.CloseHandle.argtypes = [ctypes.c_void_p]
            kernel32.CloseHandle.restype = ctypes.c_int
            handle = kernel32.OpenProcess(0x1000, False, pid)
            if not handle:
                return ctypes.get_last_error() == 5
            try:
                exit_code = ctypes.c_ulong()
                if not kernel32.GetExitCodeProcess(handle, ctypes.byref(exit_code)):
                    return True
                return exit_code.value == 259
            finally:
                kernel32.CloseHandle(handle)
        try:
            os.kill(pid, 0)
            return True
        except PermissionError:
            return True
        except OSError:
            return False

    def acquire(self, wait_seconds: int = 3600) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        deadline = time.monotonic() + wait_seconds

        while True:
            try:
                descriptor = os.open(
                    str(self.path),
                    os.O_CREAT | os.O_EXCL | os.O_WRONLY,
                )
                with os.fdopen(descriptor, "w", encoding="ascii") as handle:
                    handle.write(str(os.getpid()))
                    handle.flush()
                    os.fsync(handle.fileno())
                self.owned = True
                return
            except FileExistsError:
                try:
                    old_pid = int(self.path.read_text(encoding="ascii").strip())
                except (OSError, ValueError):
                    old_pid = 0

                if not self._is_running(old_pid):
                    try:
                        self.path.unlink()
                        continue
                    except OSError:
                        pass

                if time.monotonic() >= deadline:
                    raise RuntimeError("另一個 NPC 翻譯程序仍在執行，等待逾時")
                print(f"等待既有翻譯程序結束（PID：{old_pid}）……")
                time.sleep(2)

    def release(self) -> None:
        if self.owned:
            try:
                self.path.unlink()
            except FileNotFoundError:
                pass
            self.owned = False


def build_batches(values: list[str], max_chars: int, max_items: int):
    batch: list[str] = []
    size = 0
    for value in values:
        cost = len(value) + 2
        if batch and (size + cost > max_chars or len(batch) >= max_items):
            yield batch
            batch = []
            size = 0
        batch.append(value)
        size += cost
    if batch:
        yield batch


def write_review_queue(path: Path, rows: list[dict]) -> None:
    if not rows:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    existing: set[tuple[str, str]] = set()
    if path.exists():
        with path.open("r", encoding="utf-8") as current:
            for line in current:
                try:
                    item = json.loads(line)
                except json.JSONDecodeError:
                    continue
                existing.add((str(item.get("target", "")), str(item.get("source", ""))))
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            key = (str(row.get("target", "")), str(row.get("source", "")))
            if key in existing:
                continue
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            existing.add(key)
        handle.flush()
        os.fsync(handle.fileno())

def print_status(cache: TranslationCache, state: dict) -> int:
    count = cache.load()
    print("HadePanda NPC 繁體中文翻譯狀態")
    print(f"目標語言：{cache.target}")
    print(f"正式快取筆數：{count}")
    print(f"累計完成單位：{state.get('completed_units', 0)}")
    print(f"累計完成片段：{state.get('completed_segments', 0)}")
    print(f"失敗片段：{state.get('failed_segments', 0)}")
    print(f"略過片段：{state.get('skipped_segments', 0)}")
    if state.get("last_error"):
        print(f"上次錯誤：{state['last_error']}")
    if state.get("last_run"):
        print(f"上次執行：{state['last_run']}")
    return 0


def scan_summary(scan: ScanResult) -> None:
    print(f"掃描 NPC 文件：{scan.files_scanned}")
    print(f"擷取 mes/menu 出現次數：{scan.occurrences}")
    print(f"不重複靜態對話／選單：{len(scan.units)}")
    print(f"執行期不相容編碼文件：{len(scan.unsupported_files)}")
    print(f"無法讀取文件：{len(scan.unreadable_files)}")
    if scan.unsupported_files:
        for item in scan.unsupported_files[:20]:
            print(f"編碼不相容，暫不翻譯：{item}")
    if scan.unreadable_files:
        for item in scan.unreadable_files[:20]:
            print(f"無法讀取：{item}")


def print_translation_progress(
    total: int,
    completed: int,
    failed: int,
    batch_number: int,
    batch_total: int,
    status: str,
) -> None:
    remaining = max(0, total - completed)
    percentage = 100.0 if total == 0 else completed * 100.0 / total
    print("")
    print("┌──────────── HadePanda NPC 翻譯進度 ────────────┐")
    print(f"│ 狀態：{status}")
    print(f"│ 批次：{batch_number}/{batch_total}")
    print(f"│ 總待翻譯片段：{total:,}")
    print(f"│ 已完成片段：{completed:,} ({percentage:.1f}%)")
    print(f"│ 尚未完成片段：{remaining:,}")
    print(f"│ 失敗片段：{failed:,}（包含在尚未完成數量內）")
    print("└───────────────────────────────────────────────┘")
    sys.stdout.flush()


def run(args: argparse.Namespace) -> int:
    config = load_config()

    def resolve_path(value: Path | None, default: str) -> Path:
        candidate = value if value is not None else Path(default)
        return candidate.resolve() if candidate.is_absolute() else (ROOT / candidate).resolve()

    npc_root = resolve_path(args.source_root, config["npc_root"])
    cache_path = resolve_path(args.cache_file, config["cache_file"])
    state_path = resolve_path(args.progress_file, config["progress_file"])
    review_path = cache_path.parent / "review_queue_zh-TW.jsonl"
    lock_path = cache_path.parent / ".npc_translation.lock"

    cache = TranslationCache(cache_path)
    state = load_state(state_path)

    if args.status:
        return print_status(cache, state)

    if not npc_root.is_dir():
        print(f"找不到 NPC 腳本目錄：{npc_root}")
        return 2

    lock = ProcessLock(lock_path)
    try:
        lock.acquire()
    except RuntimeError as exc:
        print(f"翻譯程序控制：{exc}")
        return 0 if args.startup else 3

    client: GoogleGtxClient | None = None
    provider_error = False

    try:
        cache_count = cache.load()
        print("=== HadePanda NPC 繁體中文預翻譯 ===")
        print("翻譯服務：免費 Google gtx（不使用 API Key／付費 API）")
        print("掃描範圍：npc/")
        print(f"既有正式快取：{cache_count} 筆")

        scan = scan_npc(npc_root, ROOT)
        scan_summary(scan)

        # Prioritize player-visible NPC display names so they are translated
        # before the much larger dialogue backlog.
        units = sorted(scan.units.values(), key=lambda unit: unit.kind != "npc_name")
        if args.limit > 0:
            units = units[:args.limit]

        unit_results: dict[str, list[str | None]] = {}
        unit_pending: dict[str, int] = {}
        unit_failed: set[str] = set()
        segment_positions: dict[str, list[tuple[str, int]]] = {}
        unique_segments: set[str] = set()
        skipped_segments = 0

        for unit in units:
            cached_unit = cache.get(unit.key)
            if cached_unit is not None and cached_unit.strip() != unit.key.strip():
                continue

            translated_parts: list[str | None] = []
            pending_count = 0

            for index, segment in enumerate(unit.segments):
                if not should_translate(segment, unit.kind):
                    translated_parts.append(segment)
                    skipped_segments += 1
                    continue

                existing_segment = cache.get(segment)
                if existing_segment is not None and existing_segment.strip() != segment.strip():
                    translated_parts.append(existing_segment)
                    continue

                translated_parts.append(None)
                pending_count += 1
                unique_segments.add(segment)
                segment_positions.setdefault(segment, []).append((unit.key, index))

            if pending_count == 0:
                continue

            unit_results[unit.key] = translated_parts
            unit_pending[unit.key] = pending_count

        # Keep insertion order from the NPC-name-first unit list. Sorting the
        # set here would discard that priority and mix display names with dialogue.
        pending_segments = list(segment_positions)
        print(f"待翻譯快取單位：{len(unit_results)}")
        print(f"不重複待翻譯文字片段：{len(pending_segments)}")
        print(f"本次略過片段：{skipped_segments}")

        # This is a per-scan count, not a cumulative counter; replacing it
        # prevents duplicate skipped totals after safe checkpoint restarts.
        state["skipped_segments"] = skipped_segments

        if args.dry_run:
            for sample in pending_segments[:15]:
                print("待翻譯範例：" + repr(sample[:140]))
            save_state(state_path, state)
            return 0

        if not pending_segments:
            print("目前沒有缺少的繁體中文快取，無須呼叫翻譯服務。")
            save_state(state_path, state)
            return 0

        delay = config["request_interval_seconds"] if args.delay is None else args.delay
        batch_chars = config["batch_chars"] if args.batch_chars is None else args.batch_chars
        max_items = config["max_batch_items"]
        batches = list(build_batches(pending_segments, batch_chars, max_items))
        if args.max_batches > 0:
            batches = batches[:args.max_batches]

        print(f"預計免費翻譯請求批次：{len(batches)}")
        def update_provider_status(status: dict) -> None:
            state["provider_status"] = status
            if status.get("state") == "waiting":
                state["last_error"] = (
                    f"Google gtx \u9650\u6d41\u7b49\u5f85\u4e2d\uff08HTTP {status.get('http_status')}\uff1b"
                    f"\u7b2c {status.get('attempt')} \u6b21\uff1b"
                    f"\u7b49\u5f85 {status.get('wait_seconds')} \u79d2\uff09"
                )
            else:
                state["last_error"] = ""
            save_state(state_path, state)

        state["provider_status"] = {"state": "running"}
        state["last_error"] = ""
        save_state(state_path, state)
        client = GoogleGtxClient(
            delay=delay,
            retries=config["max_retries"],
            timeout=(10, config["timeout_seconds"]),
            status_callback=update_provider_status,
        )

        completed_units = 0
        completed_segments = 0
        failed_segments = 0
        review_rows: list[dict] = []
        last_error = ""
        last_batch_number = 0
        print_translation_progress(
            len(pending_segments),
            completed_segments,
            failed_segments,
            0,
            len(batches),
            "準備開始翻譯",
        )

        for batch_number, batch in enumerate(batches, start=1):
            last_batch_number = batch_number
            try:
                results = client.translate_batch(batch)
                if len(results) != len(batch):
                    raise GoogleGtxError("翻譯結果數量與原文片段數量不符")
            except Exception as exc:
                provider_error = True
                last_error = str(exc)
                print(f"翻譯服務暫停於批次 {batch_number}/{len(batches)}：{last_error}")
                for source in batch:
                    failed_segments += 1
                    for unit_key, _ in segment_positions.get(source, []):
                        unit_failed.add(unit_key)
                    add_failed_sample(state, source, last_error)
                state["last_error"] = last_error
                state["failed_segments"] = state.get("failed_segments", 0) + len(batch)
                save_state(state_path, state)
                print_translation_progress(
                    len(pending_segments),
                    completed_segments,
                    failed_segments,
                    batch_number,
                    len(batches),
                    "翻譯服務暫停，已保存進度",
                )
                break

            affected_units: set[str] = set()
            batch_completed_segments = 0
            batch_failed_segments = 0
            for source, translated in zip(batch, results):
                translated = normalize_translation_for_system_encoding(translated)
                valid, reason = validate_translation(source, translated, "mes")
                if not valid:
                    failed_segments += 1
                    batch_failed_segments += 1
                    for unit_key, _ in segment_positions.get(source, []):
                        unit_failed.add(unit_key)
                        affected_units.add(unit_key)
                    add_failed_sample(state, source, reason, translated)
                    continue

                if translated.strip() == source.strip() and any(ch.isalpha() for ch in source):
                    review_rows.append({
                        "target": "zh-TW",
                        "source": source,
                        "machine_translation": translated,
                        "reason": "Google gtx \u56de\u50b3\u8207\u539f\u6587\u76f8\u540c\uff0c\u53ef\u80fd\u662f\u5c08\u6709\u540d\u7a31\u6216\u672a\u8f49\u63db",
                    })
                    failed_segments += 1
                    batch_failed_segments += 1
                    for unit_key, _ in segment_positions.get(source, []):
                        unit_failed.add(unit_key)
                        affected_units.add(unit_key)
                    add_failed_sample(state, source, "Google gtx \u56de\u50b3\u8207\u539f\u6587\u76f8\u540c\uff0c\u5f85\u4eba\u5de5\u78ba\u8a8d", translated)
                    continue

                completed_segments += 1
                batch_completed_segments += 1
                for unit_key, segment_index in segment_positions.get(source, []):
                    parts = unit_results[unit_key]
                    parts[segment_index] = translated
                    unit_pending[unit_key] -= 1
                    affected_units.add(unit_key)

            ready_rows: list[tuple[str, str]] = []
            for unit_key in affected_units:
                if unit_key in unit_failed or unit_pending.get(unit_key, 1) != 0:
                    continue
                parts = unit_results[unit_key]
                if any(part is None for part in parts):
                    continue
                source_unit = scan.units[unit_key]
                translated_unit = (
                    ":".join(part or "" for part in parts)
                    if source_unit.kind == "menu"
                    else (parts[0] or "")
                )
                valid, reason = validate_translation(
                    source_unit.key,
                    translated_unit,
                    source_unit.kind,
                )
                if not valid:
                    unit_failed.add(unit_key)
                    failed_segments += 1
                    batch_failed_segments += 1
                    add_failed_sample(state, source_unit.key, reason, translated_unit)
                    continue
                ready_rows.append((source_unit.key, translated_unit))

            written = cache.append(ready_rows)
            completed_units += written
            state["completed_units"] = state.get("completed_units", 0) + written
            state["completed_segments"] = state.get("completed_segments", 0) + batch_completed_segments
            state["failed_segments"] = state.get("failed_segments", 0) + batch_failed_segments
            state["last_batch"] = batch_number
            state["last_error"] = ""
            save_state(state_path, state)

            print(
                f"完成批次 {batch_number}/{len(batches)}："
                f"片段 {len(batch)} 筆；新增快取 {written} 筆；"
                f"本次累計完成單位 {completed_units} 筆"
            )
            print_translation_progress(
                len(pending_segments),
                completed_segments,
                failed_segments,
                batch_number,
                len(batches),
                "正在翻譯",
            )

            if review_rows:
                write_review_queue(review_path, review_rows)
                review_rows.clear()

            if args.max_batches > 0 and batch_number >= args.max_batches:
                break

        if review_rows:
            write_review_queue(review_path, review_rows)

        incomplete = len(unit_results) - completed_units
        print(f"本次新增快取：{completed_units} 筆")
        print(f"本次完成片段：{completed_segments} 筆")
        print(f"本次失敗片段：{failed_segments} 筆")
        print(f"尚未完成單位：{max(0, incomplete)} 筆")
        print(f"正式快取檔：{cache_path}")
        print(f"進度紀錄：{state_path}")
        if review_path.exists():
            print(f"ChatGPT 品質檢查佇列：{review_path}")

        print_translation_progress(
            len(pending_segments),
            completed_segments,
            failed_segments,
            last_batch_number,
            len(batches),
            "已完成本次可翻譯項目" if not provider_error else "翻譯服務暫停",
        )
        if provider_error:
            print("翻譯服務目前不可用；已保存進度，NPC 未翻譯內容仍會顯示原文。")
            return 0 if args.startup else 1
        return 0

    finally:
        if client is not None:
            client.close()
        lock.release()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="HadePanda NPC 繁體中文啟動前預翻譯（免費 Google gtx）"
    )
    parser.add_argument("--dry-run", action="store_true", help="只掃描及統計，不呼叫翻譯服務")
    parser.add_argument("--status", action="store_true", help="檢查快取與翻譯進度")
    parser.add_argument("--startup", action="store_true", help="由伺服器啟動器呼叫；服務故障時允許原文啟動")
    parser.add_argument("--limit", type=int, default=0, help="限制處理的快取單位數；0 表示不限制")
    parser.add_argument("--batch-chars", type=int, default=None, help="每批合併文字的最大字元數")
    parser.add_argument("--delay", type=float, default=None, help="每次請求的最小間隔秒數")
    parser.add_argument("--max-batches", type=int, default=0, help="限制本次最多執行批次數；0 表示不限制")
    parser.add_argument("--source-root", type=Path, default=None, help="覆寫 NPC 腳本掃描目錄")
    parser.add_argument("--cache-file", type=Path, default=None, help="覆寫翻譯快取路徑")
    parser.add_argument("--progress-file", type=Path, default=None, help="覆寫翻譯進度路徑")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        return run(args)
    except KeyboardInterrupt:
        print("已收到中斷要求；正式快取與進度檢查點已保留。")
        return 130
    except Exception as exc:
        print(f"NPC 翻譯程序錯誤：{exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
