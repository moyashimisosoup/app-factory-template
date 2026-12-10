"""Check the pinned offline subset against its reviewed Git blob IDs."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
FILES = [
  ".github/actions/windows-package/action.yml",
  "LICENSES/AF-WINDOWS-MIT.txt",
  "scripts/build_windows_package.py",
  "scripts/Build-AFWindowsLocalDistribution.ps1",
  "scripts/Build-AFWindowsLocalPayload.ps1",
  "scripts/Build-AFWindowsLocalSetup.ps1",
  "scripts/create_signed_setup_icon_fixture.py",
  "scripts/derive_windows_bootstrap_policy.py",
  "scripts/Invoke-AFLocalBuildSigning.ps1",
  "scripts/New-AFLocalSigningCertificate.ps1",
  "scripts/render_windows_bootstrap.py",
  "scripts/render_windows_fixed_setup.py",
  "scripts/render_windows_installer.py",
  "scripts/render_windows_launcher.py",
  "scripts/render_windows_profile.py",
  "scripts/render_windows_registration.py",
  "scripts/Sign-AFLocalExecutableCopy.ps1",
  "scripts/Start-AFLocalSigner.ps1",
  "scripts/test_af_local_build_signing.ps1",
  "scripts/test_af_local_signing.ps1",
  "scripts/test_windows_adoption_evidence.py",
  "scripts/test_windows_bootstrap_render.py",
  "scripts/test_windows_bootstrap.py",
  "scripts/test_windows_build_recipe.py",
  "scripts/test_windows_dist.py",
  "scripts/test_windows_fixed_setup.py",
  "scripts/test_windows_icon_pack.py",
  "scripts/test_windows_in_app_update.py",
  "scripts/test_windows_installer.py",
  "scripts/test_windows_lifecycle.py",
  "scripts/test_windows_local_distribution.py",
  "scripts/test_windows_online_install.py",
  "scripts/test_windows_online_prepare.py",
  "scripts/test_windows_package.py",
  "scripts/test_windows_profile.py",
  "scripts/test_windows_public_feed.py",
  "scripts/test_windows_registration.py",
  "scripts/test_windows_release_review.py",
  "scripts/test_windows_setup_progress.py",
  "scripts/test_windows_signed_feed.py",
  "scripts/test_windows_update_core.py",
  "scripts/verify_windows_builtin_gates_fixture.py",
  "scripts/verify_windows_complete_recipe_fixture.ps1",
  "scripts/verify_windows_fixture.ps1",
  "scripts/verify_windows_installed_worker.py",
  "scripts/verify_windows_local_payload_fixture.ps1",
  "scripts/verify_windows_manifest_fixture.ps1",
  "scripts/verify_windows_manifest.ps1",
  "scripts/verify_windows_registration_fixture.ps1",
  "scripts/verify_windows_signatures.ps1",
  "scripts/verify_windows_signed_setup_fixture.ps1",
  "scripts/verify_windows_small_bootstrap_fixture.ps1",
  "scripts/verify_windows_update_fixture.py",
  "scripts/verify_windows_worker_fixture.py",
  "scripts/windows_adoption_evidence.py",
  "scripts/windows_dist.py",
  "scripts/windows_fixed_setup.py",
  "scripts/windows_icon_pack.py",
  "scripts/windows_lifecycle.py",
  "scripts/windows_local_distribution.py",
  "scripts/windows_local_payload_checks.py",
  "scripts/windows_online_install.py",
  "scripts/windows_online_prepare.py",
  "scripts/windows_online_setup_ui.py",
  "scripts/windows_public_feed.py",
  "scripts/windows_release_review.py",
  "scripts/windows_signed_feed.py",
  "scripts/windows_update_core.py",
  "scripts/windows_update_worker.py",
  "scripts/windows_verifier_runtime.py",
  "templates/windows-distribution/app-dist.example.json",
  "templates/windows-distribution/fixed-setup.example.json",
  "templates/windows-distribution/fixture.iss.tpl",
  "templates/windows-distribution/public-feed.example.json",
  "templates/windows-distribution/small-bootstrap.cs.tpl",
  "templates/windows-distribution/stable-launcher.cs.tpl"
]

def verify():
    lock = json.loads((ROOT / "UPSTREAM.json").read_text(encoding="utf-8"))
    if (lock.get("schema_version") != 1
            or lock.get("upstream_repository") != "moyashimisosoup/app-factory"
            or not re.fullmatch(r"[0-9a-f]{40}", lock.get("upstream_commit", ""))
            or set(lock.get("files", {})) != set(FILES)):
        raise ValueError("Invalid upstream lock")
    for name in FILES:
        path = ROOT / name
        # Git's canonical text blobs use LF; tolerate Windows checkout CRLF.
        data = path.read_bytes().replace(b"\r\n", b"\n")
        blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
        if blob != lock["files"][name]:
            raise ValueError("Pinned source mismatch: " + name)
    print("Pinned evaluation source and MIT notice match")

if __name__ == "__main__":
    verify()
