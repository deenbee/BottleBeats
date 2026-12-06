# Builds BottleBeats.exe and a portable release zip in .\release
# Usage: powershell -ExecutionPolicy Bypass -File build.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$version = (Select-String -Path "src\ver_info_.py" -Pattern 'self\.ver_\s*=\s*"([^"]+)"').Matches[0].Groups[1].Value
$tag = "v" + ($version -replace '\s+', '-').ToLower()
Write-Host "Building BottleBeats mini $version ($tag)"

if (-not (Test-Path ".venv")) { py -3 -m venv .venv }
& .venv\Scripts\python.exe -m pip install --upgrade pip | Out-Null
& .venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }
& .venv\Scripts\python.exe -m PyInstaller --noconfirm --clean BottleBeats.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

$out = "release\BottleBeats-mini-$tag-windows"
if (Test-Path $out) { Remove-Item -Recurse -Force $out }
New-Item -ItemType Directory -Force "$out\config", "$out\presets" | Out-Null
Copy-Item "dist\BottleBeats.exe" $out
Copy-Item -Recurse "assets" $out
Copy-Item "config\readme.md" "$out\config\"
Copy-Item "presets\readme.md" "$out\presets\"
Copy-Item "README.md", "LICENSE" $out

$zip = "$out.zip"
if (Test-Path $zip) { Remove-Item -Force $zip }
# Python zipfile writes portable "/" paths (Compress-Archive in PS 5.1 writes "\")
& .venv\Scripts\python.exe -c "import shutil,sys; shutil.make_archive(sys.argv[1], 'zip', sys.argv[1])" $out
if ($LASTEXITCODE -ne 0) { throw "zip failed" }
Write-Host "Done: $zip"
