# パイロット参加者向け案内（友達用・ドラフト）

App Factory Basic v0.2.0-preview の最初の実地検証（パイロット）に参加するための案内です。
これは正式配布ではありません。途中で詰まった点・分かりにくかった点の報告自体が検証結果になります。

本編に入る前の練習は `docs/PRACTICE_STAGE.md`（Phase 0）をご覧ください。まず自分が練習用リポジトリで体験し、友達にも同じ練習をしてもらいます（内容はダミーのみ）。[公開前プレビュー標準](WEB_PREVIEW.md) に従いPrivateで開始し、HTMLを試した後、公開を希望する場合だけ本人が公開範囲の変更を判断します。本編のアプリ作成もPrivateが既定です。

配布元: https://github.com/moyashimisosoup/app-factory-template

## この検証で確認すること

- 別アカウントでも Template から自分の Private Factory を作れるか
- 本人の承認なしにリポジトリが作られないか（ラベルだけ・prepare だけでは作られないこと）
- 本人の prepare → create の2段階で、Private リポジトリが1件だけ作れるか
- Muse 経由で、その新しいリポジトリの開発を始められるか
- Windows デスクトップアプリを希望する場合、同梱キット（kits/af-windows）で初期化を始められるか

## 絶対に守ること

- 自分の Factory は必ず **Private**。配布元（Public）には Secret や有効化変数を設定しない
- PAT（アクセストークン）の値をチャット・Issue・コードに貼らない。登録は GitHub の画面で自分で直接行う
- Muse など AI には **Factory を選ばせない**。AI の対象は、後から作るアプリ用リポジトリだけ
  - Muse の GitHub 接続で対象を限定できない／全リポジトリになってしまう場合は、自動作成を有効にせず、手動モードで進める
- 試験用リポジトリの削除、Public リポジトリの作成は、この検証では行わない（別途承認が必要）

## 手順（本人操作が中心です）

### Phase A: 自分の Factory を作る
1. 配布元の `Use this template` → `Create a new repository`
2. Owner は自分の個人アカウント、公開設定は **Private**、`Include all branches` は OFF
3. 作成後、Issues と Actions が使えることを確認する

### Phase B: 初期設定と診断（PATなし）
1. Issues を有効化し、ラベル `factory-approved` を作成する
2. Actions > `App Factory offline readiness` を main で手動実行し、成功を確認する
3. Actions > `App Factory setup check (read-only)` を `check_creator` OFF で実行し、成功を確認する（ジョブが skip の場合は不合格なので報告する）
4. この時点では `FACTORY_ENABLED` / `FACTORY_CONTROL_ISOLATED` / `FACTORY_ALLOW_PUBLIC` は設定しない

### Phase C: PAT の登録（任意・自動作成を試す場合のみ）
1. GitHub の画面で期限付き fine-grained PAT を作成する（Resource owner は自分、`Repository creation: Read and write` と必要なメタデータ読取のみ）
2. 自分の Factory の Settings > Secrets and variables > Actions > Secrets に `APP_FACTORY_REPO_CREATOR` として登録する
3. setup check を `check_creator` ON で再実行する（これは診断のみで、作成権限そのものの証明にはならない）

### Phase D: 試験用アプリのリポジトリを1件作る
1. Muse には下の「Muse への起動文」を渡し、申請文の下書きだけを作らせる
2. 未使用の名前で、試験用アプリの Issue を自分で Factory に登録する。作る前に、その名前のリポジトリが存在しないことを確認する
3. AI から Factory が隔離できていることを自分で確認できた場合のみ、`FACTORY_CONTROL_ISOLATED=true` と `FACTORY_ENABLED=true` を設定する。確認できない場合はここで止めて、手動で Private リポジトリを作る方法に切り替える
4. 自分で `factory-approved` ラベルを付ける（ラベルだけでは作られないことを確認）
5. Actions > `App Factory repository creation` を mode=`prepare` で実行し、Summary の番号・repo_name・visibility・digest を Issue と照合する
6. 内容が一致したら、新規 Run で mode=`create`、同じ番号・repo_name・visibility・digest、`confirm_create` ON で実行する（AI に代行させない）
7. 成功後、対象リポジトリの実在・Private であること・結果コメントを照合する。失敗したら再実行せず、まずリポジトリの有無を確認して報告する

