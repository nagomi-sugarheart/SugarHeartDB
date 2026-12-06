# プロジェクト概要
このプロジェクトは、GitHub Pagesで公開する静的Webサイトの開発リポジトリです。

## 技術スタック
- Frontend: HTML5, CSS3, Vanilla JavaScript（フレームワークなし）
- Hosting: GitHub Pages
- 画像ホスティング: Cloudflare Pages（画像専用のGitHubリポジトリ7個。2026年12月にCloudinaryから移行）

## 画像管理
- **すべての画像は画像専用リポジトリ（`nagomi-sugarheart/sugarheartdb-img-*`）に置き、Cloudflare Pagesで配信する。** このリポジトリに画像ファイル（jpg/png/gif/webp/svg等）を追加しないこと。
- **置き先は必ず `scripts/img_hosting.py` の振り分けルールで決める。** デレステ以外（モバマス・ユニット・劇場・ポプマス・data・Favicon 等）はすべて `sugarheartdb-img-general`。デレステは更新終了のため `deresute1`〜`6` にほぼ満杯で振り分け済みで、追加分は基本 `deresute6`。
  - `python scripts/img_hosting.py <パス>` で置き先リポジトリと配信URLを表示。
  - `python scripts/img_hosting.py add <元ファイル> <パス>` で、置き先リポジトリの作業コピー（このリポジトリと同じ階層の `sugarheartdb-img-*`）へコピーする。その後、そのリポジトリで `main` にコミット・プッシュすると数十秒で配信される（クラウドのセッションでは先にリポジトリを追加・cloneすること）。
- 画像のURLは `https://sugarheartdb-img-{general|deresute1〜6}.pages.dev/{パス}.{拡張子}` の形式。**拡張子は必須。**
- **画質を落とさない:** 画像は元ファイルのまま置く（再圧縮・形式変換・縮小をしない）。ユーザーが素材として保存できることを重視している。
- フォルダ構成は従来の構成（`CinGeki/`, `Deresute/`, `Mobamas/`, `Popmas/`, `Unit/`, `data/` 等）をそのまま維持している。
- 1リポジトリは1GB以内、1ファイルは25MB以内（Cloudflare Pagesの上限）に収めること。`general` が1GBに近づいたら新しいリポジトリを作り、振り分けルールを追加する。
- Cloudinary（`res.cloudinary.com`）のURLは使わないこと。

## プロジェクト全体のコーディングルール
- **【重要】リンクとパスの指定:** 画像以外のCSS・JSの読み込みや別ページへのリンクは、必ず**相対パス**を使用すること。（絶対パス `/` から始めるのは禁止）
- **画像パスについて:** 画像は画像専用リポジトリの配信URL（`https://sugarheartdb-img-*.pages.dev/...`）を直接指定すること（相対パスにしない）。
- HTMLはセマンティックなタグ（`<header>`, `<main>`, `<article>` など）を適切に使用して構造化すること。
- モバイルファーストなレスポンシブデザインを心がけること。
- JavaScriptはモダンな構文（ES6以降）を使用し、グローバル変数の汚染を避けること。

## Claude Codeへの指示
- **回答言語:** ユーザーへの返答・質問・報告はすべて**日本語**で行うこと。
- **孤立ページの防止:** 新しいHTMLファイルを作成した場合は、必ず既存のページ（`index.html`など）からアクセスできるようにリンクを追加してください。どこのディレクトリに入れるべきかわからなかった場合はユーザーに質問をし、勝手な場所に配備しないでください。
- **【重要】sitemap.xmlの更新:** HTMLページを**追加・削除・URL変更**した場合は、必ず `python scripts/generate_sitemap.py` を実行して `sitemap.xml` を再生成し、コミットに含めること。sitemap.xml はサイト内の全ページを走査して自動生成されるため、手書きで編集しないこと（検索エンジンにページを認識させるための重要ファイル）。
- **【重要】一時作業スクリプトの管理:** アップロード・生成・移行などの**使い捨て（単発）スクリプトは、必ず `scripts/tmp/` の中に作成すること**（このフォルダは `.gitignore` で追跡対象外＝コミットされない）。そして**作業が終わったら削除し、フォルダを空に戻すこと**。リポジトリ直下や `scripts/` 直下に一時スクリプトを放置・コミットしないこと。恒久的に使うツール（`scripts/generate_sitemap.py`・`scripts/img_hosting.py`・`scripts/_generate_search_index.py`・各テンプレート）だけを `scripts/` 直下に置く。
- **仕様の確認:** 各機能の細かい要件は docs/ フォルダ内の仕様書を確認してください。
