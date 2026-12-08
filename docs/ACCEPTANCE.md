# 実地検証の合格基準

事前に配布元のライセンス・Template設定・CIを確認。試験用の個人アカウント・Private Factoryを用意する。認証情報、実利用者データは記録しない。Repo生成は試験担当本人の明示承認後だけ実施する。

| 手順 | 合格条件 |
| --- | --- |
| テンプレート複製 | 新しい個人アカウントのPrivate Repo。配布元の履歴・Issue・Secretが引き継がれていないことを確認 |
| オフラインCI | mainでverify成功 |
| setup check（PATなし） | Private・本人・main・Issues・ラベルを読取り確認。skipは不合格 |
| setup check（PATあり） | 本人のidentity成功。作成権限はまだ未確認 |
| 有効化前 | FACTORY_ENABLED または FACTORY_CONTROL_ISOLATED 未設定ではcreateジョブskip |
| 未承認 | 新規Issue、準備ラベル、prepareのみでは対象Repoが存在しない |
| Private生成 | 本人がprepareで確認し、別create実行後、CI成功・Repo実在・Private・結果コメントを照合 |
| 再実行・二重作成 | 再実行では新規Repoを作らない。ログまたはオフライン模擬検証で確認 |
| Public禁止 | FACTORY_ALLOW_PUBLIC未設定時、模擬テストで拒否確認。実Public作成は別承認・別工程 |
| AI利用 | AI用指示文を適用し、採用→申請→本人承認→初期化→台帳登録を混同しない |
| 復旧 | 失敗時に既存Repo確認・ログ確認・無断再試行をしない |

実地検証記録：実施日、使用したコードのcommit SHA、匿名化した試験ケース、Actions結果、確認した可視性、残課題。試験Repo名やURLは公開文書に載せない。実地検証用Repoの削除は本人の別承認に従う。

## ライセンス
MIT採用は所有者承認済み。[権利確認記録](LICENSE_REVIEW.md) と [LICENSE](../LICENSE) を参照。別アカウント検収と正式配布判定は独立。


## 具体的な検証手順（本人操作・段階承認）

Phase A: 試験用Factoryの作成承認を得る（別の個人アカウント、未使用の名称、Private、削除なし）。配布元mainのVERSION・LICENSE・HEAD・CIを確認する。Use this template → Create a new repository、Ownerは試験担当本人、Private、Include all branchesはOFF。作成後にFiles/Issues/Actionsを確認する。現段階では試験Repoをまだ作成しない。

Phase B: 自分のFactoryでIssuesを有効化、factory-approvedラベルを作成。mainを選び offline readiness を手動起動。setup check (read-only) をcheck_creator OFFで実行し、diagnose成功を確認。skipは不合格。FACTORY_ENABLED、FACTORY_CONTROL_ISOLATED、FACTORY_ALLOW_PUBLICは未設定のまま。配布元へは設定しない。

Phase C: 本人が期限付きfine-grained PATをGitHubで作成、Repository creation: write と必要なMetadata readを確認する。アクセス範囲は新規Repo読戻しとの両立を確認し、必要最小限とする。APP_FACTORY_REPO_CREATORを本人のPrivate Factoryに登録。setup checkをcheck_creator ONで実施。認証情報・値はAIへ送らない。認証診断成功だけではRepo作成権限は証明されない。権限不足時は原因を確認し無断拡張しない。

Phase D: 本人が有効化と、別の試験対象PrivateアプリRepo生成を承認。未使用slugのIssueを本人が作り、未承認時に存在しないことを確認。本人がAIからFactoryを隔離できていることを確認してFACTORY_CONTROL_ISOLATED=trueとFACTORY_ENABLED=trueを設定。本人がfactory-approvedラベルを付け、ラベルだけでは作成されないことを確認。prepareのSummaryを読み、Issueを確認して新しいcreate実行に番号・slug・可視性・digestとconfirm_createを入力。Workflow成功、対象Repoの所有者・Private・作成結果コメント・READMEを照合。失敗時は再実行/再ラベルを避け、実Repoの有無を先に確認。

Phase E: AI共通指示を適用した申請・初期化・台帳登録の流れを確認。[AI能力確認票](ai/COMPATIBILITY.md)に記録。Muse等のFactory除外/読取り専用権限を確認。試験用Repoの削除やPublic生成は別承認。検収後はFACTORY_ENABLEDをfalseにするか変数を削除し、試験専用PATは本人が失効させる。正式配布判断まで実利用データを投入しない。

## 記録用シート（試験者の非公開保管）
- テスト日/JST、配布元のcommit、バージョン:
- Phase A/B/C/D/E: 未実施 / 合格 / 不合格（skipは不合格）
- GitHub Actions結果（試験者の非公開記録）:
- 生成前の不存在、生成後の所有者/Private確認:
- 残課題と次の1操作:
- 正式配布承認: 未実施


追加負試験: 旧ラベルイベント、非main、未確認チェック、隔離変数なし、digest・slug・可視性・本文/タイトル不一致、準備ラベル取消。実地では合成データのみ、Secret漏洩や無断Repo生成を試みない。
