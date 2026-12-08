# Muse（ブラウザー版）での導入

Meta Muse AIの公式GitHub App: https://github.com/apps/meta-muse-ai 。提供機能・地域・プラン・画面は変わる場合がある。

## 実地検証の状態（2026-12-08）

- 配布元所有者のアカウントで接続し、読取り操作を検証済み: アカウント確認（get_me）、リポジトリ検索（search_repositories）、ファイル読取り（get_file_contents、対象 app-factory-template、正本SHA 9d4f33f12adef01fb48493e79e1c08b9641a3346）。
- 未検証: 別アカウントでの接続、開発Repoへの書込み・branch作成・PR作成、Factoryを除外した状態での運用。
- 所有者アカウントでは全リポジトリへのアクセス許可状態で検証したため、権限分離（Factory隔離）はこの検証では成立していない。隔離が成立しない環境では自動作成を有効にせず、手動モードを使う。

## 導入手順

- 本人が公式Appか確認し、GitHubのインストール/接続画面で許可対象Repoと権限を確認する。対象アプリRepoのみを選ぶ。Factoryを選ばない。制御面への広範な本人名義のアクセスを許す場合は自動作成を無効にする。AIのセッション上の指示はアクセス制御の代替にならない。
- [START_HERE.md](START_HERE.md)の起動文とAGENTS.mdをMuseの利用環境に提供する。恒久設定が使えない場合は各セッション冒頭で提供。自動読込は仮定しない。
- 許可対象RepoのREADME/HEADを確認し、[能力確認票](COMPATIBILITY.md)へ記録。未承認で書込み試験しない。開発Repoのbranch/PR/CI操作は個別承認・検証後。
- Museは申請文を作成できるが、FactoryへのIssue投稿、準備ラベル、prepare/createの実行、PAT設定、台帳転記は本人操作。利用可能な接続がなければ [手動モード](MANUAL.md)。

## 新しいアプリRepoをMuseの対象に追加する手順

Repo作成はFactory側の本人操作（prepare/create）で完了させる。作成後に次の手順で対象へ追加する。

1. GitHubの Settings > Applications > Installed GitHub Apps で Meta Muse AI を開く。
2. Repository access を `Only select repositories` とし、作成したアプリRepoだけを追加する。Factoryは追加しない。全リポジトリ許可しか選べない場合は隔離不成立として自動作成を無効化し、手動モードに切り替える。
3. Museのチャットに戻り、対象RepoのREADMEと最新HEADを読めることを確認する。読めない場合はインストール側の選択漏れを先に確認し、OAuthの再接続で済ませない。
4. 読取り確認後にのみ、個別承認のうえでbranch/PR等の書込み操作を検証する。
