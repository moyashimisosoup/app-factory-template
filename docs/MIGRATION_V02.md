# v0.1.2 → v0.2.0-preview 移行（本人承認後）

1. 本人が FACTORY_ENABLED を停止（false/削除）し、進行中の実行・生成先・既存の承認記録を確認。実行中の停止は別操作。必要なら旧PATを失効。
2. 既存データ/台帳/Issueを上書きせず、レビュー済みPRで新workflowとscripts・ガイドを適用。旧 issues:labeled トリガーが残っていないこと、mainとCIを確認。
3. AI接続をFactoryから除外、または読み取り専用に限定。別CLI等も確認。[共通導入](ai/START_HERE.md)。隔離できない場合は自動作成無効のまま。
4. setup check を再実行（本人）。旧ラベルは準備状態へ。既存ロック/結果コメントを保持し、再処理しない。新規の本人承認にだけprepare/createを利用。
5. 権限分離を確認してから FACTORY_CONTROL_ISOLATED=true と FACTORY_ENABLED=true を本人が設定。新規変数がない旧設定は作成不可。Publicは既定OFF。自己申告変数は権限境界の技術的証明ではない。実地検収後に配布を判断。
