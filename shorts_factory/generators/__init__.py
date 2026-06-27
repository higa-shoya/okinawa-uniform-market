"""映像ソース生成器。共通インターフェイスで procedural / kenburns / ai を切替える。"""

from __future__ import annotations

from typing import Any

from .base import Generator
from .procedural import ProceduralGenerator
from .kenburns import KenBurnsGenerator
from .ai_provider import AIGenerator


def build_generator(cfg: dict[str, Any]) -> Generator:
    gtype = cfg["generator"]["type"]
    if gtype == "procedural":
        return ProceduralGenerator(cfg)
    if gtype == "kenburns":
        return KenBurnsGenerator(cfg)
    if gtype == "ai":
        return AIGenerator(cfg)
    raise ValueError(f"未知の generator.type: {gtype} (procedural | kenburns | ai)")
