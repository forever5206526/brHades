#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path

mapping = json.loads(Path(os.environ["HISTORY_MESSAGE_MAP"]).read_text(encoding="utf-8"))
original = os.environ.get("GIT_COMMIT")
if not original or original not in mapping:
    raise SystemExit("找不到原始提交訊息對照：" + str(original))
sys.stdout.write(mapping[original])
