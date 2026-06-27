"""映像ソース生成器の抽象基底。

各生成器は「音声なしの 9:16 動画クリップ」を produce し、その mp4 パスを返す。
BGM 合成・フェード・テキスト・最終エンコードは compose.py が担当する（責務分離）。
"""

from __future__ import annotations

import abc
from typing import Any


class Generator(abc.ABC):
    def __init__(self, cfg: dict[str, Any]):
        self.cfg = cfg
        self.video = cfg["video"]

    @abc.abstractmethod
    def produce(self, out_path: str) -> str:
        """音声なしの縦型クリップを out_path に生成し、そのパスを返す。"""
        raise NotImplementedError
