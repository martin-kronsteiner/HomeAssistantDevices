<#
.SYNOPSIS
Register, inspect, or remove per-user Windows sign-in startup.
.EXAMPLE
./tools/Set-AudioLightSyncAutostart.ps1 -Mode Status
.EXAMPLE
./tools/Set-AudioLightSyncAutostart.ps1 -Mode Enable
.EXAMPLE
./tools/Set-AudioLightSyncAutostart.ps1 -Mode Disable
#>
[CmdletBinding()]
param(
    [ValidateSet('Status', 'Enable', 'Disable')]
    [string]$Mode = 'Status'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$runKey = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
$name = 'AudioLightSync'
$companion = Join-Path (Split-Path -Parent $PSScriptRoot) 'companion'
$runner = Join-Path $companion 'tray.pyw'
$legacyRunner = Join-Path $companion 'startup.pyw'

if (-not (Test-Path -LiteralPath $runner -PathType Leaf)) {
    throw "Missing companion runner: $runner"
}

$launcher = Get-Command 'pyw.exe' -ErrorAction SilentlyContinue
if ($Mode -eq 'Enable' -and -not $launcher) {
    throw 'Windows Python launcher pyw.exe was not found on PATH.'
}

$current = Get-ItemPropertyValue -Path $runKey -Name $name -ErrorAction SilentlyContinue

if ($Mode -eq 'Status') {
    if ($current) {
        Write-Host "Auto-start entry: $current"
    } else {
        Write-Host 'Auto-start is not registered.'
    }
    return
}

if ($Mode -eq 'Enable') {
    $pairing = Join-Path $env:LOCALAPPDATA 'AudioLightSync\pairing.json'
    if (-not (Test-Path -LiteralPath $pairing -PathType Leaf)) {
        throw 'No local pairing found. Pair the companion once before enabling auto-start.'
    }
    $value = '"{0}" "{1}" --start' -f $launcher.Source, (Resolve-Path -LiteralPath $runner).Path
    $legacy = '"{0}" "{1}"' -f $launcher.Source, (Resolve-Path -LiteralPath $legacyRunner).Path
    if ($current -and $current -cne $value -and $current -cne $legacy) {
        throw "An AudioLightSync entry already points elsewhere: $current"
    }
    New-Item -Path $runKey -Force | Out-Null
    New-ItemProperty -Path $runKey -Name $name -Value $value -PropertyType String -Force | Out-Null
    Write-Host 'Tray and audio analysis will start for this Windows user at next sign-in.'
    return
}

if (-not $current) {
    Write-Host 'Auto-start is already disabled.'
    return
}

if ($launcher) {
    $expected = '"{0}" "{1}" --start' -f $launcher.Source, (Resolve-Path -LiteralPath $runner).Path
    $legacy = '"{0}" "{1}"' -f $launcher.Source, (Resolve-Path -LiteralPath $legacyRunner).Path
    if ($current -cne $expected -and $current -cne $legacy) {
        throw "Existing entry points elsewhere; not removing: $current"
    }
} elseif (-not $current.Contains((Resolve-Path -LiteralPath $runner).Path) -and
        -not $current.Contains((Resolve-Path -LiteralPath $legacyRunner).Path)) {
    throw "Existing entry points elsewhere; not removing: $current"
}

Remove-ItemProperty -Path $runKey -Name $name
Write-Host 'Auto-start removed for this Windows user.'
