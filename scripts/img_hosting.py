"""画像置き場（Cloudflare Pages × GitHubリポジトリ7個）の振り分けルール。

画像のパス（旧Cloudinaryの public_id と同じ。例: "Deresute/Event/GoJustGo/commu/0001a"）から、
置くべきリポジトリと配信URLを決める。新しい画像を追加するときも必ずこのルールに従うこと。

  python scripts/img_hosting.py Deresute/Event/GoJustGo/commu/0001a.jpg
    → repo: sugarheartdb-img-deresute3
      url : https://sugarheartdb-img-deresute3.pages.dev/Deresute/Event/GoJustGo/commu/0001a.jpg

  python scripts/img_hosting.py add ~/new.png Mobamas/Foo/Bar.png
    → 置き先リポジトリの作業コピーにコピーし、配信URLを表示（コミット・プッシュは別途）
"""
import sys
from urllib.parse import quote

OWNER = "nagomi-sugarheart"

# デレステは更新終了のため、各リポジトリをほぼ満杯（約900MB）まで詰めている。
# 振り分けは「パスの先頭一致」で、上から順に最初に当たったものを使う。
ROUTES = [
    ("Deresute/Event/NextChapter/", "deresute1"),
    ("Deresute/GuestCommu/", "deresute1"),
    ("Deresute/Other/", "deresute1"),
    ("Deresute/Event/DancingDead/", "deresute2"),
    ("Deresute/Event/OdoruFlagship/", "deresute2"),
    ("Deresute/Event/HappyNewYeah/", "deresute2"),
    ("Deresute/Event/GoJustGo/", "deresute3"),
    ("Deresute/Event/NetsujouEnamorar/", "deresute3"),
    ("Deresute/Event/OumuamuaKooun/", "deresute3"),
    ("Deresute/Memorial/", "deresute3"),
    ("Deresute/Event/CoCoNatsuHoliday/", "deresute4"),
    ("Deresute/Event/TakeMeTakeYou/", "deresute4"),
    ("Deresute/Event/DekobokoSpeedStar/", "deresute4"),
    ("Deresute/Derepo/", "deresute4"),
    ("Deresute/Event/SunFlower/", "deresute5"),
    ("Deresute/Event/InochiMoyashiteKoiseyoOtome/", "deresute5"),
    ("Deresute/Event/IdolProduce1st/", "deresute5"),
    ("Deresute/Eigyo/", "deresute5"),
    # 上に当てはまらないデレステ（カード・ストーリーコミュ・他アイドル等）は deresute6。
    # 1〜5がいっぱいのときの追加先もここ。
    ("Deresute/", "deresute6"),
]
# デレステ以外（モバマス・ユニット・劇場・ポプマス・data・Favicon 等）はすべて general。
DEFAULT = "general"

# URLに入れても安全な文字（それ以外は %エンコード）
_SAFE = "/+-_.~!*'()"


def repo_key(path: str) -> str:
    for prefix, key in ROUTES:
        if path.startswith(prefix):
            return key
    return DEFAULT


def repo_name(path: str) -> str:
    return f"sugarheartdb-img-{repo_key(path)}"


def url(path: str) -> str:
    """拡張子付きのパスから配信URLを返す。"""
    return f"https://{repo_name(path)}.pages.dev/{quote(path, safe=_SAFE)}"


def repo_dir(path: str) -> str:
    """画像リポジトリの作業コピーの場所（既定: このリポジトリと同じ階層）。環境変数 IMG_REPOS_DIR で変更可。"""
    import os

    base = os.environ.get("IMG_REPOS_DIR") or os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "..")
    )
    return os.path.join(base, repo_name(path))


def url_of(stem: str) -> str:
    """拡張子なしのパスから、画像リポジトリの作業コピーに実在するファイルを探して配信URLを返す。"""
    import glob
    import os

    hits = [p for p in glob.glob(glob.escape(os.path.join(repo_dir(stem), stem)) + ".*") if os.path.isfile(p)]
    if len(hits) != 1:
        raise SystemExit(f"{stem}.* が {repo_dir(stem)} に {len(hits)} 件あります（1件である必要があります）")
    return url(stem + os.path.splitext(hits[0])[1])


def add(src: str, path: str, force: bool = False) -> str:
    """画像ファイル src を、path（拡張子付き）の置き先リポジトリの作業コピーへコピーし、配信URLを返す。

    コミットとプッシュは別途行う（git -C <repo_dir> add/commit/push）。プッシュすると数十秒で配信される。
    """
    import os
    import shutil

    d = repo_dir(path)
    if not os.path.isdir(os.path.join(d, ".git")):
        raise SystemExit(
            f"{d} がありません。先に git clone --depth 1 "
            f"https://github.com/{OWNER}/{repo_name(path)} {d} を実行してください。"
        )
    dst = os.path.join(d, path)
    if os.path.exists(dst) and not force:
        raise SystemExit(f"{dst} はすでにあります（上書きするなら --force）")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    return url(path)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["add"]:
        # python scripts/img_hosting.py add <元ファイル> <置き先パス（拡張子付き）> [--force]
        force = "--force" in args
        rest = [a for a in args[1:] if a != "--force"]
        print(add(rest[0], rest[1], force))
    else:
        for p in args:
            print(f"repo: {repo_name(p)}\nurl : {url(p)}")
