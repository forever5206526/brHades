#!/usr/bin/env python3
"""Validate the pinned source graph and complete Traditional Chinese message map before rewriting."""
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP_PATH = ROOT / "scripts/history-rewrite/messages.json"
READY_PATH = ROOT / "scripts/history-rewrite/READY"
SOURCE_REF = "refs/heads/history-source"
EXPECTED_HEAD = "57a800b3827ca50cbf2bbe302158f1e1dd99fcaf"
EXPECTED_COMMITS = 448
EXPECTED_MERGES = 4

def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.strip()

if not READY_PATH.is_file():
    raise SystemExit("缺少 READY 標記，停止執行。")
if not MAP_PATH.is_file():
    raise SystemExit("缺少訊息對照表，停止執行。")

head = git("rev-parse", SOURCE_REF)
if head != EXPECTED_HEAD:
    raise SystemExit(f"來源版本不符：預期 {EXPECTED_HEAD}，實際 {head}")

commits = git("rev-list", "--reverse", "--topo-order", SOURCE_REF).splitlines()
if len(commits) != EXPECTED_COMMITS:
    raise SystemExit(f"來源提交數量不符：預期 {EXPECTED_COMMITS}，實際 {len(commits)}")

merge_count = sum(1 for sha in commits if len(git("rev-list", "--parents", "-n", "1", sha).split()) > 2)
if merge_count != EXPECTED_MERGES:
    raise SystemExit(f"合併提交數量不符：預期 {EXPECTED_MERGES}，實際 {merge_count}")

mapping = json.loads(MAP_PATH.read_text(encoding="utf-8"))
if not isinstance(mapping, dict):
    raise SystemExit("訊息對照表格式錯誤，必須是 JSON 物件。")

commit_set = set(commits)
missing = [sha for sha in commits if sha not in mapping]
extra = [sha for sha in mapping if sha not in commit_set]
if missing or extra:
    print(f"來源提交：{len(commits)}；已對照：{len(mapping)}；缺少：{len(missing)}；多餘：{len(extra)}")
    if missing:
        print("缺少的提交 SHA（最多列出 30 筆）：")
        print("\n".join(missing[:30]))
    if extra:
        print("不屬於來源歷史的 SHA（最多列出 30 筆）：")
        print("\n".join(extra[:30]))
    raise SystemExit("對照表未完整涵蓋來源歷史，禁止改寫。")

for sha, message in mapping.items():
    if not isinstance(message, str) or not message.strip():
        raise SystemExit(f"提交訊息無效：{sha}")
    if not any("\u4e00" <= ch <= "\u9fff" for ch in message):
        raise SystemExit(f"提交訊息未包含中文字：{sha}")

env = os.environ.copy()
env["HISTORY_MESSAGE_MAP"] = str(MAP_PATH)
subprocess.run(
    ["git", "filter-branch", "--force", "--msg-filter",
     "python3 scripts/history-rewrite/rewrite_message.py", "--", "history-source"],
    cwd=ROOT, env=env, check=True
)

new_count = int(git("rev-list", "--count", "history-source"))
new_merges = sum(1 for sha in git("rev-list", "history-source").splitlines()
                 if len(git("rev-list", "--parents", "-n", "1", sha).split()) > 2)
if new_count != EXPECTED_COMMITS or new_merges != EXPECTED_MERGES:
    raise SystemExit(f"重建後圖形驗證失敗：提交 {new_count}，合併 {new_merges}")

print(f"驗證成功：來源與重建歷史均為 {new_count} 筆，合併提交 {new_merges} 筆。")
