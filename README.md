# App Factory Basic
AIとつくる、自分だけのアプリ工房。 / v0.1.2-preview

**MITライセンスの公開開発プレビュー（正式配布前）。オフラインCI検証済み。別アカウントでのTemplate複製・PAT・実Repo生成は未検証。**

GitHub Issueでアプリの採用を記録し、本人が承認ラベルを付けた場合だけ、自分のアカウントにリポジトリを作成する仕組みです。Session Deckは不要です。

## 初回の設定（個人アカウント専用）

正式配布の案内後、または本人が承認した実地検証として、次の手順を実施してください。配布元はPublicですが、自分の受付Factoryは必ずPrivateにします。

1. [配布元](https://github.com/moyashimisosoup/app-factory-template) の `Use this template` を選び、**自分の個人アカウントにPrivate** のリポジトリ（例 `app-factory`）を作る。ボタンがまだ表示されない場合は管理者のTemplate設定を待つ。ZIPをGitHubに置くだけでは動きません。
2. Settings > General > Features で Issues を有効にし、Actionsを有効化。Issues > Labels で `factory-approved` を作成（同名であれば追加不要）。Actions > App Factory offline readiness > Run workflow でテスト成功を確認。次に Actions > App Factory setup check (read-only) > Run workflow（check_creatorはOFF）で、Private・所有者・main・Issues・承認ラベルの設定を確認する。ジョブがskipなら合格ではない。
3. GitHub本人の画面で [期限付きfine-grained PAT](https://github.com/settings/personal-access-tokens) を作成。Resource ownerは自分。公式APIの `Create a repository for the authenticated user` に必要な権限を確認し、専用の `Repository creation: Read and write` を選ぶ。必要なメタデータ読取も確認。新規Repoの読戻しに必要なアクセス範囲は実地検証で確認し、不足時には勝手に権限を拡張しない。権限不足時に無条件で `Administration: write` などへ拡張しない。トークンはチャット・コード・Issueに貼らない。
4. 自分のFactoryの Settings > Secrets and variables > Actions > Secrets に `APP_FACTORY_REPO_CREATOR` として登録。所有者以外に書込権限を与えない。Settingsで既定ブランチを `main` とし、利用可能ならPR・CIで保護する。
5. Actions > App Factory setup check (read-only) を再実行し、check_creatorをONにしてPATが自分のアカウントに属することを検査する。これは読み取りのみで、作成権限の実効性は未確認のまま。成功後、自分のFactoryの Settings > Secrets and variables > Actions > Variables に `FACTORY_ENABLED` = `true` を登録。未設定なら作成は無効。Public作成は追加変数 `FACTORY_ALLOW_PUBLIC` = `true` が必要（既定無効）。設定しても個別の明示承認は省略しない。配布元にはSecretや有効化変数を設定しない。
6. ChatGPTのGitHub連携を本人のアカウントで設定し、[AI用指示文](docs/CHATGPT_PROJECT.md)をプロジェクト指示へ追加。連携で新Repoが読める範囲は利用者が確認する。Codex等は `AGENTS.md` を参照。

公式資料: [GitHub Template](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template) / [リポジトリ作成API](https://docs.github.com/en/rest/repos/repos?apiVersion=2026-03-10#create-a-repository-for-the-authenticated-user) / [fine-grained PATの権限](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens)

## 普段の使い方

| ユーザーの指示 | 動作 |
| --- | --- |
| 新アプリ案：〇〇 | 構想のみ。GitHub書込みなし |
| 採用してApp Factoryに申請 | 重複確認、Issue登録のみ |
| Issue #番号のRepo作成を承認 | AIが申請を確認。本人がGitHub画面で `factory-approved` ラベルを付ける |
| Actions成功後 | 自分のRepo一覧から存在と可視性を確認。README等の初期化、台帳登録は別工程 |

本人のGitHub画面からラベルを付ける設計です。ChatGPTの連携がGitHub App名義でIssueを作成した場合は承認対象外になるため、AIが作った申請文を本人が新規Issueとして投稿してください。ラベルも本人が付けます。Issueは承認時点の内容を固定し、変更・再実行・同名衝突を拒否します。作成APIの直前にFactory自体がPrivateのままであることと承認状態を再確認します。Actionsの再実行は作成不可です。

Public作成には `FACTORY_ALLOW_PUBLIC=true` の設定、明示承認と `"visibility":"public"`, `"public_repo_ack":true` を両方要求します。Public Repoの説明欄も公開されます。Factory自体は必ずPrivateにしてください。

## 初回実地検証（別工程）

[実地検証手順と合格基準](docs/ACCEPTANCE.md) を参照。試験用Repoの作成・削除はそれぞれ本人の承認が必要です。診断成功は作成権限の確認ではありません。

- Actionsのオフラインテストが成功し、承認前にはRepoが作られないことを確認。
- 本人が使用していない名称で検証用Private Repoを1件だけ承認。
- Actions結果・Repoの実在と可視性・Issueコメントを照合。検証用Repoの削除は自動実施しない。
- 失敗時は [障害時の手順](docs/RECOVERY.md) へ。ラベルを外して付け直す前に実在を確認。

## 含まれるもの / 含まれないもの

承認ゲート・所有者の自動認識・同名衝突防止・承認記録・作成結果の読戻し・オフラインテスト・AI指示・簡易台帳・静的Webスターターを同梱。初期化・台帳更新・Pages公開は自動化せず、AIや本人が別途作業します。Organization、複数アカウント、Session Deck同期、自動更新、設定移行は未対応。

本配布版の自作ソース・文書は [MIT License](LICENSE)（著作権が成立する範囲）で提供します。依存サービス・外部Action等は各自の条件に従います。既存の別Repoや利用者の新規アプリにMITを強制しません。ただし同梱コードを再配布する場合はMITの表示を保持してください。ライセンス公開と正式配布の受入判定は別です。[公開前チェックリスト](docs/RELEASE_CHECKLIST.md)を参照。
