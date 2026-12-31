# <img src="site/guide/icons/app-factory.svg" width="36" height="36" alt=""> App Factory Basic
AIとつくる、自分だけのアプリ工房。 / v0.2.0-preview

**MITライセンスの公開開発プレビュー（正式配布前）。オフラインCI検証済み。別アカウントでのTemplate複製・PAT・実Repo生成は未検証。**

GitHub Issueでアプリの採用を記録し、本人が確認・承認してActionsを実行した場合だけ、自分のアカウントにリポジトリを作成する仕組みです。Session Deckは不要です。ChatGPT、Muse等のAIから独立したコアです。AI別の接続実地検証は未完了。

**重要:** [権限分離の手順](docs/ai/START_HERE.md)を先に確認。FactoryへのAI書込みを禁止し、分離できない場合は自動作成を有効にしない。

[始め方とAIに渡す文章](docs/QUICKSTART.md) · [初期ファイルをブラウザで準備する](https://moyashimisosoup.github.io/app-factory-template/guide/starter.html) · [改修設計と検収条件](docs/FACTORY_REVISION.md)

自動作成の設定は任意です。まずWebアプリを試す場合は、上の「始め方」から進めます。

## 初回の設定（個人アカウント専用）

正式配布の案内後、または本人が承認した実地検証として、次の手順を実施してください。配布元はPublicですが、自分の受付Factoryは必ずPrivateにします。

1. [配布元](https://github.com/moyashimisosoup/app-factory-template) の `Use this template` を選び、**自分の個人アカウントにPrivate** のリポジトリ（例 `app-factory`）を作る。ボタンがまだ表示されない場合は管理者のTemplate設定を待つ。ZIPをGitHubに置くだけでは動きません。
2. Settings > General > Features で Issues を有効にし、Actionsを有効化。Issues > Labels で `factory-approved` を作成（同名であれば追加不要）。Actions > App Factory offline readiness > Run workflow でテスト成功を確認。次に Actions > App Factory setup check (read-only) > Run workflow（check_creatorはOFF）で、Private・所有者・main・Issues・承認ラベルの設定を確認する。ジョブがskipなら合格ではない。
3. GitHub本人の画面で [期限付きfine-grained PAT](https://github.com/settings/personal-access-tokens) を作成。Resource ownerは自分。公式APIの `Create a repository for the authenticated user` に必要な権限を確認し、専用の `Repository creation: Read and write` を選ぶ。必要なメタデータ読取も確認。新規Repoの読戻しに必要なアクセス範囲は実地検証で確認し、不足時には勝手に権限を拡張しない。権限不足時に無条件で `Administration: write` などへ拡張しない。トークンはチャット・コード・Issueに貼らない。
4. 自分のFactoryの Settings > Secrets and variables > Actions > Secrets に `APP_FACTORY_REPO_CREATOR` として登録。所有者以外に書込権限を与えない。Settingsで既定ブランチを `main` とし、利用可能ならPR・CIで保護する。
5. Actions > App Factory setup check (read-only) を再実行し、check_creatorをONにしてPATが自分のアカウントに属することを検査する。これは読み取りのみで、作成権限の実効性は未確認のまま。成功後、本人がAIの書込み権限からFactoryを隔離できていることを確認し、Settings > Secrets and variables > Actions > Variables に `FACTORY_CONTROL_ISOLATED` = `true` と `FACTORY_ENABLED` = `true` を登録。両方が必要。前者は本人による確認の記録であって技術的な権限検査ではない。分離できない場合は設定せず、手動作成にする。Public作成は追加変数 `FACTORY_ALLOW_PUBLIC` = `true` が必要（既定無効）。設定しても個別の明示承認は省略しない。配布元にはSecretや有効化変数を設定しない。
6. [AI別導入ガイド](docs/ai/START_HERE.md)を参照し、AIへの書込み権限は開発対象のアプリRepoだけに限定する。Factoryは本人が管理。AGENTS.mdの最新版を読み込むか、本人が提供する。

公式資料: [GitHub Template](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template) / [リポジトリ作成API](https://docs.github.com/en/rest/repos/repos?apiVersion=2026-03-10#create-a-repository-for-the-authenticated-user) / [fine-grained PATの権限](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens)

## 普段の使い方

| ユーザーの指示 | 動作 |
| --- | --- |
| 新アプリ案：〇〇 | 構想のみ。GitHub書込みなし |
| 採用してApp Factoryに申請 | 重複確認、申請文を作成し本人がIssue登録 |
| Issue #番号のRepo作成を承認 | 本人が準備ラベルを付け、prepareで確認、別のcreate実行で最終承認 |
| Actions成功後 | 自分のRepo一覧から存在と可視性を確認。README等の初期化、台帳登録は別工程 |

### 本人による作成手順

1. 本人がIssueの内容を確認して `factory-approved` を付ける。ラベルは準備状態のみで、Repo生成は行わない。
2. Actions > App Factory repository creation > Run workflow、main、mode=prepare、issue_numberを入力して実行。PATを使わず、読み取り専用ジョブのSummaryに番号・repo_name・visibility・digestが表示される。
3. 本人がIssueのタイトル・本文と表示内容を確認し、新規Run workflowでmode=create、同じ番号・repo_name・visibility・digest、confirm_createをONにして実行。AIに代行させない。prepareの再実行ではない。
4. createジョブ成功、対象Repo実在・可視性・結果コメントを照合。skipは不合格。失敗時は[復旧手順](docs/RECOVERY.md)。

確認コードは対象Issueのタイトル・本文等を固定するための値であり、人間本人の認証の代替ではありません。本人と同じ権限を持つAIをFactoryに接続しないでください。
Public作成には `FACTORY_ALLOW_PUBLIC=true` の設定、明示承認と `"visibility":"public"`, `"public_repo_ack":true` を両方要求します。Public Repoの説明欄も公開されます。Factory自体は必ずPrivateにしてください。

## 初回実地検証（別工程）

[実地検証手順と合格基準](docs/ACCEPTANCE.md) を参照。試験用Repoの作成・削除はそれぞれ本人の承認が必要です。診断成功は作成権限の確認ではありません。パイロット参加者には [パイロット参加者向け案内](docs/PILOT_GUIDE_FOR_FRIEND.md) を渡してください。

- Actionsのオフラインテストが成功し、承認前にはRepoが作られないことを確認。
- ラベルのみでは作成されないこと、prepareは読み取りのみであることを確認。本人が使用していない名称で検証用Private Repoを1件だけ別承認。
- Actions結果・Repoの実在と可視性・Issueコメントを照合。検証用Repoの削除は自動実施しない。
- 失敗時は [障害時の手順](docs/RECOVERY.md) へ。再実行前に実在を確認。

## 含まれるもの / 含まれないもの

承認ゲート・所有者の自動認識・同名衝突防止・承認記録・作成結果の読戻し・オフラインテスト・AI指示・簡易台帳・静的Webスターターを同梱。初期化・台帳更新・Pages公開は自動化せず、AIや本人が別途作業します。Organization、複数アカウント、Session Deck同期、自動更新、設定移行は未対応。

本配布版の自作ソース・文書は [MIT License](LICENSE)（著作権が成立する範囲）で提供します。依存サービス・外部Action等は各自の条件に従います。既存の別Repoや利用者の新規アプリにMITを強制しません。ただし同梱コードを再配布する場合はMITの表示を保持してください。ライセンス公開と正式配布の受入判定は別です。[公開前チェックリスト](docs/RELEASE_CHECKLIST.md)を参照。

旧版v0.1.2からの移行は [MIGRATION_V02.md](docs/MIGRATION_V02.md) を参照。旧ラベル自動作成は現版で廃止しました。

## Windowsデスクトップアプリの標準配布基盤（評価）
[Windows配布の導入手順](docs/WINDOWS_DISTRIBUTION.md) と [同梱AF-Windows](kits/af-windows/README.md) を参照。新規Windowsアプリの初回Setup・更新・復旧・データ保護付き削除・配布CIを標準タスクとする。自作共有ソースは上流固定commitの限定MIT部分のみ。外部ツール・実機・署名・配布は別承認。Web/PWAは対象外。

## Webアプリの公開前確認
[プレビュー標準と簡単な開き方](docs/WEB_PREVIEW.md)。AIにはPRに加えて実物のHTMLまたは操作可能な非公開プレビューを返すよう指示します。Privateのまま、Pagesやマージなしで試せます（単一HTML）。任意のActions確認用テンプレートも同梱。

## App Factory のアイコン

[SVG原版](site/guide/icons/app-factory.svg) · [Windows用ICO](site/guide/icons/app-factory.ico) · [アイコン一式をダウンロード](https://moyashimisosoup.github.io/app-factory-template/guide/icons/AppFactory-Icons.zip)

32 × 32 の枠に一辺12、角の半径3の正方形を並べています。間隔は2で、右上の一つだけを4上げています。Windows用の16px版では輪郭を画素境界に合わせています。このマークはApp Factory自身のもので、利用者が作るアプリには付けません。
