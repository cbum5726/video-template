#!/bin/bash
# 새 세션 시작 시 한 번 실행: 한글 폰트 + 파이썬 라이브러리
set -e
if ! fc-list :lang=ko | grep -q "Noto Sans CJK KR"; then
  (apt-get install -y -q fonts-noto-cjk >/dev/null 2>&1 || (apt-get update -q >/dev/null && apt-get install -y -q fonts-noto-cjk >/dev/null))
fi
python3 -c "import yaml, PIL" 2>/dev/null || pip install -q pyyaml pillow
node -e "require('playwright')" && which ffmpeg >/dev/null
echo "setup ok"
