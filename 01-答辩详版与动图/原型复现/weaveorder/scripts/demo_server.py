#!/usr/bin/env python3
"""新解压、无 .env 即可使用的网页演示入口。

    python scripts/demo_server.py               # 导入 evidence/ 证据并在 127.0.0.1:8000 启动
    python scripts/demo_server.py --port 8765   # 换端口
    python scripts/demo_server.py --runs-dir /tmp/weave-runs   # 不写入仓库 runs/

不需要书生 Key 或飞猪 CLI：真实查询记录以只读回放打开；离线场景用规则规划 + 内置目录，可在浏览器里人工审批。
如存在 .env / WEAVE_FLYAI_BIN，服务会照常识别（本脚本不读取、不打印其中内容）。
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--runs-dir", default=None, help="运行目录（默认仓库 runs/）")
    args = parser.parse_args()
    if args.runs_dir:
        os.environ["WEAVE_RUNS_DIR"] = str(Path(args.runs_dir).expanduser().resolve())
    os.chdir(ROOT)
    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "scripts"))

    from core.config import RUNS_DIR, ensure_dirs  # noqa: E402

    ensure_dirs()
    import replay_evidence  # noqa: E402

    for out in replay_evidence.convert_all():
        print(f"已导入只读证据：{out.name}")
    print(f"运行目录：{RUNS_DIR}")
    print(f"打开 http://{args.host}:{args.port}/")

    import uvicorn  # noqa: E402

    uvicorn.run("app.server:app", host=args.host, port=args.port, log_level="warning")


if __name__ == "__main__":
    main()
