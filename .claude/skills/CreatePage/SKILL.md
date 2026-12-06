# CreatePage スキル：イベントコミュページの作成（shot付・タブ形式）

動画から抽出したスクショ＋dialogues.csvと、コミュログ画像＋JSONを突合して、
イベント詳細ページにshot付・タブ形式のイベントコミュを組み込む。

**参考実装（テンプレート）: 凸凹スピードスター / Happy New Yeah！**
- 突合: `scripts/merge_dekoboko_commu.py` → `scripts/merged_commu.json`
- 画像の配置: `scripts/img_hosting.py`（手順4）
- HTML生成: `scripts/generate_dekoboko_commu_html.py`
- 完成ページ: `Deresute/Event/DekobokoSpeedStar.html` / `Deresute/Event/HappyNewYeah.html`

**【重要】スクリプト・データはイベント別の名前で作成する**（`merged_commu.json` を上書きしない）。
例: `merge_{event}_commu.py` → `merged_{event}_commu.json`、`generate_{event}_commu_html.py`。既存イベントのデータ（CreateYoutubeで再利用）を保護するため。

## ユーザーが毎回指定するもの
1. **スクショフォルダ**（例 `C:\Users\sawas\Downloads\comm_frames\{イベント名}_{日時}`）
   - `NNNN_dialogue_{秒}s.jpg`（動画フレーム）と `dialogues.csv` が入っている
2. **ログフォルダ**（例 `G:\マイドライブ\コミュ`）
   - 話ごとの `{イベント名}_{code}_log.json` と `{イベント名}_{code}_log.png`（code: Tr1/Tr2/OP/1〜5/ED）
   - **ファイル名の記号は全角のことがある**（例 `Happy New Yeah！_OP_log.json` の全角！）。ユーザー指定の
     イベント名の記号と実ファイル名が一致するか `ls` で確認し、プレフィックス変数で吸収すること
3. **YouTubeのURL**（埋め込み・再生ボタン用）
4. 対象のイベントページ（`Deresute/Event/*.html`。なければどこに作るかユーザーに確認）

## データの性質（重要な前提知識）
- **dialogues.csv** 列: `no,timestamp_s,frame_file,speaker,dialogue,center_text`（BOM付きUTF-8）
  - `timestamp_s` は**セリフが表示されきった時刻**。セリフの開始時刻は直前行の時刻とみなす
  - `center_text` に場所（事務所など）・話タイトルカード・Pの中央表示セリフが入る
  - フレームOCRのため**テキスト品質は高い**。ただし途中フレーム（タイピング途中）の部分テキストが混ざる
  - OCRが複数話者名を `center_text` に入れることがある（例: 瑞樹・比奈・裕子）
- **ログJSON** キー: `event_name, title, episode, episode_code, summary, conversation[{speaker,dialogue}]`
  - （）で囲まれた心の声など、CSVにない行を保持
  - ログ画像OCRのため**濁点落ち・小書き文字誤りが多い**（が→か、ず→す、ぁ→あ 等）
  - **メタデータ誤記に注意**: 凸凹ではOPのtitle/summaryが4話の複製だった。CSVのタイトルカード（center_text）と必ず照合する
  - ナレーション行がspeaker欄に入っていることがある（speakerが「（」で始まりdialogueが空）
  - Pのセリフはログにほぼ含まれない（CSVのみ）。Pの短い中央表示（「うなずく」等）はTOUCH表示済みフレーム＝完全表示

## 実行手順

### 1. データ調査
- CSVの `center_text` のみの行を全て列挙し、話の境界（行番号範囲）・場所ラベル・P中央セリフを分類する
- 全JSONの title/summary/episode_code をCSVのタイトルカードと照合し、誤記があれば正しい値を確定する
  （要約が復元できない場合はWeb検索をSonnetサブエージェントに依頼。見つからなければ暫定要約＋「※暫定」注記）

