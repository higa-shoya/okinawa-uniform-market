# 🌌 shorts_factory — バズるYouTubeショート自動生成パイプライン

「**声なし・BGMのみ・言葉なしで世界中が見られる、綺麗で非現実的なループ映像**」を
リサーチ結果に基づいて自動生成し、各SNSへ展開して**収益化**するためのツール群です。

バズり要因のディープリサーチは **[`research/viral-shorts-strategy.md`](research/viral-shorts-strategy.md)** に
まとめ、その結論をそのまま本パイプラインのデフォルト値に落とし込んでいます。

---

## 何ができて、何に外部依存があるか（正直版）

| 機能 | 状態 | 必要なもの |
|------|------|-----------|
| 綺麗な非現実映像の生成（手続き的） | ✅ **今すぐ無料で動く** | `ffmpeg` のみ |
| 写真からのKen Burns動画化 | ✅ 動く | `ffmpeg` + 著作権クリアな写真 |
| 著作権フリーBGMの自動生成 | ✅ 動く | `ffmpeg` のみ |
| 9:16・SNS共通マスター書き出し | ✅ 動く | `ffmpeg` のみ |
| 本物のAI動画(Kling/Luma/Veo等)生成 | 🔌 アダプタ実装済 | **APIキー＋費用**(目安 $0.01〜$0.5/本) |
| YouTube自動投稿 | 🔌 実装済 | Google OAuth 認証情報 |
| TikTok/Instagram/X 投稿 | 📝 手順整備 | 各社API審査 or 手動 |
| 収益化（YPP承認・広告収益） | 🎯 ゴール | 登録者・再生数の条件達成（後述） |

> **重要**: AI動画生成・SNS自動投稿・実際の収益化は、いずれも**あなたのアカウントとAPIキー/費用**が前提です。
> コードはその準備が整えば即動くように作ってあり、準備が無くても**手続き的生成だけで高品質な量産が今日から可能**です。

---

## クイックスタート（APIキー不要）

```bash
# 1) ffmpeg を用意
brew install ffmpeg            # macOS
# sudo apt-get install -y ffmpeg   # Ubuntu

# 2) （任意）YAML設定を使うなら
pip install pyyaml

# 3) リポジトリルートで実行 — オーロラ風のループShortを1本生成
python3 -m shorts_factory.pipeline --style aurora --duration 10

# 4) 4スタイルまとめてデモ生成
bash shorts_factory/scripts/make_demo.sh
```

出力は `output/` に `*.mp4`（9:16・BGM付き）と `*.json`（タイトル/説明/タグ）で保存されます。

### スタイル

| style | 見た目 | 生成方法 |
|-------|--------|----------|
| `aurora` | 流れるオーロラ（緑×紫×水色） | gradients + 色相回転 |
| `nebula` | 宇宙の星雲・無限ズーム | mandelbrot + 彩度強調 |
| `fractal` | 無限フラクタル世界 | mandelbrot + 逆回転 |
| `ocean` | 発光する深海 | radial gradients |

`seed: 0`（デフォルト）なら毎回構図・色が変わり、**1本1本が固有**になります
（YouTube 2026 の「使い回しコンテンツ」規制対策）。

---

## 使い方いろいろ

```bash
# まとめて5本
python3 -m shorts_factory.pipeline --style nebula --count 5

# 設定ファイルで細かく制御
cp shorts_factory/config.example.yaml my.yaml   # 編集して…
python3 -m shorts_factory.pipeline --config my.yaml --count 3

# 好きなBGMを使う（config の audio.bgm_path にパス指定）
# 生成して YouTube へ自動投稿
python3 -m shorts_factory.pipeline --publish
```

---

## 本物のAI動画生成を使う（任意・課金）

「非現実的な絶景」をAIモデルで作りたい場合。`config` を次のように:

```yaml
generator:
  type: ai
  ai:
    provider: replicate          # または fal
    model: kwaivgi/kling-v1.6-standard   # 例
    prompt: "ethereal floating islands, bioluminescent waterfalls, 9:16 vertical"
    api_key_env: REPLICATE_API_TOKEN
```

