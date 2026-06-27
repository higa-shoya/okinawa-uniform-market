# YouTube Shorts バズらせ方 ディープリサーチ（2026年版）

> 目的: 「声なし・BGMのみ・言葉がなくても見られる / 綺麗で非現実的な映像」で
> バズらせ、各SNSへ展開し、最終的に**収益化**する。
> 本書はリサーチ結果を、後段の自動生成パイプライン（`shorts_factory`）の
> パラメータへ直接マッピングできる形でまとめている。

最終更新: 2026-06-27

---

## 0. 結論（TL;DR）

| 要因 | 推奨値 | パイプラインの設定 |
|------|--------|---------------------|
| 動画の長さ | **8〜30秒**（短いほど視聴維持率が上がりやすい） | `video.duration_sec` |
| 視聴維持率 | **最重要指標**。30秒で85%＞60秒で50% | ループ設計・冒頭フック |
| 冒頭1〜3秒 | スワイプされない「掴み」が全て | `hook` / 強い色とモーション |
| ループ性 | シームレスループで**再生回数（replay）**が伸びる | `video.loopable: true` |
| 音声 | トレンド音源は再生↑だが**収益↓**。オリジナル/ロイヤリティフリーが収益最大 | `audio.bgm_path` |
| 投稿頻度 | 毎日1本以上。アルゴリズムが微audienceで継続テスト | スケジューラ/cron |
| オリジナル性 | 2026年は「使い回し・低労力AI量産」を厳しく取り締まり | 手続き生成＋独自編集で固有性を担保 |
| 収益化条件 | 1,000登録 + 90日で1,000万Shorts再生（または4,000時間） | ロードマップ参照 |

---

## 1. 2026年のShortsアルゴリズム（どう拡散するか）

- アップロード直後、YouTubeは数分以内に **登録者＋10〜100人程度の類似マイクロaudience** へ配信してテストする。
- 最初の **24〜48時間** で「スワイプされず見られたか（Viewed vs Swiped）」「視聴維持率」「シェア・コメント」が強ければ、7〜14日かけて配信先を拡大する。
- Shortsは**何度も新しいマイクロaudienceで再テスト**されるため、しばらく低再生でも、ある日突然伸びることがある（＝諦めずに本数を出す価値がある）。
- 2026年は**登録者500人未満の小規模チャンネルを優遇**する調整が入っており、新規参入に追い風。

**設計への落とし込み**
- 冒頭1〜3秒で「スワイプさせない」＝強い色彩・動き・非現実感を最初のフレームに置く。
- メタデータ（タイトル/タグ）の比重は下がっている。**映像と音の体験そのもの**で勝負する。
- 1本に賭けない。**毎日投下し、アルゴリズムの再テストに賭ける**運用が正解。

## 2. 視聴維持率とループ設計（最重要）

- Shortsは「総再生時間」より**視聴維持率（％）**を重視する。
  - 例: 30秒で85%維持 ＞ 60秒で50%維持。
  - 20秒で90%（18秒）視聴 ＞ 2分で30%視聴。
- **シームレスループ**は「もう一周」を誘発し、再生回数・維持率を底上げする。
  - 終端と先端が繋がる映像を作る（色相が一周する／ブーメラン＝順再生＋逆再生）。

**設計への落とし込み（パイプライン）**
- デフォルト尺は **8〜15秒**（`duration_sec`）。短尺で高維持率を狙う。
- 手続き生成は **色相を尺ちょうどで一周** させ、ループ継ぎ目を消す。
- `loopable: true` で「順＋逆」連結（ブーメラン）も選べる。

## 3. 「声なし・BGMのみ」で勝つための要件

「言葉なしで見られる」＝**世界中どの言語圏にも刺さる**＝拡散の天井が高い。これは大きな強み。

- 映像は **満足感（satisfying）/ 癒し（relaxing, ASMR的）/ 非現実（surreal, dreamy）** のいずれかに寄せる。
  - 例: オーロラ、星雲、ネオンの流体、無限にズームするフラクタル、発光する海、浮遊する島。
- 音はトレンド曲だと著作権ライセンス料で**収益が目減り**する。
  - **ロイヤリティフリー / オリジナルのアンビエントBGM**を使うと収益を最大化できる。
  - 本パイプラインはBGM未指定時に**著作権フリーの環境音パッドを自動生成**する。
