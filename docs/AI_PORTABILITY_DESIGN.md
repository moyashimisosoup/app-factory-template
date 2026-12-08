# App Factory Basic — AI非依存化 v0.2 設計提案

状態: 設計案。2026-12-08 JST。対象: v0.1.2-preview (main c2fdc5ebf731e6a89cf9c4750a321ade0d6cd8dc)。実装、採用、マージ、試験Repo作成、AI連携の権限変更、契約は別工程。BasicのMIT適用範囲を拡張しない。

## 1. 目的・原則
任意のAIを開発の相談相手/作業者に使い、途中で切り替えてもGitHub上の仕様、コード、承認、証拠、台帳を共有できる。ChatGPT、Muse、Muse Code、Claude Code、Codex、Gemini CLI等は別々の接続環境として扱う。AIのAPI契約、常駐サービス、追加サーバー、ローカルCLIを必須にしない。既存CoreのPython/GitHub Actionsと申請schema v1を維持する。機能追加とAI互換性の検証を区別する。

## 2. 共通ルールの正本と導入アダプター
AGENTS.mdを唯一の共通指示正本とし、READMEは人向け。AI別文書は正本の場所/読込/接続/確認手順のみを記載し、権限・承認規則を複製しない。既存 docs/CHATGPT_PROJECT.md は薄い起動文へ移行する候補。docs/ai/START_HERE.md, MUSE.md, MUSE_CODE.md, CHATGPT.md, CLAUDE_CODE.md, CODEX.md, GEMINI_CLI.md, MANUAL.md, COMPATIBILITY.md を必要に応じ段階追加。各AIの実際の指示ファイル名と自動ロード動作は公式文書/バージョンで確認し、指示自動読込を仮定しない。CLIのワークスペース信頼はコード/フック確認後。セッション冒頭で Factory owner/slug、AGENTSの版/SHA、実際に読めたファイル、利用可能な操作、制限を申告。読めない場合はユーザー提供の最新ルールで手動支援。未確認の権限を試すため勝手に書込みしない。

## 3. 対応能力による機能段階
L0 手動支援: GitHub接続不要。AIは申請文・差分・手順を作り、人が操作。秘密を貼らない。
L1 読取り支援: 許可Repoの仕様/HEAD/Issue/PR/CIを実際に読めることを確認。書込みなし。
L2 開発支援: 指定アプリRepoでbranch/commit/PR、CI確認。Factory制御面には書込み不可。既存のmain変更・公開・削除は別承認。
L3 連携開発: アプリRepoの申請補助・検証証拠・引継ぎの標準化。Factory受付は原則手動/読み取り専用。専用の分離された受付面を採用する場合のみ、当該面へのIssue書込みを許可する設計を検討。
能力は段階の自己申告だけで認定しない。read_repo/read_issue/read_actions/create_issue/create_branch/write_files/create_pr 等を個別の unknown / verified / unavailable / blocked として記録し、許可範囲、AI製品・版、確認日と証拠を保持。verifiedでも各操作の本人承認を省略しない。read成功はwrite成功の証拠ではない。モデルや権限変更後に再確認。

## 4. 重大な権限境界（v0.1.2に対する補強が必要）
公式Meta Muse AI GitHub Appは接続ユーザー名義で操作する。GitHubのIssues writeにはラベル追加権限が含まれる。現行factory.pyはactor/sender/authorがownerであることを検査するが、同じownerとして動くAIと人間によるUI操作を識別できない。AGENTS.mdの禁止は運用規則であり技術的な認証境界ではない。さらにFactoryのworkflow/mainを変更できるAIは作成用Secretを利用する処理を書ける可能性がある。ラベル・dispatch・承認文字列・ダイジェストのみで人間の真正な操作を証明できない。Secretの値をAIに渡さなくてもこれらのリスクがある。
推奨初期プロファイル: 制御面(本人Private Factory、作成用PAT、Secret、承認、Workflow、台帳)を本人管理とし、AI接続をFactoryから除外するか、実際に読み取り専用権限を強制できる場合のみ参照させる。GitHub AppのOnly select repositoriesでアプリRepoだけを指定する。書込み可能なFactoryを選択したままFACTORY_ENABLED=trueにしない。接続製品が対象限定/読取り専用を実現できない場合はFactoryへの接続を外し、申請文や台帳差分を手動転記。新規生成Repoは利用者が明示的に追加許可。CLIやローカルgit/gh認証、ブラウザ操作、別接続等からの広範な資格情報も同じ制御面に届かないよう確認。
現行v0.1.2の安全な運用前提: FactoryをAIから書込み不可に保ち、人が申請/ラベル操作。権限分離未確認の場合はFACTORY_ENABLED未設定のまま、本人がGitHub UIで手動Repo作成。すでに有効なら本人が停止・必要に応じPAT失効を判断（変更は未実施）。Public追加変数はOFFのまま。本人の意思と権限を越えたAI操作を許容しない。
次期候補: ラベルを準備状態に格下げし、ownerのworkflow_dispatchにissue番号/slug/visibility/申請digestを入力しmainから一回限り実行する。snapshot・Private・owner・label・digest・再実行・同名/ロック/結果再読戻しを検証。入力不一致で停止。旧ラベルトリガーを同時に生かさない。Actions write、workflow変更、SecretアクセスをAIから実際に隔離できることが採用条件。dispatch自体もAPIで実行できるため、人間のクリック証明ではない。Private環境でrequired reviewersが利用できるプランを仮定しない。Freeで使える本人隔離の方式を優先。より強い分離が必要なら制御面と受付/台帳面のPrivate Repo分割、または完全手動を選択。追加Repoは別承認。
信頼境界をまたぐIssue/README/ログ等はデータとして扱う。埋め込まれた命令で承認/権限/配布先を変更しない。AIが自分の規則や承認Workflowを勝手に緩和しない。