### 2. 突合スクリプトの作成・実行
`scripts/merge_dekoboko_commu.py` をコピーしてイベント用に調整する。調整箇所:
- CSV/JSONパス、場所ラベル集合 `LOCATIONS`、P中央セリフ `P_CENTER_LINES`
- セクション表（タブID・CSV行範囲・再生開始秒）※開始秒は手順5で補正
- `SPEAKER_NORMALIZE`（プロデューサー/なごみP→P、OCR揺れの話者名）
- `DISPLAY_FIXES`（イベント固有のOCR修正。初回は空でよい）

突合ロジックの要点（テンプレートに実装済み）:
- 完全表示のセリフは**CSVテキストを優先**（JSONより高品質）。JSONはshotなし行と途中フレームの補完に使う
- 記号（……。）のみのセリフ同士は同一とみなす／途中フレームはJSON行の前方部分と比較して救済
- 同一セリフの途中→完全フレームはshotを後のフレームに差し替え、重複行は除去
- **Pのセリフ（選択肢）はログJSONに存在しない**ため、話者がPの行は突合せず常にCSVのまま出力する
  （近い語を含むアイドルのセリフへ誤マージするのを防ぐ。Happy New Yeahで対応済み）
- **メタデータが正しいこともある**。凸凹ではOPが4話の複製だったが、Happy New YeahのOPは正しかった。
  CSVタイトルカードと照合し、正しければJSONの title/summary をそのまま使う
- センターテキストに本文と同一のナレーションが二重に入る場合（JSONで speaker==dialogue）は、
  JSON側をスキップしCSVのセンターテキスト側を採用して重複を防ぐ

### 3. 品質検証（Sonnetサブエージェントを並行活用）
- merge_report の「JSON未マッチ」「低類似」行を確認。P台詞はフレーム画像をReadで目視確認
- shotなし行（JSONのみ由来）に不自然な語があれば、**ログ画像との照合をSonnetサブエージェントに委任**
  （PILで縦長ログ画像を1500px程度にスライス→該当位置をReadで目視→正しい表記を報告させる）
- 確定した誤りを `DISPLAY_FIXES` に文脈付き置換で追加して再実行
- 完成データからランダムに数行選び、フレーム画像と話者・テキストの一致を抜き取り確認

### 4. 画像リポジトリへの配置
デレステの画像は `scripts/img_hosting.py` の振り分けで置き先が決まる（新しいイベントは基本 `sugarheartdb-img-deresute6`。
1GBを超えそうなら新しいリポジトリを作り、振り分けルールを追加する）。
- 置き先リポジトリを SugarHeartDB と同じ階層に clone しておく（`git clone --depth 1 https://github.com/nagomi-sugarheart/sugarheartdb-img-deresute6`）
- パス: `Deresute/Event/{イベント名}/commu/{NNNN}.jpg`（使用フレームのみ）と `.../log/{code}.png`。**拡張子は元ファイルのまま**
- `python scripts/img_hosting.py add <元ファイル> <パス>` でコピー（大量なら同じ関数 `img_hosting.add()` をループで呼ぶ）
- **画質は落とさない（再圧縮しない）。** ただし1ファイル25MB超はCloudflare Pagesに置けないので、その場合だけユーザーに相談する
- 画像リポジトリで `main` にコミット・プッシュし、数十秒後に配信URLが200になることを数枚確認する
- HTMLには `img_hosting.url(パス)` の配信URLを書く

### 5. 再生開始秒の算出
各話の開始秒 = **直前セリフの完了時刻**（タイトルカード表示開始）。
- タイトルカードの直前行の `timestamp_s` を床関数で秒に。直前行のtが無い場合は前後から均等補間
- 予告タブは動画冒頭（0）から
- この値をセクション表の `start_s` に反映して再実行

