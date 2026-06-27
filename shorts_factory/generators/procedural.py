"""手続き的映像生成器（APIキー不要・今すぐ動く）。

ffmpeg の合成ソース(gradients / mandelbrot)だけで、毎回シードの異なる
「非現実的で綺麗な」縦型ループ映像を作る。外部素材やAIキーが一切要らないので、
収益化前の検証・量産フェーズに最適。各レンダは固有なので "reused content" 対策にもなる。
"""

from __future__ import annotations

import os
import random
import tempfile
from typing import Any

from .base import Generator
from .. import ffmpeg_utils as ff


def _jitter(seed: int) -> random.Random:
    return random.Random(seed if seed else None)


class ProceduralGenerator(Generator):
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        self.pcfg = cfg["generator"]["procedural"]

    # --- スタイルごとの (入力ソース, 映像フィルタ) を返す ---
    def _style_graph(self, dur: float, rng: random.Random) -> tuple[list[str], str]:
        w, h, fps = self.video["width"], self.video["height"], self.video["fps"]
        style = self.pcfg.get("style", "aurora")
        seed = rng.randint(1, 10_000_000)
        # 構図に揺らぎを持たせて固有性を出す
        x0, y0 = rng.randint(0, w), rng.randint(int(h * 0.6), h)
        x1, y1 = rng.randint(0, w), rng.randint(0, int(h * 0.4))

        if style in ("nebula", "fractal"):
            # マンデルブロは自動ズームする＝非現実的な無限世界
            src = [
                "-f", "lavfi",
                "-i", f"mandelbrot=s={w}x{h}:r={fps}:rate={fps}:maxiter=400",
            ]
            if style == "nebula":
                # 柔らかい宇宙雲。彩度を抑えて強めにぼかし、青紫へ寄せる
                vf = (
                    f"hue=H=2*PI*t/{dur}:s=0.9,"
                    "gblur=sigma=10,"
                    "colorbalance=bs=0.30:bm=0.12:rs=-0.10:gm=-0.05,"
                    "eq=saturation=1.05:contrast=1.05:brightness=-0.03,"
                    "vignette=PI/5,"
                    "noise=alls=5:allf=t"
                )
            else:  # fractal
                # 夢のような無限ズーム。ネオンを抑え紫に寄せる
                vf = (
                    f"hue=H=-2*PI*t/{dur}:s=1.0,"
                    "gblur=sigma=4,"
                    "colorbalance=bm=0.15:rm=0.12:gs=-0.05,"
                    "eq=saturation=1.0:contrast=1.1:gamma=1.05,"
                    "vignette=PI/4,"
                    "noise=alls=6:allf=t"
                )
            return src, vf

        # gradients ベース (aurora / ocean)
        if style == "ocean":
            palette = "c0=0x001a2e:c1=0x004e7c:c2=0x00a8b5:c3=0x0a3d62"
            gtype, speed, sigma, hue_dir = "radial", 0.010, 18, ""
        else:  # aurora (デフォルト)
            palette = "c0=0x001018:c1=0x00ff9d:c2=0x6a00ff:c3=0x00d0ff"
            gtype, speed, sigma, hue_dir = "linear", 0.016, 14, ""

        src = [
            "-f", "lavfi",
            "-i", (
                f"gradients=s={w}x{h}:{palette}:nb_colors=4:type={gtype}:"
                f"seed={seed}:x0={x0}:y0={y0}:x1={x1}:y1={y1}:speed={speed}:r={fps}"
            ),
        ]
        vf = (
            f"hue=H={hue_dir}2*PI*t/{dur}:s=1.25,"
            f"gblur=sigma={sigma},"
            "vignette=PI/5,"
            "noise=alls=7:allf=t"
        )
        return src, vf

    def _render_base(self, out_path: str, dur: float, rng: random.Random) -> None:
        src, vf = self._style_graph(dur, rng)
        args = src + [
            "-t", f"{dur:.3f}",
            "-vf", vf,
            "-an",
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-r", str(self.video["fps"]),
            out_path,
        ]
        ff.run(args)

    def _boomerang(self, src: str, dst: str) -> None:
        """順再生＋逆再生でシームレスループ化（継ぎ目を完全に消す）。"""
        ff.run([
            "-i", src,
            "-filter_complex", "[0:v]reverse[r];[0:v][r]concat=n=2:v=1:a=0[v]",
            "-map", "[v]", "-an",
            "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-r", str(self.video["fps"]),
            dst,
        ])

    def produce(self, out_path: str) -> str:
        ff.ensure_ffmpeg()
        rng = _jitter(int(self.pcfg.get("seed", 0)))
        duration = float(self.video["duration_sec"])
        loopable = bool(self.video.get("loopable", True))

        if loopable:
            # 半分の尺を作ってブーメランで尺ちょうどに戻す＝完全ループ
            base_dur = max(duration / 2.0, 2.0)
            tmp = os.path.join(
                tempfile.gettempdir(), f"sf_base_{os.getpid()}_{rng.randint(0,1<<30)}.mp4"
            )
            try:
                self._render_base(tmp, base_dur, rng)
                self._boomerang(tmp, out_path)
            finally:
                if os.path.exists(tmp):
                    os.remove(tmp)
        else:
            self._render_base(out_path, duration, rng)
        return out_path
