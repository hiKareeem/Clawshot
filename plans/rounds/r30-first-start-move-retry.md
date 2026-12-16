# Windows first start: installing uv

The maintainer reported one failed installation in five first starts. Windows refused to move
`uv.exe` after the version check, the temporary folder remained, and a second start worked.
A short-lived lock is consistent with this report, not an established cause.

## Decision

Keep the SHA-256 check before unpacking and the version check before publication. The next start
uses an existing cached executable without probing it. Moving first could leave an unusable copy
there after a failed probe. The maintainer proposed a bounded move retry. The implementation
retries only the local file operation after I/O or access errors, waiting 50, 100, 200 and 400 ms
before a final attempt. It does not redownload or repeat the probe of the downloaded file.
If another start publishes its copy before any move, including the last, the installer leaves
that copy in place and checks that it runs before using it.

Cleanup retries independently on the same schedule for this attempt's temporary directory only.
A permanent lock can still leave that directory behind. Cleanup does not hide the original error,
turn an installed copy into a failed start or sweep other downloads that may still be running.

## Offline coverage

[Windows installer tests](../../tests/test_ui_bootstrap_windows.py) supply a synthetic archive in
Windows PowerShell 5.1. Real read handles deny deletion of the executable or archive. The tests
release the handle at a retry boundary, leave it open through failure, or simulate another start
publishing its copy. On the last move they distinguish a working copy from one that fails
its version check. They also cover a failed download probe and corrupt downloads. These cases
do not measure the duration of the original failure or exercise a real download or app launch.
No game change or gameplay check is involved.
