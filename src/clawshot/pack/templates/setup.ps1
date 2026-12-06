param([ValidateSet('make', 'play')][string]$Action = 'make')
$ErrorActionPreference = 'Stop'
try {
    $root = $PSScriptRoot
    $manifest = Get-Content -LiteralPath (Join-Path $root 'pack.json') -Raw | ConvertFrom-Json
    $configPath = Join-Path $root 'folders.json'
    if (Test-Path -LiteralPath $configPath) {
        $config = Get-Content -LiteralPath $configPath -Raw | ConvertFrom-Json
    } elseif ($Action -eq 'make') {
        $config = [pscustomobject]@{
            romfs = (Read-Host 'Your game .nup or .nx file, or extracted romfs folder (no quotes)').Trim()
            game = (Read-Host 'Optional Hookshot or Longshot 3.x game folder containing bin, or Longshot Launcher folder or its data folder (no quotes; empty = emulator)').Trim()
        }
    } else {
        throw 'Run Make seed.bat first.'
    }
    # Check the source before generation, cache creation or saving configuration.
    $config.romfs = [IO.Path]::GetFullPath($config.romfs)
    if (Test-Path -LiteralPath $config.romfs -PathType Container) {
        # Folder preflight needs no uv/Python installation.
        $files = @(
            'Pack/ZsDic.pack.zs',
            'GameData/GameDataList.Product.110.byml.zs',
            'RSDB/EventSetting.Product.111.rstbl.byml.zs',
            'Banc/KokiriForest/KokiriForest_Child_Dynamic.bcett.byml.zs'
        )
        $hashes = ''
        foreach ($file in $files) {
            $stream = [IO.File]::OpenRead((Join-Path $config.romfs $file))
            $fileSha = [Security.Cryptography.SHA256]::Create()
            try {
                $hashes += [BitConverter]::ToString($fileSha.ComputeHash($stream)).Replace('-', '').ToLowerInvariant() + "`n"
            } finally { $stream.Dispose(); $fileSha.Dispose() }
        }
        $sha = [Security.Cryptography.SHA256]::Create()
        try {
            $actual = [BitConverter]::ToString($sha.ComputeHash([Text.Encoding]::ASCII.GetBytes($hashes))).Replace('-', '').ToLowerInvariant()
        } finally { $sha.Dispose() }
        if ($actual -ne $manifest.romfs_sha256) {
            throw "RomFS does not match build $($manifest.build). Fingerprint $actual; expected $($manifest.romfs_sha256). Stop and report in help."
        }
    } else {
        # NUP and NX extents may use zstd: bootstrap the locked reader, not the generator.
        Get-Command uv -ErrorAction Stop | Out-Null
        & uv run --project $root --frozen --no-dev python -m clawshot.pack.source $config.romfs --expected $manifest.romfs_sha256
        if ($LASTEXITCODE -ne 0) { throw 'NUP/NX version/integrity check failed. No seed or cache was created.' }
    }
    # Packs made before Longshot support saved this folder as "hookshot"; read it as the game folder.
    $game = if ($config.PSObject.Properties['game']) { $config.game } else { $config.hookshot }
    if ($game) {
        $game = [IO.Path]::GetFullPath($game)
    }
    foreach ($folder in @($config.romfs, $game)) {
        if (-not $folder) { continue }
        $full = [IO.Path]::GetFullPath($folder).TrimEnd('\', '/')
        if ($root -eq $full -or $root.StartsWith($full + '\', [StringComparison]::OrdinalIgnoreCase) -or $full.StartsWith($root + '\', [StringComparison]::OrdinalIgnoreCase)) {
            throw 'Extract the pack outside your RomFS, Hookshot and Longshot folders.'
        }
    }
    # Runtime chooses a legacy game in bin or Launcher 2's default built version with a seed-local profile.
    if ($Action -eq 'play' -and -not $game) {
        throw 'No Hookshot or Longshot folder configured. For emulator loading, follow docs/seed-pack.md (Emulator / console loading); do not run Play.'
    }
    if (-not (Test-Path -LiteralPath $configPath)) {
        $config.game = $game
        $config | ConvertTo-Json | Set-Content -LiteralPath $configPath -Encoding UTF8
    }
    Get-Command uv -ErrorAction Stop | Out-Null
    & uv run --project $root --frozen --no-dev python -m clawshot.pack.runtime $Action --root $root
    exit $LASTEXITCODE
} catch {
    Write-Host "ERROR: $_"
    exit 1
}
