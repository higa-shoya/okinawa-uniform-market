"""映像クリップ + BGM を、SNS共通の縦型マスター(9:16/H.264/AAC/faststart)へ合成。

- 映像はソースに依らず 9:16 にカバー＆トリム（procedural/kenburns/ai を統一的に扱える）
- BGM 未指定なら著作権フリーの環境音パッドを自動生成（収益のRPMを最大化）
- リサーチ準拠で in/out フェード、任意の冒頭フックテキストを付与
"""

from __future__ import annotations

import os
from typing import Any

from . import ffmpeg_utils as ff


def _escape_drawtext(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace(":", "\\:")
        .replace("'", "’")
        .replace(",", "\\,")
        .replace("%", "\\%")
    )


def _ambient_expr(chord_hz: list[float]) -> str:
    """和音のサイン波を合成したアンビエント式を作る（aevalsrc 用）。"""
    n = max(1, len(chord_hz))
    amp = 0.8 / n
    return "+".join(f"{amp:.3f}*sin(2*PI*{hz}*t)" for hz in chord_hz)


def compose(visual_path: str, out_path: str, cfg: dict[str, Any]) -> str:
    ff.ensure_ffmpeg()
    v = cfg["video"]
    a = cfg["audio"]
    hook = cfg["hook"]

    w, h, fps = v["width"], v["height"], v["fps"]
    dur = float(v["duration_sec"])
    vfade = float(v.get("fade_sec", 0.5))
    afade = float(a.get("fade_sec", 1.0))
    vol = float(a.get("volume", 0.9))

    # ---- 映像チェーン（9:16 にカバー → トリム → フェード）----
    vchain = [
        f"scale={w}:{h}:force_original_aspect_ratio=increase",
        f"crop={w}:{h}",
        f"fps={fps}",
        f"trim=0:{dur}",
        "setpts=PTS-STARTPTS",
        "setsar=1",
    ]

    # 冒頭フック（最初の3秒だけテキスト表示）。言葉なしが基本なので任意。
    if hook.get("enabled") and hook.get("text"):
        font = ff.find_font()
        if not ff.has_filter("drawtext"):
            print("⚠️  この ffmpeg は drawtext 非対応のため冒頭フックをスキップしました"
                  "(libfreetype 付きの ffmpeg が必要)")
        elif font:
            txt = _escape_drawtext(hook["text"])
            vchain.append(
                f"drawtext=fontfile='{font}':text='{txt}':"
                f"fontcolor={hook.get('color','white')}:fontsize={hook.get('font_size',72)}:"
                "x=(w-text_w)/2:y=h*0.12:box=1:boxcolor=black@0.35:boxborderw=20:"
                "enable='lt(t\\,3)'"
            )
        else:
            print("⚠️  フォントが見つからないため冒頭フックをスキップしました")

    vchain += [
        f"fade=t=in:st=0:d={vfade}",
        f"fade=t=out:st={max(dur - vfade, 0):.3f}:d={vfade}",
        "format=yuv420p",
    ]
    vfilter = "[0:v]" + ",".join(vchain) + "[v]"

    # ---- 音声入力 ----
    bgm_path = a.get("bgm_path") or ""
    inputs = ["-i", visual_path]
    if bgm_path and os.path.exists(bgm_path):
        inputs = ["-stream_loop", "-1", "-i", bgm_path, "-i", visual_path]
        # 入力順が変わるのでマップを合わせる: 0=bgm, 1=visual
        vfilter = "[1:v]" + ",".join(vchain) + "[v]"
        achain = [
            "aresample=44100",
            f"volume={vol}",
            f"afade=t=in:d={afade}",
            f"afade=t=out:st={max(dur - afade, 0):.3f}:d={afade}",
            f"atrim=0:{dur}",
        ]
        afilter = "[0:a]" + ",".join(achain) + "[a]"
    else:
        expr = _ambient_expr(a.get("generated_chord_hz", [220.0, 277.18, 329.63, 440.0]))
        inputs += ["-f", "lavfi", "-i", f"aevalsrc={expr}:s=44100:d={dur}"]
        achain = [
            "tremolo=f=0.18:d=0.6",
            "aecho=0.8:0.88:880|1320:0.3|0.2",
            "lowpass=f=2200",
            f"volume={vol}",
            f"afade=t=in:d={afade}",
            f"afade=t=out:st={max(dur - afade, 0):.3f}:d={afade}",
        ]
        afilter = "[1:a]" + ",".join(achain) + "[a]"

    filter_complex = vfilter + ";" + afilter

    ff.run(inputs + [
        "-filter_complex", filter_complex,
        "-map", "[v]", "-map", "[a]",
        "-t", f"{dur}",
        "-c:v", "libx264", "-profile:v", "high", "-crf", "20", "-preset", "medium",
        "-pix_fmt", "yuv420p", "-r", str(fps),
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2",
        "-movflags", "+faststart",
        out_path,
    ])
    return out_path
