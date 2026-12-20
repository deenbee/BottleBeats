# Builds BottleBeats.exe and a portable release zip in .\release
# Usage: powershell -ExecutionPolicy Bypass -File build.ps1
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$version = (Select-String -Path "src\ver_info_.py" -Pattern 'self\.ver_\s*=\s*"([^"]+)"').Matches[0].Groups[1].Value
$tag = "v" + ($version -replace '\s+', '-').ToLower()
Write-Host "Building BottleBeats mini $version ($tag)"

# Python for the venv: the one actions/setup-python installed (CI), else 3.13 from the
# py launcher (pygame 2.6 ships wheels up to 3.13; newer versions would compile it from source)
if (-not (Test-Path ".venv")) {
    if ($env:pythonLocation) { & (Join-Path $env:pythonLocation "python.exe") -m venv .venv }
    else {
        py -3.13 -m venv .venv
        if ($LASTEXITCODE -ne 0) { py -3 -m venv .venv }
    }
    if ($LASTEXITCODE -ne 0) { throw "could not create .venv" }
}
& .venv\Scripts\python.exe --version
& .venv\Scripts\python.exe -m pip install --upgrade pip | Out-Null
& .venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-dev.txt
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }
# Optional Rust DSP module (faster lo-fi / filter). Skipped when Rust is not installed:
# the app falls back to numpy/scipy with the same sound.
if (Get-Command cargo -ErrorAction SilentlyContinue) {
    & .venv\Scripts\python.exe -m pip install ./native/bb_dsp
    if ($LASTEXITCODE -ne 0) { Write-Warning "bb_dsp (Rust) build failed - using the numpy engine" }
} else { Write-Host "Rust not found - building without bb_dsp (numpy engine)" }
& .venv\Scripts\python.exe -m PyInstaller --noconfirm --clean BottleBeats.spec
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed" }

$out = "release\BottleBeats-mini-$tag-windows"
if (Test-Path $out) { Remove-Item -Recurse -Force $out }
New-Item -ItemType Directory -Force "$out\config", "$out\presets" | Out-Null
Copy-Item "dist\BottleBeats\BottleBeats.exe" $out
Copy-Item -Recurse "dist\BottleBeats\_internal" $out
Copy-Item -Recurse "assets" $out
Copy-Item "config\readme.md" "$out\config\"
Copy-Item "presets\readme.md" "$out\presets\"
Copy-Item -Recurse "presets\demos" "$out\presets\"
Copy-Item "README.md", "LICENSE" $out

$zip = "$out.zip"
if (Test-Path $zip) { Remove-Item -Force $zip }
# Python zipfile writes portable "/" paths (Compress-Archive in PS 5.1 writes "\")
& .venv\Scripts\python.exe -c "import shutil,sys; shutil.make_archive(sys.argv[1], 'zip', sys.argv[1])" $out
if ($LASTEXITCODE -ne 0) { throw "zip failed" }
Write-Host "Done: $zip"
