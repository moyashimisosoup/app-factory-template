# 新しいアプリ
目的・使い方・動作確認を記載する。index.html は依存なしの静的Webスターター。公開は別途承認・検証する。

## 公開前に試す
このスターターはHTML 1枚です。PRの固定headの index.html をAIに表示または添付してもらうか、GitHubのファイルページで Download raw file → 保存したHTMLをPCのブラウザで開きます。Pages・マージは不要です。任意で .github/workflows/html-preview.yml をアプリRepoにコピーすると、同じRepoのPR/手動実行でHTMLとハッシュのArtifactを取得できます。HTMLはCIで実行しません。PrivateはPrivateのまま。詳細は配布元 docs/WEB_PREVIEW.md。

## 公開を選んだ場合のみ
公開承認後、`.github/workflows/pages.yml` を使用し、対象Repoの Pages Source を GitHub Actions に設定して読み戻します。初回は Deploy approved site を手動実行、次回以降は既定ブランチpushで自動公開。公開対象は index.html のみ。未承認状態ではPagesを有効化せず、既存方式は別承認で変更します。
