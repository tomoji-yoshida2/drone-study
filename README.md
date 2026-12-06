# 二等無人航空機操縦士 学科 問題集（テスト版）

緑の安全管理士アプリと同じ型（`/workspace/quiz_app_template/quiz-app-template.html`）に、以前の二等学科アプリ（`/workspace/drone_app` v12.8、221問）を載せ替えた単一 HTML の復習アプリです。

- 本体：`index.html`（ブラウザで開くだけで動く。ビルド不要）
- 記録：その端末の localStorage のみ（キー `drone_quiz_v1` / `drone_pw_ok` / `drone_intro_closed`）
- パスワード：簡易パスワードゲートあり（SHA-256 ハッシュで照合。パスワード自体はここには書きません）。ソースを読める人は通れるので、カジュアルな訪問者を止める程度です
- 公開：https://tomoji-yoshida2.github.io/drone-study/ （GitHub Pages、`noindex,nofollow`）
- `tools/`（作り直し用スクリプト）と `shots/`（確認画面）は手元だけに置き、リポジトリには入れていません。作り直すときは `DRONE_PW_HASH=<ハッシュ> python3 tools/build.py`

## 作り直し方

```
node tools/extract_old.js        # 旧アプリ index.html → tools/old_extract.json（読み取りのみ）
python3 tools/build.py           # テンプレート＋データ → index.html
node tools/check_data.js         # 221問の問題文・選択肢・正解が旧アプリと一致するか
python3 tools/verify.py          # 390×844 の Playwright 確認（shots/ に画像）
```

`tools/build.py` に、航空法の条文対応（LAW）、比較カード（CMPDEF）、早見表（refTable）、APP_CONFIG があります。

## 元に戻す

- テンプレートそのままの状態：`git checkout before-port -- index.html`
- 移植後（パスワードなし）：`git checkout after-port -- index.html`
- パスワード付き：`git checkout after-pw -- index.html`
- 操縦の図解を入れる前：`git checkout before-sticks -- index.html`
- 操縦の図解入り：`git checkout after-sticks -- index.html`
- 図解7種を入れる前：`git checkout before-diagrams7 -- index.html`
- 図解7種入り：`git checkout after-diagrams7 -- index.html`
