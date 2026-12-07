# 配布版の公開前チェック（v0.1.2-preview）

## 配布管理者
- [x] 配布専用Repoの作成承認、実在・Public確認（[Issue #25](https://github.com/moyashimisosoup/app-factory/issues/25)、[作成CI](https://github.com/moyashimisosoup/app-factory/actions/runs/47742796580)）。
- [x] 所有者承認・確認範囲の権利レビューに基づきMIT採用（[記録](LICENSE_REVIEW.md)、[LICENSE](../LICENSE)）。
- [ ] 全ファイルを配置し、コミットSHA・CI成功・読戻しを確認する。個人設定や認証情報を含めない。
- [x] Settings > General > Template repository を有効にする（API is_template=true を読戻し）。配布元では作成用Secret・FACTORY_ENABLEDを登録しない。
- [ ] 別の個人アカウントにPrivateとして複製。Issue有効化、offline readiness、本人専用PAT、承認ラベル、読み取り専用setup check、変数設定をREADMEに沿って確認する。
- [ ] 未承認時には作成されないこと、本人の承認でPrivate Repoが1件生成されることを実地検証する。Publicは必要なら別の明示承認で検証する。
- [ ] 認証情報、実利用者データ、Private RepoのURLは公開記録に残さない。
- [ ] 正式配布の可否を判断し、利用者にURLと導入手順を案内する。

## 現段階
v0.1.1-previewではオフライン23件とCI成功。v0.1.2-preview候補では初期診断・Public追加設定・再実行拒否のテストを追加。PR候補6303939は36/36成功（[CI](https://github.com/moyashimisosoup/app-factory-template/actions/runs/47915469179)）。統合後のmain CIと実地検証は別途確認する。配布元の作成成功と配布版の動作確認は別工程。別アカウントでの実際の作成Workflow、PAT権限、テンプレート複製、実利用者による検証は未確認。自動更新・Session Deck同期は対象外。
