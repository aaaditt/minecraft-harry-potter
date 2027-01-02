# Installs the pack described in pack.json as its own TLauncher version.
# Existing versions, mods and worlds are not changed.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$utf8 = New-Object Text.UTF8Encoding($false)

try {
    $pack = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'pack.json')) | ConvertFrom-Json
    $mc = Join-Path $env:APPDATA '.minecraft'
    $base = @($pack.bases | Where-Object { (Test-Path -LiteralPath (Join-Path $mc "versions\$_\$_.json")) -and (Test-Path -LiteralPath (Join-Path $mc "versions\$_\$_.jar")) })[0]
    if (-not $base) { throw "Open TLauncher, choose the version '$($pack.bases[0])', press Install and let the game open once. Then close it and run this again." }
    $baseDir = Join-Path $mc "versions\$base"
    $baseJson = Join-Path $baseDir "$base.json"
    $loader = [regex]::Match([IO.File]::ReadAllText($baseJson), 'net\.fabricmc:fabric-loader:(\d+\.\d+\.\d+)').Groups[1].Value
    if (-not $loader -or [version]$loader -lt [version]'0.20.1') { throw "'$base' has Fabric Loader '$loader', but 0.20.1 or newer is needed. In TLauncher, reinstall '$base' with the newest Fabric, then run this again." }
    $game = Join-Path $mc "instances\$($pack.folder)"
    New-Item -ItemType Directory -Force $game | Out-Null

    $wanted = @(@($pack.files | ForEach-Object { $_.path }) + @($pack.local) | Where-Object { $_ -like 'mods/*' } | ForEach-Object { Split-Path $_ -Leaf })
    $modsDir = Join-Path $game 'mods'
    if (Test-Path -LiteralPath $modsDir) {
        # Jars from an older copy of this pack are moved aside, not deleted.
        $old = @(Get-ChildItem -LiteralPath $modsDir -Filter *.jar | Where-Object { $wanted -notcontains $_.Name })
        if ($old.Count) {
            $bak = Join-Path $game 'old-mods'
            New-Item -ItemType Directory -Force $bak | Out-Null
            $old | Move-Item -Destination $bak -Force
        }
    }
    $i = 0
    foreach ($f in $pack.files) {
        $i++
        $dest = Join-Path $game $f.path
        New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
        if ((Test-Path -LiteralPath $dest) -and (Get-FileHash -LiteralPath $dest -Algorithm SHA512).Hash -eq $f.sha512) { continue }
        Write-Host "[$i/$($pack.files.Count)] $(Split-Path $f.path -Leaf)"
        $tmp = "$dest.part"
        Invoke-WebRequest -Uri $f.url -OutFile $tmp -UseBasicParsing
        if ((Get-FileHash -LiteralPath $tmp -Algorithm SHA512).Hash -ne $f.sha512) {
            Remove-Item -LiteralPath $tmp
            throw "Download was damaged: $($f.path). Run this again."
        }
        Move-Item -LiteralPath $tmp -Destination $dest -Force
    }
    foreach ($l in $pack.local) { Copy-Item -LiteralPath (Join-Path $PSScriptRoot $l) (Join-Path $game $l) -Force }
    foreach ($t in $pack.texts) {
        $dest = Join-Path $game $t.path
        if (-not (Test-Path -LiteralPath $dest)) {
            New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
            [IO.File]::WriteAllText($dest, $t.text, $utf8)
        }
    }
    $servers = Join-Path $game 'servers.dat'
    if ($pack.serversDat -and -not (Test-Path -LiteralPath $servers)) { [IO.File]::WriteAllBytes($servers, [Convert]::FromBase64String($pack.serversDat)) }
    $opt = Join-Path $mc 'options.txt'; $newOpt = Join-Path $game 'options.txt'
    if ((Test-Path -LiteralPath $opt) -and -not (Test-Path -LiteralPath $newOpt)) { Copy-Item -LiteralPath $opt $newOpt }

    # Copy the base version under a new name and point it at the pack's own folder.
    $verDir = Join-Path $mc "versions\$($pack.name)"
    New-Item -ItemType Directory -Force $verDir | Out-Null
    $json = [IO.File]::ReadAllText($baseJson)
    if (-not $json.Contains('${game_directory}')) { throw "Unexpected version file: $baseJson" }
    $json = $json.Replace('${game_directory}', $game.Replace('\', '\\'))
    $json = [regex]::Replace($json, '("id"\s*:\s*)"' + [regex]::Escape($base) + '"', '$1"' + $pack.name + '"')
    [IO.File]::WriteAllText((Join-Path $verDir "$($pack.name).json"), $json, $utf8)
    Copy-Item -LiteralPath (Join-Path $baseDir "$base.jar") (Join-Path $verDir "$($pack.name).jar") -Force
    Write-Host "`nDONE. Restart TLauncher, pick the version '$($pack.name)' and press Play." -ForegroundColor Green
    if ($pack.server) { Write-Host "Server: $($pack.server)" }
} catch {
    Write-Host "`nSTOPPED: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
