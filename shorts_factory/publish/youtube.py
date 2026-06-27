"""YouTube Shorts アップローダ（YouTube Data API v3 / OAuth）。

セットアップ（初回のみ）:
 1. Google Cloud Console でプロジェクト作成 → "YouTube Data API v3" を有効化
 2. OAuth 同意画面を構成し、デスクトップアプリの認証情報を作成
 3. ダウンロードした JSON を `client_secret.json` として配置
 4. 依存をインストール:
      pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
 5. 初回実行時にブラウザ認証 → `youtube_token.json` に保存され以降は自動

注意:
 - 9:16 かつ 3分以内なら自動的に Shorts として扱われる(本文/タイトルに #Shorts も推奨)。
 - API キー単体では不可。OAuth(動画アップロード権限)が必須。
"""

from __future__ import annotations

import os
from typing import Any

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def _load_credentials(client_secret_file: str, token_file: str):
    try:
        from google.auth.transport.requests import Request
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError as e:  # pragma: no cover
        raise RuntimeError(
            "YouTube 投稿には以下が必要です:\n"
            "  pip install google-api-python-client google-auth-oauthlib google-auth-httplib2"
        ) from e

    creds = None
    if os.path.exists(token_file):
        creds = Credentials.from_authorized_user_file(token_file, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(client_secret_file):
                raise FileNotFoundError(
                    f"{client_secret_file} がありません。Google Cloud Console で OAuth "
                    "クライアント(デスクトップ)を作成し配置してください。"
                )
            flow = InstalledAppFlow.from_client_secrets_file(client_secret_file, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_file, "w", encoding="utf-8") as f:
            f.write(creds.to_json())
    return creds


def upload(video_path: str, meta: dict[str, Any], cfg: dict[str, Any]) -> str:
    """動画をアップロードし、動画IDを返す。"""
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    ycfg = cfg["publish"]["youtube"]
    creds = _load_credentials(ycfg["client_secret_file"], ycfg["token_file"])
    youtube = build("youtube", "v3", credentials=creds)

    body = {
        "snippet": {
            "title": meta["title"],
            "description": meta["description"],
            "tags": meta.get("tags", []),
            "categoryId": ycfg.get("category_id", "24"),
        },
        "status": {
            "privacyStatus": ycfg.get("privacy", "public"),
            "selfDeclaredMadeForKids": False,
        },
    }
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  アップロード {int(status.progress() * 100)}%")
    video_id = response["id"]
    print(f"✅ YouTube 公開: https://youtube.com/shorts/{video_id}")
    return video_id
