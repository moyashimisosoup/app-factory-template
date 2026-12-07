# App Factory Basic: AIの運用規則

- 本Repoは利用者本人の個人アカウントに作ったPrivate Factoryであることを確認。配布元では申請しない。所有者名・Repo名は利用者から確認し、固定値や他人のアカウントを使わない。
- 新アプリ案は構想のみ。採用の明示後に既存Repoと docs/APP_PORTFOLIO.md を照合し、Issue申請を作る。既存アプリの重複登録は避ける。
- 申請内容は .github/ISSUE_TEMPLATE/new-app.md に準拠。既定Private。Publicは対象と可視性の明示承認に加え public_repo_ack:true 必須。
- Repo作成の承認は申請と別工程。本人がGitHub画面で factory-approved を付ける。Issueも本人名義が必要。AIが代わりに付けたり、権限チェックを迂回したりしない。
- PATは利用者がGitHub Actions Secretに直接登録する。値を聞かない、保存しない、表示しない。Issue・ログ・公開コードに秘密情報を置かない。
- Actions成功と作成先の存在・可視性確認、初期ファイルのコミット、APP-ID登録、Pages公開、実機検収を区別する。証拠がない工程は未確認と記録する。
- 承認処理が失敗したら docs/RECOVERY.md を参照。既存Repoを消したり、承認記録を消して再試行したりしない。
- 初期化では必要なら templates/web-minimal を使う。既存ファイルを上書きしない。台帳は非公開のまま維持。
- 本番コードはPR・CIを経て更新する。更新機構は未実装。

- Public作成には `FACTORY_ALLOW_PUBLIC=true` が必要（既定無効）。勝手に有効化しない。Actionsの再実行からRepo作成しない。初回診断が成功しても実生成済みとしない。