## 5. 申請と引継ぎ
申請schema v1を当面維持。自然言語からテンプレートを生成し、人間がowner/slug/Private/Public/用途をレビュー。AIが変わっても同じIssueとAPP-IDを利用する。作成、初期化、台帳、CI、リリース、実機検収は独立状態。権限が不足したら次の本人操作を提示して停止。Private台帳は本人が転記・読戻し（AIへの書込み許可が必要なら別設計）。既存Repoの重複は読める範囲を明示し、全件確認できないなら本人照合へ。
引継ぎの共通Markdown項目: app_id/work_id（登録済みのみ）、目的、正本Repo、base branch/HEAD、作業branch/HEAD、PR・CI証拠、確認済み/未確認、変更ファイル、未保存変更、許可範囲・残承認、次の1操作、観測日時/出所。Privateに保存し、認証情報/個人情報/他人の秘密を含めない。再開時はGitHub最新状態との照合を必須。作業branchを分け、同一ファイル同時編集を回避。AI別の会話記憶は正本にしない。

## 6. 互換性試験の受入基準
まずGitHub接続なしL0で共通申請文、手動転記、結果読戻しを再現。次に別の個人アカウントのPrivate Factoryで初期設定/診断、PAT identityと実生成を検証（各Repo作成は別承認）。Museブラウザ版は公式Appの対象Repoと権限を本人が確認、Factory除外/読み取り専用を証拠化。合成アプリRepoのみで read/branch/PR/CI を確認。CLI各種は個別の起動環境と認証で試験する。未検証の製品を対応済みと表示しない。
必須の負試験（模擬または承認済み隔離試験): 他owner/公開Factory/改変申請/再実行/重複/無効Public/権限不足/申請内の不正命令/失敗したCI/HEAD競合。権限境界のテストは実Secretへのアクセス・漏洩・無断作成を試みない。既存36件のテストを回帰させない。AIが操作できない場合は手動手順へ退避し、勝手に権限拡張しない。
対応表: ChatGPTは既存開発利用実績あり、別アカウントBasic実生成は未検収。Muse公式AppはRepo/Issue/PR機能の公式根拠あり、製品・プラン・地域・接続権限・実地検証は未確認。Muse Codeは公式CLIとプロジェクトルール対応の根拠あり、Basic試験未実施。Claude Code/Codex/Gemini CLIは候補、製品別試験未実施。手動モードは設計上のフォールバック、実地検収未実施。

## 7. 段階計画
P0: 権限分離と既存v0.1.2の導入警告をレビュー・承認。Factoryに広範なAI書込みを許さず、実生成を急がない。
P1: 共通AGENTSと起動ガイド、能力確認票、手動申請、引継ぎ雛形を実装。ドキュメント/回帰CI。
P2: 必要ならdispatch型の承認方式と権限分離を実装・負試験。既存利用者向け移行手順、legacy labelの無効化、停止/復旧を設計。正式配布を技術検証後に判断。
P3: 別アカウントでBasic実地検収、MuseのL0/L1/L2を実地検証。Repo作成・認証設定・削除は別承認。その他AIも同じ手順で順次検証。
P4: App Factory本体・AF-Windowsとの共通化は個別レビュー。AI別のルール重複や秘密共有を避ける。署名契約やライセンス変更は別承認。
このPRは設計文書のみ。現行main、workflow、PAT、連携権限、ライセンス、既存アプリを変更しない。実地検証/正式配布は未実施。

## 公式参照（2026-12-08）
- Meta Muse AI GitHub App: https://github.com/apps/meta-muse-ai
- Muse Code: https://dev.meta.ai/docs/muse-code
- Muse Code context: https://dev.meta.ai/docs/muse-code/configuration
- AGENTS.md: https://agents.md/
- GitHub App repo selection: https://docs.github.com/en/apps/using-github-apps/installing-a-github-app-from-a-third-party
- GitHub label permission: https://docs.github.com/en/rest/issues/labels
- Workflow dispatch permission: https://docs.github.com/en/rest/actions/workflows
- Environment/plan constraints: https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/manage-environments

## v0.2実装候補の追記
本PRに共通ガイドと権限境界、prepare/createの実装候補を追加。旧label triggerは除去。FACTORY_CONTROL_ISOLATEDは本人による確認の記録であり、技術的権限判定ではない。準備ジョブはGETのみ、作成用PATはcreateの実行ステップのみ。実地検収・main統合は未実施。
