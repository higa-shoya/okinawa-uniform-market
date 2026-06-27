"""パイプライン本体（CLI）。

  生成(generator) → 合成(compose) → メタデータ → 任意で投稿(publish)

使い方:
  # 1本だけデフォルト設定で生成（APIキー不要・ffmpeg のみ必要）
  python -m shorts_factory.pipeline

  # 設定ファイル指定 + スタイル上書き + 5本まとめて生成
  python -m shorts_factory.pipeline --config shorts_factory/config.example.yaml \
      --style nebula --count 5

  # 生成して YouTube へ投稿（config の publish.youtube.enabled=true か --publish）
  python -m shorts_factory.pipeline --publish
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys

from .config import load_config
from .generators import build_generator
from .compose import compose
from .metadata import build_metadata


def _timestamp() -> str:
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S")


def generate_one(cfg: dict, out_dir: str, index: int) -> dict:
    os.makedirs(out_dir, exist_ok=True)
    stamp = _timestamp()
    base = f"{cfg['project'].get('name','short')}-{stamp}-{index:02d}"
    silent_path = os.path.join(out_dir, f"{base}.silent.mp4")
    final_path = os.path.join(out_dir, f"{base}.mp4")
    meta_path = os.path.join(out_dir, f"{base}.json")

    print(f"🎬 [{index}] 映像を生成中 ({cfg['generator']['type']}) ...")
    gen = build_generator(cfg)
    gen.produce(silent_path)

    print(f"🎼 [{index}] BGM合成・縦型マスター化 ...")
    compose(silent_path, final_path, cfg)
    if os.path.exists(silent_path):
        os.remove(silent_path)

    meta = build_metadata(cfg)
    meta["video_path"] = final_path
    meta["created_at"] = dt.datetime.now().isoformat()
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

    print(f"✅ [{index}] 完成: {final_path}")
    print(f"   タイトル: {meta['title']}")
    return meta


def maybe_publish(meta: dict, cfg: dict) -> None:
    if not cfg["publish"]["youtube"].get("enabled"):
        return
    try:
        from .publish import youtube
        print("📤 YouTube へアップロード中 ...")
        youtube.upload(meta["video_path"], meta, cfg)
    except Exception as e:  # 投稿失敗で生成物は失わない
        print(f"⚠️  YouTube 投稿に失敗: {e}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="viral Shorts auto-generator")
    p.add_argument("--config", help="YAML 設定ファイル（省略時はデフォルト）")
    p.add_argument("--count", type=int, default=1, help="生成本数")
    p.add_argument("--style", help="procedural スタイル上書き (aurora|nebula|fractal|ocean)")
    p.add_argument("--duration", type=float, help="尺(秒)上書き")
    p.add_argument("--out", help="出力ディレクトリ上書き")
    p.add_argument("--publish", action="store_true", help="生成後に YouTube へ投稿")
    args = p.parse_args(argv)

    cfg = load_config(args.config)
    if args.style:
        cfg["generator"]["procedural"]["style"] = args.style
    if args.duration:
        cfg["video"]["duration_sec"] = args.duration
    if args.publish:
        cfg["publish"]["youtube"]["enabled"] = True
    out_dir = args.out or cfg["output"]["dir"]

    print("=" * 56)
    print("🌌 shorts_factory — viral Shorts auto-generator")
    print(f"   style={cfg['generator']['type']} / "
          f"{cfg['generator']['procedural'].get('style','-')} "
          f"dur={cfg['video']['duration_sec']}s x{args.count}本")
    print("=" * 56)

    failures = 0
    for i in range(1, args.count + 1):
        try:
            meta = generate_one(cfg, out_dir, i)
            maybe_publish(meta, cfg)
        except Exception as e:
            failures += 1
            print(f"❌ [{i}] 生成失敗: {e}", file=sys.stderr)

    print("=" * 56)
    print(f"完了: 成功 {args.count - failures} / {args.count} 本 → {out_dir}/")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