### Phase E: Muse で開発を始める
1. GitHub の Settings > Applications > Installed GitHub Apps で Meta Muse AI を開き、Repository access を `Only select repositories` にして、Phase D で作ったアプリ用リポジトリだけを追加する（Factory は追加しない）
2. Muse に戻り、そのリポジトリの README と最新 HEAD を読めることを確認する
3. Web アプリなら templates/web-minimal を起点に、Windows デスクトップアプリなら docs/WINDOWS_DISTRIBUTION.md と kits/af-windows を起点に、最初のタスクを Muse と決める
   - Windows の実機確認・署名・正式公開はこの検証の対象外

## Muse への起動文（コピーして使う）

> App Factoryを使用します。Factoryは <自分のowner>/app-factory です。提供した最新AGENTS.mdに従い、Factoryには書き込まず、許可済みの開発対象Repoでのみ作業してください。読めたルールの版と操作能力、未確認事項を明示し、権限がなければ手動の申請文や差分を提示してください。承認・認証・公開・削除を勝手に行わないでください。

## Private と Public の選び方

アプリを共有すると、ほかの人に使ってもらえ、感想や改善案も得られます。ソースコード（設計図にあたるもの）も共有し、互いの工夫を参考にして開発を発展させるのがオープンソースの魅力です。App Factoryもこの考え方で公開しています。再利用・改変を許可する場合は権利関係を確認してMITなどの適切なライセンスを選び、他人のコードを使う場合もその利用条件を守ります。Publicにするだけではオープンソースの利用許諾にはなりません。

- Factory 自体は常時 **Private**。これは選択不可。
- 1回目のアプリ作成は **Private を既定** とする。まず安全な状態で一連の流れを通すため。
- 2回目以降は、アプリごとに自分で選んでよい。申請（Issue）では次の2点セットで指定する。
  - Private: `"visibility":"private"`（追加設定は不要）
  - Public: `"visibility":"public"` と `"public_repo_ack":true` の両方、加えて自分の Factory に変数 `FACTORY_ALLOW_PUBLIC=true` を本人が設定しておくこと。prepare で表示された visibility と digest を確認し、create 実行でも同じ visibility を入力する。
- Public を選ぶ前に必ず確認すること: コード・説明文・Issue の内容がそのまま公開される。秘密情報・個人情報・鍵を含めない。一度 Public で公開した履歴は、後から Private に戻してもコピーやフォークが残る可能性があるため、「公開してよいもの」だけを Public にする。
- 練習用リポジトリは手動でPrivateに作成。動作確認後、希望時のみ [公開前プレビュー標準](WEB_PREVIEW.md) の公開手順を使う。Factory経由の新規Public作成の承認要件とは別。

## 報告してほしいこと（配布元へ）

- 実施日、各 Phase の結果（合格 / 不合格 / 未実施。skip は不合格として扱う）
- 詰まった手順番号と、表示されたメッセージ（トークンや個人情報は含めない）
- Muse で読取りできたか、対象リポジトリを追加する手順で迷ったか
- 試験用リポジトリ名や URL は公開の場には載せない

詳しい合格基準は docs/ACCEPTANCE.md、失敗時の手順は docs/RECOVERY.md を参照。

公開の案内では共有・再利用のメリットを先に伝え、公開前の確認とライセンス設定は手元のAIに支援を頼めることを説明する。ローカルHTMLで完結する場合もWeb配置が便利・必要な場合もあり、非公開のまま開発を続ける選択と区別する。公開範囲・ライセンスの承認、実行可能な権限、未確認範囲は [公開前プレビュー標準](WEB_PREVIEW.md) に従う。
