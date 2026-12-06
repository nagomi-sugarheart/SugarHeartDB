# imgup スキル：リポジトリ内の画像 → 画像リポジトリ（Cloudflare Pages）へ移動

SugarHeartDB に誤って追加された画像（またはユーザーが置いた新しい画像）を、画像専用リポジトリ
（`nagomi-sugarheart/sugarheartdb-img-*`）へ移し、HTMLのパスを配信URLに置換して、SugarHeartDB からは画像ファイルを削除する。

## 実行手順

### 1. 対象画像の特定

SugarHeartDB 内の画像ファイル（jpg/jpeg/png/gif/webp/svg/mp4/webm）を探す。

```bash
git -C /home/user/SugarHeartDB ls-files -o -c --exclude-standard | grep -iE '\.(jpe?g|png|gif|webp|svg|mp4|webm)$'
```

各画像の**リポジトリ内パス（例: `Mobamas/Foo/Bar.png`）がそのまま画像リポジトリでのパス**になる。

### 2. 置き先の確認と clone

```bash
cd /home/user/SugarHeartDB
python scripts/img_hosting.py Mobamas/Foo/Bar.png   # 置き先リポジトリと配信URLを表示
```

置き先リポジトリが SugarHeartDB と同じ階層に無ければ clone する（クラウドのセッションでは先にリポジトリを追加する）:

```bash
git clone --depth 1 https://github.com/nagomi-sugarheart/sugarheartdb-img-general /home/user/sugarheartdb-img-general
```

### 3. コピー

```bash
python scripts/img_hosting.py add Mobamas/Foo/Bar.png Mobamas/Foo/Bar.png
```

- **画質は落とさない**（再圧縮・形式変換・縮小をしない）。元ファイルのまま置く
- 1ファイル25MB超はCloudflare Pagesに置けないので、ユーザーに相談する

### 4. 画像リポジトリでコミット・プッシュ

```bash
git -C /home/user/sugarheartdb-img-general add -A
git -C /home/user/sugarheartdb-img-general commit -m "画像追加: Mobamas/Foo/Bar.png"
git -C /home/user/sugarheartdb-img-general push origin main
```

数十秒後に配信URLが 200 を返すことを確認する（`curl -s -o /dev/null -w "%{http_code}" <URL>`）。

### 5. HTMLのパス置換

相対パスやGitHub上のURLで参照している箇所を、`python scripts/img_hosting.py <パス>` が表示する配信URLに置き換える。

### 6. SugarHeartDB から画像ファイルを削除

配信を確認できた画像だけ `git rm`（未追跡なら削除）する。

### 7. コミット・プッシュ・PR作成

```bash
git add -A
git commit -m "画像を画像リポジトリへ移動し、HTMLのパスを更新"
git push -u origin <current-branch>
```

PRが存在しない場合は作成する。

## 注意事項

- 配信を確認できなかった画像は SugarHeartDB から削除しない
- 置き先は必ず `scripts/img_hosting.py` の振り分けルールに従う（デレステ以外は `general`、デレステの追加分は基本 `deresute6`）
- 画像リポジトリが1GBに近づいたら、新しいリポジトリを作って振り分けルールを追加する
