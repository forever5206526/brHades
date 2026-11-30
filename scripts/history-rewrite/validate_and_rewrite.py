#!/usr/bin/env python3
"""驗證完整繁體中文訊息對照，重建後逐筆比對 tree 與父提交拓樸。"""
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
    return subprocess.run(
        ["git", *args], cwd=ROOT, check=True, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE
    ).stdout.rstrip("\n")

def commit_parents(sha):
    return git("show", "-s", "--format=%P", sha).split()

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

merge_count = sum(1 for sha in commits if len(commit_parents(sha)) > 1)
if merge_count != EXPECTED_MERGES:
    raise SystemExit(f"合併提交數量不符：預期 {EXPECTED_MERGES}，實際 {merge_count}")

mapping = json.loads(MAP_PATH.read_text(encoding="utf-8"))
if not isinstance(mapping, dict):
    raise SystemExit("訊息對照表格式錯誤，必須是 JSON 物件。")

commit_set = set(commits)
missing = [sha for sha in commits if sha not in mapping]
extra = [sha for sha in mapping if sha not in commit_set]
if missing or extra:
    raise SystemExit(
        f"訊息對照表不完整：來源 {len(commits)} 筆、對照 {len(mapping)} 筆、"
        f"缺少 {len(missing)} 筆、多餘 {len(extra)} 筆。"
    )

for sha in commits:
    message = mapping[sha]
    if not isinstance(message, str) or not message.strip():
        raise SystemExit(f"提交訊息無效：{sha}")
    if not any("\u4e00" <= ch <= "\u9fff" for ch in message):
        raise SystemExit(f"提交訊息未包含繁體中文字：{sha}")

# 確認每筆原始提交均有完整訊息，不能以標題覆蓋原始內文。
for sha in commits:
    original_message = git("show", "-s", "--format=%B", sha).rstrip("\n")
    mapped_message = mapping[sha].rstrip("\n")
    if "\n" in original_message and "\n" not in mapped_message:
        raise SystemExit(f"原始提交含內文但對照表只有標題：{sha}")

env = os.environ.copy()
env["HISTORY_MESSAGE_MAP"] = str(MAP_PATH)
subprocess.run(
    ["git", "filter-branch", "--force", "--msg-filter",
     f"python3 {ROOT / 'scripts/history-rewrite/rewrite_message.py'}", "--", "history-source"],
    cwd=ROOT, env=env, check=True
)

map_path = Path(git("rev-parse", "--git-path", "filter-branch/commit-map"))
if not map_path.is_file():
    raise SystemExit("找不到 filter-branch commit-map，無法驗證重寫對照。")

commit_map = {}
for line in map_path.read_text(encoding="utf-8").splitlines():
    parts = line.split()
    if len(parts) == 2:
        commit_map[parts[0]] = parts[1]

if set(commit_map) != commit_set:
    raise SystemExit(
        f"SHA 對照不完整：原始 {len(commit_set)} 筆、重建對照 {len(commit_map)} 筆。"
    )

new_commits = []
for old_sha in commits:
    new_sha = commit_map[old_sha]
    if not new_sha or set(new_sha) == {"0"}:
        raise SystemExit(f"提交未成功重建：{old_sha}")

    old_tree = git("show", "-s", "--format=%T", old_sha)
    new_tree = git("show", "-s", "--format=%T", new_sha)
    if old_tree != new_tree:
        raise SystemExit(f"檔案樹 SHA 不一致：{old_sha} -> {new_sha}")

    expected_parents = [commit_map[p] for p in commit_parents(old_sha)]
    actual_parents = commit_parents(new_sha)
    if expected_parents != actual_parents:
        raise SystemExit(f"父提交順序或合併拓樸不一致：{old_sha} -> {new_sha}")

    actual_message = git("show", "-s", "--format=%B", new_sha).rstrip("\n")
    expected_message = mapping[old_sha].rstrip("\n")
    if actual_message != expected_message:
        raise SystemExit(f"重建後提交訊息與對照表不一致：{old_sha} -> {new_sha}")

    new_commits.append(new_sha)

new_head = git("rev-parse", "history-source")
if new_head != commit_map[EXPECTED_HEAD]:
    raise SystemExit("重建後 HEAD 與 SHA 對照表不一致。")
if len(new_commits) != EXPECTED_COMMITS:
    raise SystemExit(f"重建提交數量錯誤：{len(new_commits)}")

new_merge_count = sum(1 for sha in new_commits if len(commit_parents(sha)) > 1)
if new_merge_count != EXPECTED_MERGES:
    raise SystemExit(f"重建後合併提交數量錯誤：{new_merge_count}")

print(
    f"驗證成功：{len(new_commits)} 筆提交；{EXPECTED_MERGES} 筆合併提交；"
    "每筆 tree SHA、父提交順序及完整訊息均一致。"
)
print(f"重建後 HEAD：{new_head}")
