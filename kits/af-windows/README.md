# AF-Windows planning kit (evaluation)

App Factory Basic optional offline Windows planning subset. Source: [App Factory at a29c0b968759c5e8faa9371e560d384cc0357ef0](https://github.com/moyashimisosoup/app-factory/tree/a29c0b968759c5e8faa9371e560d384cc0357ef0). Original source files copied without changes, listed in UPSTREAM.json with Git blob IDs. Preserve [upstream MIT notice](LICENSES/AF-WINDOWS-MIT.txt); original Basic license unchanged. See [upstream scoped grant](https://github.com/moyashimisosoup/app-factory/blob/a29c0b968759c5e8faa9371e560d384cc0357ef0/docs/WINDOWS_LICENSE_SCOPE.md). This is not an installer, updater, signature provider or production release.

## 新規Windowsアプリ
Python 3.12+ が利用可能な環境で、このディレクトリを作業ディレクトリとして実行する。クラウドCIやAI開発環境でも利用でき、利用者のPCにPythonを導入することを必須にしない。
1. templates/windows-distribution/app-dist.example.json を別の場所に複製し、固有app_id、GUID、版、表示名、実行ファイル名を設定。例の識別子を再利用しない。秘密情報や実データを含めない。
2. python scripts/render_windows_profile.py PROFILE_JSON NEW_DIR
3. app-dist.json、distribution-plan.json、DISTRIBUTION.mdをレビューする。確定したapp commitと上記kit commitを --app-commit / --kit-commit で両方指定すれば acceptance.json も生成できる。生成先は新規ディレクトリのみ。
4. python scripts/windows_adoption_evidence.py check NEW_DIR/acceptance.json で検収の未完了項目を確認。完成判定は独立証拠と本人承認が必要。

既存アプリのGUID・パス・更新契約を無断変更しない。Web/PWAのみならWindows配布は対象外。Privateデータ・成果物はPrivate環境に留める。上流の[導入手順](https://github.com/moyashimisosoup/app-factory/blob/a29c0b968759c5e8faa9371e560d384cc0357ef0/docs/WINDOWS_KIT_START_HERE.md) と[権利判断](https://github.com/moyashimisosoup/app-factory/blob/a29c0b968759c5e8faa9371e560d384cc0357ef0/docs/WINDOWS_RIGHTS_AND_SIGNING_DECISION.md) に従い、実アプリの組み込み、Inno等の正式利用、署名、配布は別工程とする。

## Update and verification
No automatic downloads or moving branch references. Review a new upstream commit, rights scope, exact source and dependency changes; replace the copied subset in a dedicated PR and update UPSTREAM.json; retain the MIT notice. Run python verify_upstream.py and python -m unittest discover -s scripts -p "test_windows*.py" -v from this directory. The verifier checks against the committed lock, not upstream authenticity; review the lock against the authenticated upstream separately. This subset excludes installers, binaries, account configuration, credential handling and private app records.
