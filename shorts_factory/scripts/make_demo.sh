#!/usr/bin/env bash
# 4スタイル × 各1本を生成するデモ。ffmpeg があれば APIキー無しで動く。
# 使い方:  bash shorts_factory/scripts/make_demo.sh
set -euo pipefail

cd "$(dirname "$0")/../.."   # リポジトリルートへ

if ! command -v ffmpeg >/dev/null 2>&1; then
  echo "ffmpeg が必要です。 macOS: brew install ffmpeg / Ubuntu: sudo apt-get install -y ffmpeg"
  exit 1
fi

OUT="output/demo"
for style in aurora nebula fractal ocean; do
  echo "=== $style ==="
  python3 -m shorts_factory.pipeline --style "$style" --duration 10 --out "$OUT"
done

echo ""
echo "完成 → $OUT/  （各スタイル1本ずつ、9:16/BGM付き）"
