param([string]$ArtifactDir)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot -Parent
Set-Location -LiteralPath $root
function Check-Exit { if ($LASTEXITCODE -ne 0) { throw "Build step failed with exit code $LASTEXITCODE" } }
uv sync --locked --all-extras
Check-Exit
npm.cmd ci
Check-Exit
uv run --locked --all-extras python scripts/check_consistency.py
Check-Exit
npm.cmd run slides
Check-Exit
uv run --locked --extra report python deliverables/report/build_report.py
Check-Exit
if ($ArtifactDir) {
    & "$PSScriptRoot/export_slides.ps1" -OutputDir (Join-Path $ArtifactDir 'slides')
} else {
    & "$PSScriptRoot/export_slides.ps1"
}
uv run --locked --all-extras python scripts/check_consistency.py --built
Check-Exit
uv run --locked --all-extras python -m unittest discover -s tests -v
Check-Exit
if ($ArtifactDir) {
    uv run --locked --all-extras python scripts/package_deliverables.py --output-dir $ArtifactDir
    Check-Exit
}
