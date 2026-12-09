# AI共通の導入手順

1. 本人がPrivate Factoryを用意し、READMEとAGENTS.mdの最新版を確認。AIへはAGENTS.mdをファイルまたはテキストで渡せる。自動読込みを前提にしない。
2. GitHubの Settings > Applications > Installed GitHub Apps で各AIの接続範囲と権限を確認。可能なら Only select repositories で開発対象のアプリRepoだけを選ぶ。Factoryを除外する（読取り専用を強制できる場合のみ例外）。OAuth・CLI・ブラウザ・別コネクタでもFactory書込み権限を与えない。アカウント全体のアクセスを限定できない製品ではFactory操作を手動にする。単にAIに「触らないで」と指示するだけでは技術的に隔離できない。
3. 本人が権限分離を確認できるまで FACTORY_ENABLED / FACTORY_CONTROL_ISOLATED を設定しない。既に有効なら停止・必要ならPAT失効を検討。これらは本人の確認でありAI連携の実際の権限を自動判定しない。
4. AIへ共通起動文（下記）と正本を提供する。認証値は提供しない。
5. [能力確認票](COMPATIBILITY.md)に実際に確認できた機能を記録する。接続や試験に成功していない操作は未確認とする。
6. [手動モード](MANUAL.md)を常に利用可能にする。AI別ガイド: [Muse](MUSE.md) / [Muse Code](MUSE_CODE.md) / [ChatGPT](CHATGPT.md) / [その他CLI](CLI.md)。

共通起動文（利用者が所有者/Repoを置換）:
> App Factoryを使用します。Factoryは <owner>/<repo> です。提供した最新AGENTS.mdに従い、Factoryには書き込まず、許可済みの開発対象Repoでのみ作業してください。読めたルールの版と操作能力、未確認事項を明示し、権限がなければ手動の申請文や差分を提示してください。承認・認証・公開・削除を勝手に行わないでください。

Webアプリの変更案では、[公開前プレビュー標準](../WEB_PREVIEW.md) を適用する。PR headのHTMLと同じものを、許可済みの操作画面・添付・固定commitリンクの順で実際に利用可能な方法として返す。未対応を明記し、Private公開や未承認サービスへの転送はしない。