```bash
pip install requests
export REPLICATE_API_TOKEN=xxxxx
python3 -m shorts_factory.pipeline --config my.yaml
```

生成されたAIクリップも自動で 9:16 化・BGM合成されます。
モデル/価格は [`research`](research/viral-shorts-strategy.md) の出典を参照
（Kling 約 $0.07/秒、Luma ~$0.075/本 など）。

---

## YouTube 自動投稿のセットアップ

1. [Google Cloud Console](https://console.cloud.google.com/) でプロジェクト作成
2. **YouTube Data API v3** を有効化
3. OAuth 同意画面を構成 → **デスクトップアプリ**の認証情報を作成
4. JSON を `client_secret.json` としてリポジトリルートに配置
5. 依存を入れる:
   ```bash
   pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
   ```
6. `config` で `publish.youtube.enabled: true` にして実行 → 初回のみブラウザ認証

> `client_secret.json` / `youtube_token.json` は `.gitignore` 済み。**絶対にコミットしないでください。**

### 他SNSへの横展開
同一の `output/*.mp4` をそのまま投稿できます（全て 9:16 共通仕様）。
- **TikTok**: Content Posting API（要審査）または手動
- **Instagram Reels**: Graph API（プロアカウント＋審査）または手動
- **X**: API v2（有料枠）または手動

---

## 毎日自動で量産する（cron 例）

```cron
# 毎日 09:00 に nebula を3本生成して YouTube 投稿
0 9 * * * cd /path/to/okinawa-uniform-market && \
  /usr/bin/python3 -m shorts_factory.pipeline --config my.yaml --style nebula --count 3 --publish >> shorts.log 2>&1
```

---

## 収益化（ゴール）までの道筋

YouTubeパートナープログラム(YPP)条件（2026年・[出典](research/viral-shorts-strategy.md)）:

- **早期アクセス**: 登録者500 + 90日で300万Shorts再生
- **広告収益（フル）**: 登録者1,000 + 90日で**1,000万Shorts再生**（または4,000時間）
- Shorts RPM 目安: 1,000再生あたり $0.03〜$0.10

**運用戦略**:
1. 本ツールで固有の高品質ループを毎日量産
2. 4SNSへ横展開してリーチ最大化
3. 90日ローリングで再生を積み上げ、500→1,000登録を突破
4. YPP承認後は**原音/フリーBGM中心**でRPMを最大化（本ツールはデフォルトでフリー音源）

---

## アーキテクチャ

```
shorts_factory/
├── research/viral-shorts-strategy.md   # ← ディープリサーチ結果（全ての根拠）
├── pipeline.py        # CLI: 生成→合成→メタ→投稿 のオーケストレーション
├── config.py          # 設定+リサーチ準拠デフォルト
├── compose.py         # 9:16化・BGM合成・フェード・フック（ffmpeg）
├── metadata.py        # タイトル/説明/タグ生成（日英併記でリーチ拡大）
├── ffmpeg_utils.py    # ffmpeg 薄ラッパ
├── generators/
│   ├── procedural.py  # 無料・APIキー不要の非現実映像（既定）
│   ├── kenburns.py    # 写真→ゆっくりズーム動画
│   └── ai_provider.py # Replicate / fal.ai アダプタ（要キー）
└── publish/
    └── youtube.py     # YouTube Data API アップローダ（要OAuth）
```

責務分離: **generator が無音クリップを作り、compose が音と仕上げを担う**ので、
映像ソース（手続き/写真/AI）を差し替えても後段は不変です。

---

## トラブルシュート
- `ffmpeg が見つかりません` → 上記コマンドでインストール。
- 冒頭フックの日本語が出ない → CJKフォント（Noto Sans CJK等）を入れると `ffmpeg_utils.find_font()` が拾います。
- AI生成が `401` → APIキーの環境変数名と `api_key_env` の一致を確認。