- ボイスがない分、**音と映像のテンポの一致（ビジュアルのうねりと音の揺れの同期）**が体験品質を決める。

## 4. 2026年のオリジナル性・収益化ポリシー（落とし穴）

YouTubeは2026年、**使い回し（reused content）** と **低労力なAI量産** を強く取り締まっている。リジェクト理由の筆頭が「reused content」。

避けるべき:
- 映画/TV/他者クリップの無編集転載、ウォーターマーク付きの他SNS動画の再投稿。
- 同じストック映像＋AIボイスの量産テンプレ。

本パイプラインの対応:
- **手続き的生成**（ffmpegで毎回異なるシード・配色・モーションを合成）＝**世界に1つの固有映像**を作るので「使い回し」に当たらない。
- AI生成を使う場合も、独自の合成・カラーグレード・ループ編集を必ず重ねて固有性を出す。

## 5. 収益化（ゴール）までのロードマップ

YouTubeパートナープログラム（YPP）の主な条件（2026年）:

| ティア | 条件 |
|--------|------|
| 早期アクセス（ファンファンディング） | 登録者500人 + 90日で300万Shorts再生（または3,000時間） |
| 広告収益（フル） | 登録者1,000人 + 90日で**1,000万Shorts再生**（または4,000時間） |

- Shortsの収益単価は概ね **1,000再生あたり $0.03〜$0.10**（RPM）。
- ＝ 1,000万再生で月の広告収益はおおよそ **$300〜$1,000** レンジが目安。
- **トレンド曲を使うと単価が下がる**ため、収益化フェーズでは原音/フリー音源が有利。

**収益最大化の運用**
1. 毎日1本以上、固有の高品質ループShortsを投下（本パイプラインで自動化）。
2. 同一素材を **YouTube Shorts / TikTok / Instagram Reels / X** へ横展開（リーチ最大化）。
3. 90日ローリングで再生を積み上げ、まず500人→1,000人の登録を突破。
4. YPP承認後、原音BGM中心に切替えてRPMを最大化。
5. 伸びた配色・スタイル・尺を計測し、`config` にフィードバック（A/Bを回す）。

## 6. 各SNS横展開の要点

| プラットフォーム | 縦横比 | 推奨尺 | API自動投稿 | 備考 |
|------------------|--------|--------|-------------|------|
| YouTube Shorts | 9:16 | 8〜60秒 | ○ Data API v3（OAuth） | 本命。収益の主軸 |
| TikTok | 9:16 | 8〜60秒 | △ Content Posting API（審査要） | 拡散力最大 |
| Instagram Reels | 9:16 | 8〜90秒 | △ Graph API（プロ垢/審査要） | 保存数が重要 |
| X (Twitter) | 9:16/1:1 | 〜140秒 | ○ API v2（有料枠） | 早期拡散の起点 |

全プラットフォームで同一の **9:16・1080×1920・H.264/AAC・faststart** マスターを使い回せるよう、パイプラインの出力は共通仕様にしている。

---

## 出典 (Sources)

- [vidIQ – How the YouTube Algorithm Works in 2026](https://vidiq.com/blog/post/understanding-youtube-algorithm/)
- [vidIQ – How Does the YouTube Shorts Algorithm Work in 2026?](https://vidiq.com/blog/post/youtube-shorts-algorithm/)
- [Metricool – YouTube Shorts Algorithm 2026](https://metricool.com/youtube-shorts-algorithm/)
- [JoinBrands – YouTube Shorts Best Practices (2026)](https://joinbrands.com/blog/youtube-shorts-best-practices/)
- [vidIQ – YouTube Shorts Monetization in 2026](https://vidiq.com/blog/post/youtube-shorts-monetization/)
- [YouTube Help – Shorts monetization policies](https://support.google.com/youtube/answer/12504220?hl=en)
- [unkoa – YouTube Shorts Monetization Requirements 2026](https://www.unkoa.com/youtube-shorts-monetization-requirements/)
- [WaveSpeed – Complete Guide to AI Video Generation APIs in 2026](https://wavespeed.ai/blog/posts/complete-guide-ai-video-apis-2026/)
- [UlazAI – Runway vs Kling vs Luma vs Pika vs Sora 2026](https://ulazai.com/ai-video-models-guide-2025/)
</content>
</invoke>
