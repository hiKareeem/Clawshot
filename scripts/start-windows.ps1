# Clawshot start for Windows; Clawshot.bat runs this file. It uses uv from the PATH or from this folder's .tools,
# and otherwise downloads the pinned official uv release from GitHub into .tools, checking its SHA-256 against the
# value below before anything is unpacked or run. Nothing is installed system-wide: no admin, no PATH or profile
# change. Then it starts the UI with the locked dependencies and the app-window extra (pywebview).
# Keep this file ASCII: Windows PowerShell 5.1 reads a file without a byte order mark in the ANSI code page.

$ErrorActionPreference = 'Stop'

# Pinned uv release: https://github.com/astral-sh/uv/releases/tag/0.13.7 (an immutable GitHub release). The hashes
# are that release's own sha256.sum values. Bump the version and every hash together, in clawshot.sh too.
$UvVersion = '0.13.7'
$UvSha256 = @{
    'x86_64-pc-windows-msvc'  = '0cdc5b38fe5a8168ed6a25814f5ba43c21d313dd3187314fccb37b7cec46e021'
    'aarch64-pc-windows-msvc' = '505d9e65e7692bac3ddf98c66754aa26c5050c409c184af30a881a0a72cc85e3'
}

$Root = Split-Path -Parent $PSScriptRoot
$Tools = Join-Path $Root '.tools'
$UvDir = Join-Path $Tools "uv-$UvVersion"
$UvExe = Join-Path $UvDir 'uv.exe'
$ReleasePage = "https://github.com/astral-sh/uv/releases/tag/$UvVersion"

function Exit-WithMessage([string[]]$Lines) {
    Write-Host ''
    foreach ($line in $Lines) { Write-Host $line }
    exit 1
}

# Windows can briefly deny a rename or removal after an executable exits.
# Retry just the file operation, never the download, verification or probe.
function Invoke-WithFileRetry([scriptblock]$Operation) {
    foreach ($delay in 50, 100, 200, 400) {
        try {
            & $Operation
            return
        } catch [IO.IOException], [UnauthorizedAccessException] {
            Start-Sleep -Milliseconds $delay
        }
    }
    & $Operation
}

function Assert-UvStarts([string]$Exe) {
    & $Exe --version | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'uv --version failed' }
}

function Install-PinnedUv {
    # The machine's own architecture, also when this PowerShell runs emulated (x86 or x64 on ARM64).
    $arch = $env:PROCESSOR_ARCHITEW6432
    if (-not $arch) { $arch = $env:PROCESSOR_ARCHITECTURE }
    switch ($arch) {
        'AMD64' { $target = 'x86_64-pc-windows-msvc' }
        'ARM64' { $target = 'aarch64-pc-windows-msvc' }
        default {
            Exit-WithMessage @(
                "Clawshot has no uv download for this computer (Windows $arch).",
                "Install uv yourself from $ReleasePage, then double-click Clawshot.bat again."
            )
        }
    }
    $asset = "uv-$target.zip"
    $url = "https://github.com/astral-sh/uv/releases/download/$UvVersion/$asset"
    $expected = $UvSha256[$target]

    Write-Host "Downloading uv $UvVersion (the tool that runs Clawshot) once from its official GitHub release into `"$UvDir`"; uv stays inside this app folder."

    # $failure names the step that stops; it is cleared only when uv is in place.
    $failure = $null
    $work = $null
    try {
        $failure = "Windows did not let it write to `"$Tools`""
        $work = Join-Path $Tools ("download-" + [Guid]::NewGuid().ToString('N'))
        New-Item -ItemType Directory -Force -Path $work | Out-Null
        $archive = Join-Path $work $asset
        $unpacked = Join-Path $work 'uv.exe'

        $failure = 'no internet connection, or the download was blocked'
        [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = 'SilentlyContinue'
        Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $archive -TimeoutSec 180

        # Nothing from the download is opened before this check.
        $failure = 'the downloaded file is not the expected one (its SHA-256 differs); it was not unpacked or run'
        # An inherited PowerShell 7 PSModulePath can hide Get-FileHash in Windows PowerShell 5.1.
        $sha256 = [System.Security.Cryptography.SHA256]::Create()
        try {
            $stream = [System.IO.File]::OpenRead($archive)
            try {
                $actual = [BitConverter]::ToString($sha256.ComputeHash($stream)).Replace('-', '').ToLowerInvariant()
            } finally {
                $stream.Dispose()
            }
        } finally {
            $sha256.Dispose()
        }
        if ($actual -ne $expected) { throw 'SHA-256 mismatch' }

        $failure = 'the downloaded file could not be unpacked'
        Add-Type -AssemblyName 'System.IO.Compression', 'System.IO.Compression.FileSystem'
        $zip = [System.IO.Compression.ZipFile]::OpenRead($archive)
        try {
            $entry = $zip.GetEntry('uv.exe')
            if ($null -eq $entry) { throw 'uv.exe is missing from the archive' }
            [System.IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $unpacked, $true)
        } finally {
            $zip.Dispose()
        }

        # Later starts trust the cached executable, so probe before publishing it.
        $failure = 'the downloaded uv did not start on this computer'
        Assert-UvStarts $unpacked

        $failure = "Windows did not let it write to `"$UvDir`""
        New-Item -ItemType Directory -Force -Path $UvDir | Out-Null
        $installedHere = Invoke-WithFileRetry {
            # File.Move never overwrites. Check for a concurrent install *after* a
            # failed move, even on the last attempt, instead of racing an Exists check.
            try {
                [IO.File]::Move($unpacked, $UvExe)
                return $true
            } catch [IO.IOException], [UnauthorizedAccessException] {
                if (-not [IO.File]::Exists($UvExe)) { throw }
                return $false
            }
        }
        if (-not $installedHere) {
            $failure = 'the cached uv did not start on this computer'
            Assert-UvStarts $UvExe
        }
        $failure = $null
    } catch {
        # Reported once below, in $failure's words.
    } finally {
        if ($work -and [IO.Directory]::Exists($work)) {
            try {
                Invoke-WithFileRetry { [IO.Directory]::Delete($work, $true) }
            } catch [IO.IOException], [UnauthorizedAccessException] {
                # A persistent lock must not mask the install result. Other downloads may be active.
            }
        }
    }
    if ($failure) {
        Exit-WithMessage @(
            "Clawshot could not install uv: $failure.",
            "Download $url yourself, put the uv.exe from it in `"$UvDir`", then double-click Clawshot.bat again."
        )
    }
}

$onPath = Get-Command uv -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
if ($onPath) {
    $uv = $onPath.Path
} elseif (Test-Path -LiteralPath $UvExe -PathType Leaf) {
    $uv = $UvExe
} else {
    Install-PinnedUv
    $uv = $UvExe
}

# The uv cache and this folder are often on different drives; copying is expected there, so skip uv's hardlink warning.
if (-not $env:UV_LINK_MODE) { $env:UV_LINK_MODE = 'copy' }
& $uv run --project $Root --frozen --no-dev --extra ui python -m clawshot.ui @args
$status = $LASTEXITCODE
if ($status -ne 0) {
    Write-Host ''
    Write-Host 'Clawshot stopped. The lines above say why.'
}
exit $status
