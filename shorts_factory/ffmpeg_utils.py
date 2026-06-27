"""ffmpeg を subprocess 経由で叩く薄いユーティリティ。

外部 Python 依存を増やさないため、映像/音声の合成はすべて ffmpeg に委ねる。
ffmpeg / ffprobe はシステムにインストールされている必要がある
(macOS: `brew install ffmpeg`, Ubuntu: `sudo apt install ffmpeg`).
"""

from __future__ import annotations

import os
import shutil
import subprocess


class FFmpegNotFound(RuntimeError):
    pass


def ensure_ffmpeg() -> None:
    """ffmpeg が見つからなければ親切なエラーを出す。"""
    if shutil.which("ffmpeg") is None:
        raise FFmpegNotFound(
            "ffmpeg が見つかりません。インストールしてください:\n"
            "  macOS:  brew install ffmpeg\n"
            "  Ubuntu: sudo apt-get install -y ffmpeg\n"
            "  Windows: https://www.gnu.org/software/ffmpeg/ または winget install ffmpeg"
        )


def run(args: list[str], *, quiet: bool = True) -> None:
    """ffmpeg コマンドを実行。失敗時は stderr を含めて例外化。"""
    ensure_ffmpeg()
    cmd = ["ffmpeg", "-y"]
    if quiet:
        cmd += ["-hide_banner", "-loglevel", "error"]
    cmd += args
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            "ffmpeg 実行に失敗しました:\n"
            + " ".join(cmd)
            + "\n--- stderr ---\n"
            + proc.stderr
        )


def has_filter(name: str) -> bool:
    """指定の ffmpeg フィルタ/ソースが利用可能か。"""
    if shutil.which("ffmpeg") is None:
        return False
    out = subprocess.run(
        ["ffmpeg", "-hide_banner", "-filters"],
        capture_output=True,
        text=True,
    ).stdout
    return any(line.split()[1:2] == [name] for line in out.splitlines() if line.strip())


def find_font() -> str | None:
    """drawtext 用のフォントを探す。日本語が必要なら CJK フォントを優先。"""
    candidates = [
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
        "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
        "C:\\Windows\\Fonts\\YuGothM.ttc",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    return None
