#!/bin/bash
# 双击即可启动织序网页演示：服务就绪后自动打开浏览器。关闭本窗口或按 Ctrl+C 停止。
cd "$(dirname "$0")"
URL="http://127.0.0.1:8000/"
if curl -s -m 2 -o /dev/null "${URL}api/health"; then
  echo "演示服务已经在运行，直接打开浏览器。"
  open "$URL"
  exit 0
fi
(
  for i in $(seq 1 120); do
    sleep 1
    if curl -s -m 2 -o /dev/null "${URL}api/health"; then open "$URL"; break; fi
  done
) &
bash scripts/start_demo.sh
