# AI互換性・能力確認票

L0: 手動支援。L1: 読取り。L2: 許可された開発Repoでbranch/PR。L3: 複数アプリの開発・引継ぎ。どの段階でもFactory制御面の書込みは禁止。能力と承認は別。

| 環境 | 状態 |
| --- | --- |
| ChatGPT | 既存開発での利用実績あり。Basic v0.2別アカウント未検収 |
| Muse | 公式GitHub Appあり。2026-12-08に所有者アカウントで読取り（アカウント確認・Repo検索・ファイル読取り）を検証済み。書込み/branch/PR、別アカウント、Factory除外での運用は未検証（全Repo許可状態での検証のため隔離は未成立） |
| Muse Code | CLI候補。Basic試験未実施 |
| Claude Code | 2026-12-09に所有者アカウントのPrivate練習用Repoで、branch/PR作成、PR headの実HTML読み戻し、起動・操作、修正後の再提示、HTMLプレビューworkflowを検証済み（[記録](../AI_PREVIEW_VERIFICATION.md)）。CLIはアカウント全体の権限で動作し、Factory除外は未成立。別アカウント未検証 |
| Codex / Gemini CLI | 候補。製品別Basic試験未実施 |
| 手動モード | 手順整備。別アカウント実地検収未実施 |

## 非公開の記録用（製品・版・接続環境ごと）
- 製品/版、日付/JST、正本SHA、利用者が確認したアクセス範囲、Factory除外または読取り専用の根拠:
- read_repo / read_issue / read_actions / create_branch / write_files / create_pr: unknown / verified / unavailable / blocked、操作ごとの証拠と承認範囲:
- 秘密・個人情報を記録しない。読み取れない項目はunknown。権限を試すための無断書込みやSecretへのアクセスは禁止。
- 接続変更時に再確認。Factoryの権限境界を確認できない場合は自動作成無効、手動運用。
