# Windowsアプリの配布基盤（評価オプション）

新規Windowsデスクトップアプリでは、日本語per-user Setup、アプリ内更新、旧版保全、データ保護付き削除、配布CIを標準タスクとする。Web/PWAだけの場合は対象外。既存アプリの固定GUID、データ、更新形式を維持する。

[同梱AF-Windows共有評価キット](../kits/af-windows/README.md)は設定生成・検収・共通package・launcher・installer生成・update worker・復旧・署名検証を含む。上流限定MITの対象75ソース・テスト・テンプレートと許諾文を固定。Basicのライセンス、承認フロー、PAT、既存アプリは変更しない。実行バイナリや外部ツールは同梱しない。通常CIではオフライン合成試験、外部ツール利用を伴うインストーラー評価は明示手動実行。正式配布・実機・署名・契約は別工程。

v0.2候補のAI運用規則は別の作業。統合時は入口の参照と既存承認ゲートを維持する。

## Basicと本家の役割分担（2026-12-09 照合）

Windows配布の仕組みは本家 [App Factory](https://github.com/moyashimisosoup/app-factory) で開発する。Basicは初心者向けの入口と、評価済みの固定版キットの参照だけを持ち、同じ機能を別に作らない。初心者向け案内では、Windows版は任意の追加工程として扱い、ここに書く仕組みの理解を求めない。

| 機能 | 状況 | 正本 |
| --- | --- | --- |
| EXE化・共通package | 評価実装あり（同梱キット） | 本家 WINDOWS_KIT_START_HERE |
| 日本語per-user Setup（本体同梱型） | 評価実装あり（Inno Setupテンプレート、手動評価workflow） | 本家 WINDOWS_DISTRIBUTION_STANDARD |
| ダウンローダ型（小さなSetupが本体を取得） | 同梱済み・本家評価CI成功（正式オンライン導入未検収） | — |
| 自動更新・staging・health check | 評価実装あり（update worker、既定OFF、適用は明示承認） | 本家 標準文書 |
| 更新失敗時の復旧・旧版への復帰 | 評価実装あり（確認済み旧版を保持し失敗時に戻す） | 本家 標準文書 |
| 更新ファイルの整合性・真正性 | 長さとSHA-256を検証。HTTPSや同じ配布元のハッシュだけでは真正性の根拠にしない。署名付きチャネルは未署名への切替を拒否 | 本家 標準文書 |
| コード署名 | 自己署名一括ビルドを同梱済み。正式署名は未契約 | 本家 WINDOWS_LOCAL_SIGNING、WINDOWS_RIGHTS_AND_SIGNING_DECISION |
| 「不明な発行元」・SmartScreen | 警告を無効化しない。正式署名でも警告消失は保証されない | 本家 標準文書 |

自己署名証明書や本人端末での信頼登録は、その端末だけの評価用であり、Windowsが信頼する正式な発行元署名ではない。更新ファイルに付ける独自署名やmanifest署名も、Authenticodeの発行元署名とは役割が別である。

本キットは上流固定commit `9c4ab8379740d6c6b461ad9acd0d28a5fc3aa973` の限定MIT対象を同期したもの。承認済み51候補のうち本家専用workflow2件を除く49件（44新規、5更新）を旧31件に反映。75ソースとMIT通知の全76 blobをUPSTREAM.jsonに固定した。既存の利用者Factory権限・アプリ、legacy監査、本家専用workflow、第三者バイナリは対象外。次回も専用PRで範囲とblobを照合する。

## 初回の標準入口（2026-12-11）
[新規アプリの一括ビルド](https://github.com/moyashimisosoup/app-factory/blob/9c4ab8379740d6c6b461ad9acd0d28a5fc3aa973/docs/WINDOWS_NEW_APP_BUILD.md) と [正式移行条件](https://github.com/moyashimisosoup/app-factory/blob/9c4ab8379740d6c6b461ad9acd0d28a5fc3aa973/docs/WINDOWS_RELEASE_TRANSITION.md) を参照。初回からアイコン、自己署名、Setup、更新を計画する。無料のローカル評価署名を標準候補とし、有料サービスを契約しない。初回一括生成 `Build-AFWindowsLocalDistribution.ps1`、通常更新 `Build-AFWindowsLocalPayload.ps1`。自己署名の評価成果物は正式オンライン信頼検査に拒否される。実際の正のオンライン検収、実機、第三者依存物のNOTICE/SBOMとツール利用条件は別。適格OSSの無償正式署名は本人確認・サービス承認が必要。自作でも未署名fallbackや信頼設定の回避をしない。

## 無料・自分用の採用検収
同梱版の自己署名payload生成と既存のオフラインworkerを連結する評価を通常CIに追加。架空の実コンパイルA/B/C、同じローカル証明書、ビルド時に独立確認したmanifest hash、署名済み実バイト、明示導入承認で初回導入・更新・再導入・改変拒否・失敗復旧・rollback・データ維持を検査する。上流の固定76項目は一切変更しない。正式オンライン署名検査は別で、自己署名を許容する変更は行わない。

実際の自分用アプリでは、管理Windowsで自作EXEと固定profileをレビューし、Build-AFWindowsLocalPayload.ps1で署名コピーと更新ZIPを生成する。オフラインで独立確認したmanifest SHA-256を保管し、既存workerの明示bootstrap/applyで評価。利用者用の本体同梱Setupは既存のinstaller/launcher/worker評価経路で別途構築・検収する。自己署名の小型オンラインSetupは正式trust gateに拒否されるため、無料の自己署名のみで一般公開用オンラインSetupが動くとは案内しない。手動installer評価のtool rights承認、端末ポリシー、非管理者実機、アプリ固有の保存終了、依存物NOTICE/SBOMは別途必要。正式署名契約・信頼ストア登録・公開は行わない。
