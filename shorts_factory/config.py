"""設定ファイル(YAML)の読み込みとデフォルト値。

リサーチ結果(`research/viral-shorts-strategy.md`)を、そのままパラメータ化している。
"""

from __future__ import annotations

import copy
from typing import Any

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None


# リサーチ由来のデフォルト。短尺・高維持率・ループ・フリー音源を既定にしている。
DEFAULTS: dict[str, Any] = {
    "project": {
        "name": "surreal-shorts",
        "niche": "surreal nature",
        "language": "ja",
    },
    "video": {
        "width": 1080,            # 9:16 縦型マスター
        "height": 1920,
        "fps": 30,
        "duration_sec": 10,       # リサーチ: 8〜15秒の短尺が高維持率
        "loopable": True,         # シームレスループで replay を稼ぐ
        "fade_sec": 0.5,
    },
    "hook": {
        "enabled": False,         # 言葉なしが基本。必要なら冒頭テキスト
        "text": "",
        "font_size": 72,
        "color": "white",
    },
    "audio": {
        "bgm_path": "",           # 空なら著作権フリーの環境音を自動生成
        "fade_sec": 1.0,
        "volume": 0.9,
        # 自動生成パッドのコード(Hz)。デフォルトは A メジャー系の癒し和音。
        "generated_chord_hz": [220.0, 277.18, 329.63, 440.0],
    },
    "generator": {
        "type": "procedural",     # procedural | kenburns | ai
        "procedural": {
            "style": "aurora",    # aurora | nebula | fractal | ocean
            "seed": 0,            # 0 ならランダム（固有性＝reused content 回避）
        },
        "kenburns": {
            "images_dir": "assets/images",
            "per_image_sec": 4.0,
            "zoom": 1.15,
        },
        "ai": {
            "provider": "replicate",   # replicate | fal
            "model": "",               # 例: "minimax/video-01" 等
            "prompt": (
                "ethereal surreal floating islands, bioluminescent waterfalls, "
                "dreamy pastel sky, slow cinematic camera, ultra detailed, 9:16 vertical"
            ),
            "api_key_env": "REPLICATE_API_TOKEN",
        },
    },
    "metadata": {
        "title_template": "{theme} 🌌 #shorts",
        "description_template": (
            "癒しの非現実映像。音量ONでどうぞ 🎧\n"
            "Relaxing surreal loop. Best with sound on.\n\n{hashtags}"
        ),
        "hashtags": ["#shorts", "#satisfying", "#relax", "#asmr", "#surreal", "#nature"],
    },
    "publish": {
        "youtube": {
            "enabled": False,
            "privacy": "public",          # public | unlisted | private
            "category_id": "24",          # 24 = Entertainment
            "client_secret_file": "client_secret.json",
            "token_file": "youtube_token.json",
        },
        # TikTok / Instagram / X は手動 or 各 API。README 参照。
    },
    "output": {
        "dir": "output",
    },
}


def _deep_merge(base: dict, override: dict) -> dict:
    out = copy.deepcopy(base)
    for key, val in (override or {}).items():
        if isinstance(val, dict) and isinstance(out.get(key), dict):
            out[key] = _deep_merge(out[key], val)
        else:
            out[key] = val
    return out


def load_config(path: str | None) -> dict[str, Any]:
    """YAML を読み、デフォルトとマージして返す。path が None ならデフォルト。"""
    if path is None:
        return copy.deepcopy(DEFAULTS)
    if yaml is None:
        raise RuntimeError(
            "PyYAML が必要です: pip install pyyaml\n"
            "(または --config を付けずにデフォルト設定で実行してください)"
        )
    with open(path, "r", encoding="utf-8") as f:
        user_cfg = yaml.safe_load(f) or {}
    return _deep_merge(DEFAULTS, user_cfg)
