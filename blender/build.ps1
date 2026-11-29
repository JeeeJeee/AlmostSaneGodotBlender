# Builds the installable extension zip into dist\ (e.g. dist\AlmostSaneGodotExporter-0.1.0.zip).
# The version in the file name comes from blender_manifest.toml.
#
# Usage:  .\build.ps1
#         .\build.ps1 -Blender "C:\path\to\blender.exe"   (otherwise $env:BLENDER or the newest installed Blender is used)

param(
    [string]$Blender = $env:BLENDER
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$dist = Join-Path $root 'dist'

if (-not $Blender) {
    $found = Get-ChildItem "$env:ProgramFiles\Blender Foundation\*\blender.exe" -ErrorAction SilentlyContinue |
        Sort-Object { [version]($_.Directory.Name -replace '[^\d.]', '') } -Descending |
        Select-Object -First 1
    if (-not $found) { throw "Blender not found. Pass -Blender <path to blender.exe> or set `$env:BLENDER." }
    $Blender = $found.FullName
}

Write-Host "Using $Blender"
New-Item -ItemType Directory -Force $dist | Out-Null

& $Blender --factory-startup --command extension build --source-dir $root --output-dir $dist
if ($LASTEXITCODE -ne 0) { throw "Build failed (exit code $LASTEXITCODE)" }

$zip = Get-ChildItem $dist -Filter *.zip | Sort-Object LastWriteTime -Descending | Select-Object -First 1
Write-Host ""
Write-Host "Built: $($zip.FullName)"
