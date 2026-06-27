"""Ken Burns 生成器：静止画(綺麗な風景写真など)にゆっくりズーム/パンを掛けて動画化。

AIキー不要。手持ちの著作権クリアな高解像度写真を `assets/images/` に置けば、
非現実的でなくとも「綺麗な景色のループ」を量産できる。
"""

from __future__ import annotations

import glob
import os
from typing import Any

from .base import Generator
from .. import ffmpeg_utils as ff


class KenBurnsGenerator(Generator):
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        self.kcfg = cfg["generator"]["kenburns"]

    def _images(self) -> list[str]:
        base = self.kcfg.get("images_dir", "assets/images")
        files: list[str] = []
        for ext in ("jpg", "jpeg", "png", "webp", "JPG", "JPEG", "PNG"):
            files.extend(glob.glob(os.path.join(base, f"*.{ext}")))
        return sorted(files)

    def produce(self, out_path: str) -> str:
        ff.ensure_ffmpeg()
        images = self._images()
        if not images:
            raise FileNotFoundError(
                f"{self.kcfg.get('images_dir')} に画像がありません。"
                "綺麗な高解像度写真(著作権クリア)を置いてください。"
            )

        w, h, fps = self.video["width"], self.video["height"], self.video["fps"]
        per = float(self.kcfg.get("per_image_sec", 4.0))
        zoom = float(self.kcfg.get("zoom", 1.15))
        frames = int(per * fps)

        # 必要枚数だけ使って総尺を duration_sec に合わせる
        n = max(1, round(float(self.video["duration_sec"]) / per))
        chosen = (images * ((n // len(images)) + 1))[:n]

        inputs: list[str] = []
        filters: list[str] = []
        for i, img in enumerate(chosen):
            # 静止画は1フレームとして渡し、zoompan の d=frames で尺を作る。
            # (-loop すると zoompan の d 倍率でフレーム爆発を起こすので使わない)
            inputs += ["-i", img]
            # 9:16 にカバー→クロップしてから、出力解像度のままゆっくりズームイン
            # (大きな中間キャンバスを作らずメモリを抑える)
            zexpr = f"min(zoom+{(zoom-1)/frames:.6f},{zoom})"
            filters.append(
                f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
                f"crop={w}:{h},setsar=1,"
                f"zoompan=z='{zexpr}':d={frames}:x='iw/2-(iw/zoom/2)':"
                f"y='ih/2-(ih/zoom/2)':s={w}x{h}:fps={fps},"
                f"setsar=1[v{i}]"
            )

        if n == 1:
            fc = filters[0].replace("[v0]", "[v]")
        else:
            concat_in = "".join(f"[v{i}]" for i in range(n))
            fc = ";".join(filters) + f";{concat_in}concat=n={n}:v=1:a=0[v]"

        ff.run(inputs + [
            "-filter_complex", fc,
            "-map", "[v]", "-an",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            out_path,
        ])
        return out_path
