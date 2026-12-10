# AF-Windows shared evaluation kit

App Factory Basic's optional Windows development kit. Upstream [App Factory fixed commit](https://github.com/moyashimisosoup/app-factory/tree/9c4ab8379740d6c6b461ad9acd0d28a5fc3aa973); 75 original source/test/template files and the exact [MIT notice](LICENSES/AF-WINDOWS-MIT.txt) are recorded in UPSTREAM.json. The [scoped MIT grant](https://github.com/moyashimisosoup/app-factory/blob/9c4ab8379740d6c6b461ad9acd0d28a5fc3aa973/docs/WINDOWS_LICENSE_SCOPE.md) does not change Basic's own license or any app's license. No account-specific configuration, legacy named-app contracts, credentials, production data or third-party binary is copied.

## Windowsアプリの標準導入手順

1. Python 3.12+ のあるクラウドCI/AI開発環境で `python verify_upstream.py` を実行（作業ディレクトリは本キット）。利用者PCへのPython導入は必須でない。固定commit・ライセンス・依存物をレビューする。
2. templates/windows-distribution/app-dist.example.json を別の場所に複製し、固有app_id、GUID、表示名、版、EXEを設定。既存アプリの識別子とデータパスは維持する。
3. `python scripts/render_windows_profile.py PROFILE_JSON NEW_DIR` で設定・計画を生成。確定候補の `--kit-commit` と `--app-commit` を両方指定すれば acceptance.json も生成。既存ファイルを上書きしない。
4. 個別アプリのbuild/smoke/正常保存終了/データ互換性adapterを実装し、`scripts/build_windows_package.py` と .github/actions/windows-package を利用。明示allowlist・別出力先・架空データのみ。legacy形式は無断変更しない。
5. render_windows_installer.py / render_windows_launcher.py / windows_update_worker.py は評価用。実アプリへの採用前にInno Setup/PyInstaller等の利用条件と依存物通知を確認。Windows用Setup、frozen worker、署名済みバイナリは同梱しない。
6. 更新は独立に信頼したmanifest digest、staging、health、版保全、復旧を確認。public preview feedは別途許可された通信のみ。PrivateにはPATを埋め込まず、承認されたPrivate/offline経路を選ぶ。署名済みチャネルは未署名fallback不可。
7. `python scripts/windows_adoption_evidence.py check NEW_DIR/acceptance.json` で検収を記録。通常ユーザー実機、A→B、rollback、削除とデータ保護を個別確認。record_complete単独では独立証明・公開許可でない。

## CI・利用条件
- Automatic CI: pinned hashes + unit tests on Ubuntu/Windows, compiled fictional A/B and two-app worker tests, ephemeral CMS negative verification on Windows. Local signing and detached CMS negative trust fixtures also run on disposable hosted Windows. No external installer tool installation, production signing, release or private data.
- Manual evaluation workflow: hosted Windows only, explicit acknowledgment of tool rights and synthetic-only evaluation. Inno Setup 6 must already exist; PyInstaller pinned 6.22.3 is installed from its normal package source only within this explicitly opted-in ephemeral CI job. No contract/purchase, artifacts upload, signing provider or real app install. Skipping this workflow does not prove installed lifecycle acceptance.
- See [upstream START HERE](https://github.com/moyashimisosoup/app-factory/blob/9c4ab8379740d6c6b461ad9acd0d28a5fc3aa973/docs/WINDOWS_KIT_START_HERE.md) and [rights decision](https://github.com/moyashimisosoup/app-factory/blob/9c4ab8379740d6c6b461ad9acd0d28a5fc3aa973/docs/WINDOWS_RIGHTS_AND_SIGNING_DECISION.md). The current runtime supports the x64 preview evaluation contract; locally signed artifacts intentionally fail the formal online trust gate. Official signed runtime, real app migration and physical acceptance are separate.

## 更新
No automatic download or moving branch. Review a new upstream commit, scope, dependencies and exact changes in a dedicated PR; update UPSTREAM.json and preserve the MIT notice. `verify_upstream.py` verifies Git blobs against the committed lock (not independent authentication). Run the two OS tests and applicable evaluation before adopting. No forced update of individual apps.

## 自分用の無料署名と新規アプリ一括ビルド
本家の[新規アプリ標準ビルド](https://github.com/moyashimisosoup/app-factory/blob/9c4ab8379740d6c6b461ad9acd0d28a5fc3aa973/docs/WINDOWS_NEW_APP_BUILD.md) を参照。管理Windowsで `scripts/Start-AFLocalSigner.ps1` により自己所有の証明書を選択・作成（信頼ストア登録なし）。初回 `scripts/Build-AFWindowsLocalDistribution.ps1`、通常更新 `scripts/Build-AFWindowsLocalPayload.ps1`。独立レビューした設定/ICO/EXEハッシュ、証明書pin、別wrapper GUIDを渡す。自分用のローカル評価生成物と正式オンライン配布は別。自己署名を正式信頼済みに見せない、警告回避・有料契約・秘密鍵の送信なし。ネットワーク取得を伴わない既存のオフライン評価経路も維持。利用者PCの非管理者実機、正式署名、実アプリ移行・公開は別検収。手動のinstaller評価では全6成果物一括生成fixtureも実行する。
