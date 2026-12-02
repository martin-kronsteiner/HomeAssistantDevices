param([string]$Python = 'python')

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$project = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$venv = Join-Path $project '.build-venv'
$venvPython = Join-Path $venv 'Scripts\python.exe'
$versionFile = Join-Path $project 'companion\VERSION'
$appVersion = (Get-Content -LiteralPath $versionFile -Raw).Trim()
if ($appVersion -notmatch '^\d+\.\d+\.\d+$') {
    throw "Invalid Windows app version in $versionFile"
}

if (-not (Test-Path -LiteralPath $venvPython)) {
    & $Python -m venv $venv
    if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment setup failed.' }
}
& $venvPython -m pip install --disable-pip-version-check -r (Join-Path $project 'companion\requirements-build.txt')
if ($LASTEXITCODE -ne 0) { throw 'Build dependencies could not be installed.' }

$dist = Join-Path $project 'dist'
$work = Join-Path $project 'build'
$icons = Join-Path $project 'companion\icons'
$args = @(
    '-m', 'PyInstaller', '--noconfirm', '--clean', '--onedir', '--windowed',
    '--name', 'AudioLightSync', '--distpath', $dist, '--workpath', $work,
    '--specpath', $work, '--contents-directory', '.',
    '--icon', (Join-Path $icons 'app.ico'),
    '--add-data', "$($icons);icons", '--collect-all', 'soundcard',
    (Join-Path $project 'companion\app.pyw')
)
& $venvPython @args
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller build failed.' }

$command = Get-Command ISCC.exe -ErrorAction SilentlyContinue
$compiler = if ($command) { $command.Source } else { $null }
if (-not $compiler) {
    $compiler = Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'
}
if (-not (Test-Path -LiteralPath $compiler)) { throw 'Inno Setup 6 (ISCC.exe) is required on the build PC.' }
& $compiler "/DAppVersion=$appVersion" (Join-Path $project 'tools\AudioLightSync.iss')
if ($LASTEXITCODE -ne 0) { throw 'Windows installer compilation failed.' }
Write-Host (Join-Path $dist "windows\AudioLightSync-Setup-$appVersion.exe")
