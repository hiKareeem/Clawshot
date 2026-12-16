"""Run the shipped installer offline in Windows PowerShell 5.1, including inherited PS7 modules."""

import hashlib
import os
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows PowerShell 5.1 regression")
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def uv_archive(tmp_path_factory):
    folder = tmp_path_factory.mktemp("synthetic-uv")
    source = folder / "Uv.cs"
    source.write_text(
        'class Uv { static int Main() { System.Console.WriteLine("synthetic uv"); '
        'string mode = System.Environment.GetEnvironmentVariable("TEST_UV_CASE"); '
        'bool cached = System.AppDomain.CurrentDomain.BaseDirectory.Contains("uv-0.13.7"); '
        'return mode == "bad-probe" || (cached && mode == "last-bad") ? 1 : 0; } }'
    )
    compiler = Path(os.environ["SYSTEMROOT"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    executable = folder / "uv.exe"
    subprocess.run([str(compiler), "/nologo", f"/out:{executable}", str(source)], check=True, capture_output=True)
    archive = folder / "uv.zip"
    with zipfile.ZipFile(archive, "w") as stream:
        stream.write(executable, "uv.exe")
    return archive, executable.read_bytes()


def run_installer(tmp_path, uv_archive, *, modules="normal", valid=True, case=""):
    powershell = Path(os.environ["SYSTEMROOT"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    ps7_modules = Path(os.environ["PROGRAMFILES"]) / "PowerShell/7/Modules"
    if modules == "ps7" and not ps7_modules.is_dir():
        pytest.skip("PowerShell 7 modules are not installed")
    archive, _ = uv_archive
    expected = hashlib.sha256(archive.read_bytes()).hexdigest() if valid else "0" * 64
    scripts = tmp_path / "App with spaces/scripts"
    scripts.mkdir(parents=True)
    # Supply a local archive and its digest. For lock cases keep a real Windows read handle
    # without delete sharing, releasing it at the first retry instead of racing a timer.
    prefix = (ROOT / "scripts/start-windows.ps1").read_text(encoding="ascii").split("$onPath =", 1)[0]
    if case in ("last-good", "last-bad"):
        # Put a competing file in place just before the real final Move, after any precheck.
        move = "[IO.File]::Move($unpacked, $UvExe)"
        prefix = prefix.replace(move, "if ($script:attempts -eq 4) { Publish-OtherUv }; " + move)
    command = (
        prefix
        + r"""
function Invoke-WebRequest {
    param($Uri, $OutFile, $TimeoutSec, [switch]$UseBasicParsing)
    if ($Uri -notlike 'https://github.com/astral-sh/uv/releases/download/*') { throw 'Unexpected URL' }
    [IO.File]::Copy($env:TEST_UV_ARCHIVE, $OutFile)
    if ($env:TEST_UV_CASE -eq 'cleanup') { $script:lock = [IO.File]::OpenRead($OutFile) }
}
function Publish-OtherUv {
    [IO.File]::Copy($unpacked, $UvExe)
    [IO.File]::SetLastWriteTimeUtc($UvExe, [datetime]'2001-01-01T00:00:00Z')
    Write-Host 'Competing install'
}
$script:attempts = 0
if ($env:TEST_UV_CASE -in 'move', 'busy', 'race', 'last-good', 'last-bad') {
    function New-Item {
        param($ItemType, [switch]$Force, $Path)
        Microsoft.PowerShell.Management\New-Item @PSBoundParameters
        if ($Path -eq $UvDir) { $script:lock = [IO.File]::OpenRead($unpacked) }
    }
}
if ($env:TEST_UV_CASE -in 'move', 'busy', 'race', 'cleanup', 'last-good', 'last-bad') {
    function Start-Sleep {
        param($Milliseconds)
        Write-Host "File busy: $Milliseconds"
        $script:attempts++
        if ($env:TEST_UV_CASE -like 'last-*' -and $script:attempts -lt 4) { return }
        if ($env:TEST_UV_CASE -ne 'busy' -and $script:lock.CanRead) {
            $script:lock.Dispose()
            if ($env:TEST_UV_CASE -eq 'race') { Publish-OtherUv }
        }
    }
}
$UvSha256['x86_64-pc-windows-msvc'] = $env:TEST_UV_DIGEST
$UvSha256['aarch64-pc-windows-msvc'] = $env:TEST_UV_DIGEST
Install-PinnedUv
if ($env:TEST_UV_CASE) { exit 0 }
& $UvExe --version
exit $LASTEXITCODE
"""
    )
    script = scripts / "installer.ps1"
    script.write_text(command, encoding="ascii")
    normal = f"{Path(os.environ['PROGRAMFILES']) / 'WindowsPowerShell/Modules'};{powershell.parent / 'Modules'}"
    env = os.environ | {
        "PSMODULEPATH": str(ps7_modules) if modules == "ps7" else normal,
        "TEST_UV_ARCHIVE": str(archive),
        "TEST_UV_DIGEST": expected,
        "TEST_UV_CASE": case,
    }
    result = subprocess.run(
        [str(powershell), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return result, scripts.parent / ".tools/uv-0.13.7/uv.exe"


@pytest.mark.parametrize("modules", ["normal", "ps7"])
@pytest.mark.parametrize("valid", [True, False], ids=["verified", "corrupt"])
def test_installer_verifies_download_without_module_hash_cmdlet(tmp_path, uv_archive, modules, valid):
    result, installed = run_installer(tmp_path, uv_archive, modules=modules, valid=valid)
    _, executable = uv_archive
    diagnostic = (result.returncode, result.stdout, result.stderr)
    if valid:
        assert result.returncode == 0, diagnostic
        assert installed.read_bytes() == executable
        assert "synthetic uv" in result.stdout, diagnostic
    else:
        assert result.returncode == 1, diagnostic
        assert "SHA-256 differs" in result.stdout, diagnostic
        assert not installed.exists()
        assert "synthetic uv" not in result.stdout, diagnostic
    assert not list(installed.parents[1].glob("download-*"))


@pytest.mark.parametrize("case", ["move", "cleanup", "race"])
def test_installer_recovers_after_file_is_released(tmp_path, uv_archive, case):
    other = tmp_path / "App with spaces/.tools/download-other"
    other.mkdir(parents=True)
    result, installed = run_installer(tmp_path, uv_archive, case=case)
    assert result.returncode == 0, (result.stdout, result.stderr)
    assert "File busy:" in result.stdout, result.stdout
    assert installed.read_bytes() == uv_archive[1]
    if case == "race":
        assert installed.stat().st_mtime == 978307200  # Other installation's timestamp, 2001-01-01 UTC.
    assert list(installed.parents[1].glob("download-*")) == [other]


@pytest.mark.parametrize("case", ["last-good", "last-bad"])
def test_final_move_uses_only_a_working_concurrent_install(tmp_path, uv_archive, case):
    result, installed = run_installer(tmp_path, uv_archive, case=case)
    diagnostic = (result.returncode, result.stdout, result.stderr)
    assert "Competing install" in result.stdout, diagnostic
    assert result.returncode == (0 if case == "last-good" else 1), diagnostic
    if case == "last-bad":
        assert "the cached uv did not start" in result.stdout, diagnostic
    assert installed.stat().st_mtime == 978307200
    assert not list(installed.parents[1].glob("download-*"))


@pytest.mark.parametrize(
    ("case", "message"),
    [("busy", "Windows did not let it write"), ("bad-probe", "the downloaded uv did not start")],
)
def test_installer_reports_failure_without_publishing_uv(tmp_path, uv_archive, case, message):
    result, installed = run_installer(tmp_path, uv_archive, case=case)
    assert result.returncode == 1, (result.stdout, result.stderr)
    assert f"Clawshot could not install uv: {message}" in result.stdout, result.stdout
    assert "Download " in result.stdout and "yourself" in result.stdout, result.stdout
    assert not installed.exists()
    if case == "busy":
        assert 0 < result.stdout.count("File busy:") <= 8, result.stdout
    else:
        assert not list(installed.parents[1].glob("download-*"))