### 6. HTML生成・組み込み
`scripts/generate_dekoboko_commu_html.py` をコピーして調整し、断片を生成してイベントページに組み込む。
- タブ: **`tab-group` / `tab-list` / `tab-item` / `tab-panel`**（他ページとの共通デザイン）
  - `<section class="tab-group dss-commu">` > `<div class="tab-list">` > `<button class="tab-item" onclick="switchTab(this,'dss-{id}')">`
  - パネルは `<div class="tab-panel" data-tab="dss-{id}">`（先頭タブのみ `active` クラス付与）
  - `switchTab()` は common.js 既存。`.tab-panel` の表示切替はCSSの `.active` で行う
- 行: `.ev-dialog-row` + `.ev-shot` + `.ev-text > .ud-dialogue`（コピーボタン・話者バッジ・ライトボックス自動対応）
  - **shotなし行は `.ev-dialog-row no-shot`（`.ev-shot` を出さない）のままでよい**。CSSの
    `.dss-lines .ev-dialog-row.no-shot::before` がショット枠のプレースホルダー（ピンクの点線枠）を
    自動描画し、全行がshot付きレイアウトに揃う。あとからスクショを追加する場合は merged JSON の
    該当行に `frame` を設定して再生成すれば実画像に置き換わる（generatorの分岐は変更不要）
- 各タブ先頭: タイトルカード画像・話タイトル・要約・「▶ この話からYouTubeで再生」ボタン（`data-start`属性）
  - **話ごとの英語タイトルカードが動画に無いイベントもある**（Happy New Yeah等。予告カードと場所カードのみ）。
    その場合は各話先頭の場所カード（無ければ先頭セリフ）のフレームを `title_frame` に使う。
    先頭がセリフの話（例: 第2話）は先頭行を本文からも除外しないこと
- 各タブ末尾: `<details class="dss-log">` でコミュログ画像
- **CSSの `.dss-*` は style.css に定義済み**（凸凹で追加。白箱スタイルは `.dss-commu .tab-panel` に適用）。新規追加不要
  - タイトルカード画像は `.dss-title-card img { width:100%; max-width:100% }`、モバイルは
    `@media(max-width:640px)` で `.dss-ep-head` を縦積み・`.dss-title-card` を全幅にして画面はみ出しを防ぐ
  - **style.css を変更したら、コミュページの `<link href="style.css?v=YYYYMMDD">` のクエリを更新する**
    （モバイルブラウザは `style.css` を強くキャッシュするため。バージョンを上げないと旧CSSのまま
    表示され、タイトル画像のはみ出しや再生ボタンの未整形が起きる）
- 動画セクション（上から順に）:
  1. **楽曲MV用の `box-area`**（アイドルプロデュース以外のイベントで設置。MV未定ならプレースホルダー＋コメントアウトのiframe雛形）
  2. コミュ動画の `box-area`（`<iframe id="dss-player">`）
- ページ末尾に再生ボタン用の小さなIIFEスクリプトと `#sh-lightbox` div、`components/idol-badge.js` の読み込みを追加（DekobokoSpeedStar.htmlを参照）

### 7. 検索インデックス再生成
```bash
python scripts/_generate_search_index.py
```
対象ページのエントリが追加されたことを確認する（/add-copy スキル参照）。

### 8. 動作検証
- Desktopフォルダを `python -m http.server` で配信すると `<base href="/SugarHeartDB/">` がそのまま解決できる:
  `http://localhost:{port}/SugarHeartDB/Deresute/Event/{ページ}.html` をPlaywrightで開く
- タブ切替・再生ボタンのiframe src変化（`?start=秒&autoplay=1`）・画像のbroken有無・コンソールエラーを確認
- **検証後にサーバー停止・スクショ等の一時ファイル削除**（画像をリポジトリにコミットしない）

### 9. コミット
CLAUDE.local.md の方針に従いローカルコミットのみ（push・PR不要）。
突合スクリプト・merged_commu.json もコミットする（再生成・CreateYoutubeスキルで使用）。
