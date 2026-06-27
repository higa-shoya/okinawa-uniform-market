"""AI 動画生成アダプタ（Replicate / fal.ai）。

「非現実的な絶景」を本物のAI動画モデル(Kling/Luma/Veo/Pika 等)で生成したい場合に使う。
**APIキーと費用が必要**(目安: 1クリップ $0.01〜$0.50 / Kling 約 $0.07/秒)。
キー未設定でも procedural/kenburns で代替できるよう、本モジュールは遅延importにしている。
"""

from __future__ import annotations

import os
import time
from typing import Any

from .base import Generator


class AIGenerator(Generator):
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        self.acfg = cfg["generator"]["ai"]

    def _require_requests(self):
        try:
            import requests  # type: ignore
            return requests
        except ImportError as e:  # pragma: no cover
            raise RuntimeError(
                "AI生成には requests が必要です: pip install requests"
            ) from e

    def _api_key(self) -> str:
        env = self.acfg.get("api_key_env", "REPLICATE_API_TOKEN")
        key = os.environ.get(env, "")
        if not key:
            raise RuntimeError(
                f"環境変数 {env} にAPIキーが設定されていません。\n"
                "  Replicate: https://replicate.com/account/api-tokens\n"
                "  fal.ai:    https://fal.ai/dashboard/keys\n"
                "キーが無い場合は generator.type を procedural にすれば無料で動きます。"
            )
        return key

    def _download(self, url: str, out_path: str) -> None:
        requests = self._require_requests()
        r = requests.get(url, stream=True, timeout=300)
        r.raise_for_status()
        with open(out_path, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 16):
                f.write(chunk)

    # --- Replicate ---
    def _replicate(self, out_path: str) -> str:
        requests = self._require_requests()
        key = self._api_key()
        model = self.acfg.get("model", "")
        if not model:
            raise RuntimeError(
                "generator.ai.model を指定してください "
                "(例: 'minimax/video-01', 'luma/ray', 'kwaivgi/kling-v1.6-standard')"
            )
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        body = {"input": {"prompt": self.acfg.get("prompt", "")}}
        url = f"https://api.replicate.com/v1/models/{model}/predictions"
        resp = requests.post(url, json=body, headers=headers, timeout=60)
        resp.raise_for_status()
        pred = resp.json()
        get_url = pred["urls"]["get"]

        # ポーリング
        for _ in range(120):  # 最大約10分
            time.sleep(5)
            pr = requests.get(get_url, headers=headers, timeout=60).json()
            status = pr.get("status")
            if status == "succeeded":
                output = pr["output"]
                video_url = output[-1] if isinstance(output, list) else output
                self._download(video_url, out_path)
                return out_path
            if status in ("failed", "canceled"):
                raise RuntimeError(f"Replicate 生成失敗: {pr.get('error')}")
        raise TimeoutError("Replicate 生成がタイムアウトしました")

    # --- fal.ai ---
    def _fal(self, out_path: str) -> str:
        requests = self._require_requests()
        key = self._api_key()
        model = self.acfg.get("model", "")
        if not model:
            raise RuntimeError("generator.ai.model を指定してください (例: 'fal-ai/kling-video')")
        headers = {"Authorization": f"Key {key}", "Content-Type": "application/json"}
        resp = requests.post(
            f"https://fal.run/{model}",
            json={"prompt": self.acfg.get("prompt", "")},
            headers=headers,
            timeout=600,
        )
        resp.raise_for_status()
        data = resp.json()
        video = data.get("video") or data.get("videos", [{}])[0]
        video_url = video["url"] if isinstance(video, dict) else video
        self._download(video_url, out_path)
        return out_path

    def produce(self, out_path: str) -> str:
        provider = self.acfg.get("provider", "replicate")
        if provider == "replicate":
            return self._replicate(out_path)
        if provider == "fal":
            return self._fal(out_path)
        raise ValueError(f"未知の AI provider: {provider} (replicate | fal)")
