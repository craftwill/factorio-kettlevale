param([string] $Scene="bakery", [int] $Frames=1)
$ErrorActionPreference='Stop'
[Diagnostics.Process]::GetCurrentProcess().PriorityClass='BelowNormal'
Set-Location -LiteralPath $PSScriptRoot
if (Test-Path -LiteralPath '../../renders/pack.json') {
    node manifest.cjs
    if ($LASTEXITCODE) { throw 'Could not refresh sprite coordinates' }
} elseif (-not (Test-Path -LiteralPath './manifest.txt')) {
    throw 'Missing sprite coordinates. Restore manifest.txt or pack the rendered machines.'
}
Add-Type -Path "$PSScriptRoot/SpriteLoop.cs" -ReferencedAssemblies System.Drawing
[SpriteLoop]::Run($PSScriptRoot,$Scene,$Frames)
