"""リサーチ準拠のメタデータ生成（タイトル/説明/タグ）。

声なし映像は全言語圏に届くので、タイトル/タグは日英併記でリーチを広げる。
トレンド曲を使わない方針＝原音/フリー音源で収益(RPM)を最大化する前提。
"""

from __future__ import annotations

from typing import Any

# スタイル → 見栄えするテーマ語（タイトル用）
STYLE_THEME = {
    "aurora": "Aurora Dream オーロラの夢",
    "nebula": "Cosmic Nebula 宇宙の星雲",
    "fractal": "Infinite Fractal 無限のフラクタル",
    "ocean": "Glowing Ocean 光る海",
}


def build_metadata(cfg: dict[str, Any]) -> dict[str, Any]:
    m = cfg["metadata"]
    gtype = cfg["generator"]["type"]
    if gtype == "procedural":
        style = cfg["generator"]["procedural"].get("style", "aurora")
        theme = STYLE_THEME.get(style, "Surreal Loop")
    elif gtype == "ai":
        theme = "AI Surreal World"
    else:
        theme = "Scenic Loop 癒しの風景"

    hashtags = m.get("hashtags", [])
    title = m.get("title_template", "{theme} #shorts").format(theme=theme)
    # Shorts はタイトル100文字制限。安全側で切る。
    title = title[:100]
    description = m.get("description_template", "{hashtags}").format(
        theme=theme, hashtags=" ".join(hashtags)
    )
    # タグはハッシュタグから # を除去
    tags = [t.lstrip("#") for t in hashtags]

    return {
        "title": title,
        "description": description,
        "tags": tags,
        "theme": theme,
    }
