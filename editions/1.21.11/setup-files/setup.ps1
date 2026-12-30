# Installs the pack described in pack.json as its own TLauncher version.
# Existing versions, mods and worlds are not changed.
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$utf8 = New-Object Text.UTF8Encoding($false)

# The wizarding world mod's 1.21.11 file uses things that only exist in newer Minecraft, so its startup script never runs.
# Its licence does not allow sharing edited copies, so the corrected files are made here, on your PC, from your own download.
$newer = 'cinnabar|sulfur|golden_dandelion'
function Remove-Newer($o) {
    if ($o -is [string]) { if ($o -match "^(minecraft:)?\w*($newer)\w*$") { return $null }; return $o }
    if ($o -is [Array]) {
        $list = New-Object Collections.ArrayList
        foreach ($x in $o) { $c = Remove-Newer $x; if ($null -ne $c) { [void]$list.Add($c) } }
        return ,($list.ToArray())
    }
    if ($o -is [Management.Automation.PSCustomObject]) {
        $r = [ordered]@{}
        foreach ($p in $o.PSObject.Properties) {
            $c = Remove-Newer $p.Value
            if ($null -eq $c) { return $null }
            if ($p.Name -eq 'blocks' -and $c -is [Array] -and $c.Count -eq 0) { return $null }
            $r[$p.Name] = $c
        }
        return [pscustomobject]$r
    }
    return $o
}
function New-DataFix($source, $target) {
    Add-Type -AssemblyName System.IO.Compression, System.IO.Compression.FileSystem
    $in = [IO.Compression.ZipFile]::OpenRead($source)
    if (Test-Path -LiteralPath $target) { Remove-Item -LiteralPath $target }
    $out = [IO.Compression.ZipFile]::Open($target, 'Create')
    $add = { param($name, $text) $w = New-Object IO.StreamWriter($out.CreateEntry($name).Open(), $utf8); $w.Write($text); $w.Dispose() }
    try {
        & $add 'fabric.mod.json' '{"schemaVersion":1,"id":"z_hpww_data_fix","version":"1.0.0","name":"HPWW 1.21.11 data fix","description":"Locally generated overrides so Harry Potter Wizarding World 0.4 starts on Minecraft 1.21.11","environment":"*","depends":{"minecraft":"1.21.11","mr_harry_potterwizardingworld":"0.4-1.21.11"}}'
        foreach ($e in $in.Entries) {
            if ($e.FullName -notmatch '^data/.*\.(json|mcfunction)$') { continue }
            $rd = New-Object IO.StreamReader($e.Open(), $utf8); $t = $rd.ReadToEnd(); $rd.Dispose()
            if ($e.FullName.EndsWith('.mcfunction')) {
                if ($t.Contains('air_drag_modifier')) { & $add $e.FullName ((($t -split "`n") | Where-Object { -not $_.Contains('air_drag_modifier') }) -join "`n") }
            } elseif ($t -match $newer) { & $add $e.FullName (ConvertTo-Json (Remove-Newer (ConvertFrom-Json $t)) -Depth 100 -Compress) }
        }
    } finally { $out.Dispose(); $in.Dispose() }
}
try {
    $pack = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'pack.json')) | ConvertFrom-Json
    $mc = Join-Path $env:APPDATA '.minecraft'
    $baseDir = Join-Path $mc "versions\$($pack.base)"
    $baseJson = Join-Path $baseDir "$($pack.base).json"
    if (-not (Test-Path -LiteralPath $baseJson)) {
        throw "Open TLauncher, choose the version '$($pack.base)', press Install and let the game open once. Then close it and run this again."
    }
    $game = Join-Path $mc "instances\$($pack.folder)"
    New-Item -ItemType Directory -Force $game | Out-Null

    $wanted = @(@($pack.files) + @($pack.embedded) | Where-Object { $_.path -like 'mods/*' } | ForEach-Object { Split-Path $_.path -Leaf })
    if ($pack.dataFix) { $wanted += Split-Path $pack.dataFix.target -Leaf }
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
    foreach ($e in $pack.embedded) { [IO.File]::WriteAllBytes((Join-Path $game $e.path), [Convert]::FromBase64String($e.base64)) }
    if ($pack.dataFix) {
        Write-Host 'Building the 1.21.11 fix'
        New-DataFix (Join-Path $game $pack.dataFix.source) (Join-Path $game $pack.dataFix.target)
    }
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
    $json = [regex]::Replace($json, '("id"\s*:\s*)"' + [regex]::Escape($pack.base) + '"', '$1"' + $pack.name + '"')
    [IO.File]::WriteAllText((Join-Path $verDir "$($pack.name).json"), $json, $utf8)
    Copy-Item -LiteralPath (Join-Path $baseDir "$($pack.base).jar") (Join-Path $verDir "$($pack.name).jar") -Force
    Write-Host "`nDONE. Restart TLauncher, pick the version '$($pack.name)' and press Play." -ForegroundColor Green
    if ($pack.server) { Write-Host "Server: $($pack.server)" }
} catch {
    Write-Host "`nSTOPPED: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
