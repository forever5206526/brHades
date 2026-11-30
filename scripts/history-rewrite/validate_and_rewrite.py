#!/usr/bin/env python3
"""Validate a complete per-commit Traditional Chinese message map, then rewrite history."""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP_PATH = ROOT / "scripts/history-rewrite/messages.json"
READY_PATH = ROOT / "scripts/history-rewrite/READY"
REWRITE_REF = "refs/heads/history-source"

def git(*args, check=True, text=True):
    return subprocess.run(["git", *args], cwd=ROOT, check=check, text=text,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)

if not READY_PATH.exists():
    raise SystemExit("缺少 READY 標記，停止執行。")
if not MAP_PATH.exists():
    raise SystemExit("缺少訊息對照表，停止執行。")

mapping = json.loads(MAP_PATH.read_text(encoding="utf-8"))
if not isinstance(mapping, dict) or not mapping:
    raise SystemExit("訊息對照表為空，停止執行。")

commits = git("rev-list", "--reverse", "--topo-order", REWRITE_REF).stdout.splitlines()
missing = [sha for sha in commits if sha not in mapping]
if missing:
    print(f"提交數量：{len(commits)}；尚未完成翻譯：{len(missing)}")
    print("\n".join(missing[:30]))
    raise SystemExit("翻譯未完整，禁止改寫。")

for sha, message in mapping.items():
    if sha not in set(commits):
        raise SystemExit(f"對照表含有非來源歷史提交：{sha}")
    if not isinstance(message, str) or not message.strip():
        raise SystemExit(f"提交訊息無效：{sha}")
    if not any("\u4e00" <= ch <= "\u9fff" for ch in message):
        raise SystemExit(f"提交訊息未包含繁體中文：{sha}")

env = os.environ.copy()
env["HISTORY_MESSAGE_MAP"] = str(MAP_PATH)
filter_command = "python3 scripts/history-rewrite/rewrite_message.py"
subprocess.run(
    ["git", "filter-branch", "--force", "--msg-filter", filter_command, "--", "history-source"],
    cwd=ROOT, env=env, check=True
)
new_commits = git("rev-list", "--count", "history-source").stdout.strip()
print(f"重建完成：來源 {len(commits)} 筆；新歷史 {new_commits} 筆。")
