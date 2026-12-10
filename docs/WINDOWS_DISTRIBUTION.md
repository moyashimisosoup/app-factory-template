# Windowsアプリの配布基盤（評価オプション）

新規Windowsデスクトップアプリでは、日本語per-user Setup、アプリ内更新、旧版保全、データ保護付き削除、配布CIを標準タスクとする。Web/PWAだけの場合は対象外。既存アプリの固定GUID、データ、更新形式を維持する。

[同梱AF-Windows共有評価キット](../kits/af-windows/README.md)は設定生成・検収・共通package・launcher・installer生成・update worker・復旧・署名検証を含む。上流限定MITの対象31ファイルと許諾文を固定。Basicのライセンス、承認フロー、PAT、既存アプリは変更しない。実行バイナリや外部ツールは同梱しない。通常CIではオフライン合成試験、外部ツール利用を伴うインストーラー評価は明示手動実行。正式配布・実機・署名・契約は別工程。

v0.2候補のAI運用規則は別の作業。統合時は入口の参照と既存承認ゲートを維持する。

## Basicと本家の役割分担（2026-12-09 照合）

Windows配布の仕組みは本家 [App Factory](https://github.com/moyashimisosoup/app-factory) で開発する。Basicは初心者向けの入口と、評価済みの固定版キットの参照だけを持ち、同じ機能を別に作らない。初心者向け案内では、Windows版は任意の追加工程として扱い、ここに書く仕組みの理解を求めない。

| 機能 | 状況 | 正本 |
| --- | --- | --- |
| EXE化・共通package | 評価実装あり（同梱キット） | 本家 WINDOWS_KIT_START_HERE |
| 日本語per-user Setup（本体同梱型） | 評価実装あり（Inno Setupテンプレート、手動評価workflow） | 本家 WINDOWS_DISTRIBUTION_STANDARD |
| ダウンローダ型（小さなSetupが本体を取得） | 本家で小型Setup評価CI成功。現同梱キットには未取込 | — |
| 自動更新・staging・health check | 評価実装あり（update worker、既定OFF、適用は明示承認） | 本家 標準文書 |
| 更新失敗時の復旧・旧版への復帰 | 評価実装あり（確認済み旧版を保持し失敗時に戻す） | 本家 標準文書 |
| 更新ファイルの整合性・真正性 | 長さとSHA-256を検証。HTTPSや同じ配布元のハッシュだけでは真正性の根拠にしない。署名付きチャネルは未署名への切替を拒否 | 本家 標準文書 |
| コード署名 | 本家で自己署名一括ビルド評価CI成功。現同梱版未取込、正式署名は未契約 | 本家 WINDOWS_LOCAL_SIGNING、WINDOWS_RIGHTS_AND_SIGNING_DECISION |
| 「不明な発行元」・SmartScreen | 警告を無効化しない。正式署名でも警告消失は保証されない | 本家 標準文書 |

自己署名証明書や本人端末での信頼登録は、その端末だけの評価用であり、Windowsが信頼する正式な発行元署名ではない。更新ファイルに付ける独自署名やmanifest署名も、Authenticodeの発行元署名とは役割が別である。

本キットは本家の固定commit a29c0b96 を参照したままとする。本家の新しいcommit（2026-12-09 時点の main は eadbea5f）を取り込むときは、専用PRで差分・許諾範囲・依存物をレビューし、UPSTREAM.json を更新して両OSの試験を通す。本家は新規の自作スクリプトを既存のMIT許諾範囲へ自動追加しないと明記しているため、許諾が確定するまで同梱しない。実機（非管理者のWindows端末）での導入・更新・復旧・削除の検収は未実施。

## 本家の新しい標準入口（2026-12-11）
本家固定commit [`2e2b563`](https://github.com/moyashimisosoup/app-factory/commit/2e2b5631c367dabf07cc6eb50e43ade84f3a62d6) で [新規アプリの一括ビルド](https://github.com/moyashimisosoup/app-factory/blob/2e2b5631c367dabf07cc6eb50e43ade84f3a62d6/docs/WINDOWS_NEW_APP_BUILD.md) と [正式移行条件](https://github.com/moyashimisosoup/app-factory/blob/2e2b5631c367dabf07cc6eb50e43ade84f3a62d6/docs/WINDOWS_RELEASE_TRANSITION.md) を参照できる。初回のWindows設計からアイコン・自己署名または正式provider・Setup・更新を計画し、利用者自身の環境で承認された手段を使う。現同梱31ファイル/UPSTREAM.jsonは変更しない。追加51候補の限定MIT確認、依存物の権利・検収・専用同期PRが完了するまで、新コードの複製や再配布、最新版の一括自動署名がBasicに搭載済みという案内はしない。既存の練習用評価キットは利用できる。正式オンライン導入・実機は未検収。
