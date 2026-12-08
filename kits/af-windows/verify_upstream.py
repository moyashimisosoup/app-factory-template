"""Check the pinned offline subset against its reviewed Git blob IDs."""
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
FILES = [
  ".github/actions/windows-package/action.yml",
  "scripts/build_windows_package.py",
  "scripts/render_windows_installer.py",
  "scripts/render_windows_launcher.py",
  "scripts/render_windows_profile.py",
  "scripts/test_windows_adoption_evidence.py",
  "scripts/test_windows_bootstrap.py",
  "scripts/test_windows_dist.py",
  "scripts/test_windows_installer.py",
  "scripts/test_windows_lifecycle.py",
  "scripts/test_windows_package.py",
  "scripts/test_windows_profile.py",
  "scripts/test_windows_public_feed.py",
  "scripts/test_windows_update_core.py",
  "scripts/verify_windows_fixture.ps1",
  "scripts/verify_windows_installed_worker.py",
  "scripts/verify_windows_manifest.ps1",
  "scripts/verify_windows_manifest_fixture.ps1",
  "scripts/verify_windows_signatures.ps1",
  "scripts/verify_windows_update_fixture.py",
  "scripts/verify_windows_worker_fixture.py",
  "scripts/windows_adoption_evidence.py",
  "scripts/windows_dist.py",
  "scripts/windows_lifecycle.py",
  "scripts/windows_public_feed.py",
  "scripts/windows_update_core.py",
  "scripts/windows_update_worker.py",
  "templates/windows-distribution/app-dist.example.json",
  "templates/windows-distribution/fixture.iss.tpl",
  "templates/windows-distribution/public-feed.example.json",
  "templates/windows-distribution/stable-launcher.cs.tpl",
  "LICENSES/AF-WINDOWS-MIT.txt"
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
    print("Pinned offline source and MIT notice match")

if __name__ == "__main__":
    verify()
