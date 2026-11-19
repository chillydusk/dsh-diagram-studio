$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$source = Join-Path $here 'skill\diagram-draw'
$skills = Join-Path $env:USERPROFILE '.dsh\skills'
$target = Join-Path $skills 'diagram-draw'

if (-not (Test-Path (Join-Path $source 'SKILL.md'))) {
    throw "diagram-draw source not found: $source"
}
New-Item -ItemType Directory -Path $skills -Force | Out-Null
if (Test-Path $target) {
    $backup = "$target.backup-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    Move-Item -LiteralPath $target -Destination $backup
    Write-Host "existing skill moved to $backup"
}
Copy-Item -LiteralPath $source -Destination $target -Recurse -Force
Write-Host "installed diagram-draw -> $target"
Write-Host "Now install the dsh-diagram-studio bundle, then refresh DSH."
