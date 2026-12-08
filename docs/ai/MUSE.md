# Muse（ブラウザー版）での導入

Meta Muse AIの公式GitHub App: https://github.com/apps/meta-muse-ai 。提供機能・地域・プラン・画面は変わる場合がある。実地接続は未検証。

- 本人が公式Appか確認し、GitHubのインストール/接続画面で許可対象Repoと権限を確認する。対象アプリRepoのみを選ぶ。Factoryを選ばない。制御面への広範な本人名義のアクセスを許す場合は自動作成を無効にする。AIのセッション上の指示はアクセス制御の代替にならない。
- [START_HERE.md](START_HERE.md)の起動文とAGENTS.mdをMuseの利用環境に提供する。恒久設定が使えない場合は各セッション冒頭で提供。自動読込は仮定しない。
- 許可対象RepoのREADME/HEADを確認し、[能力確認票](COMPATIBILITY.md)へ記録。未承認で書込み試験しない。開発Repoのbranch/PR/CI操作は個別承認・検証後。
- Museは申請文を作成できるが、FactoryへのIssue投稿、準備ラベル、prepare/createの実行、PAT設定、台帳転記は本人操作。利用可能な接続がなければ [手動モード](MANUAL.md)。
