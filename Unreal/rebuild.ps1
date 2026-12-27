# From a fresh copy of the repository, after exporting the eight Blender districts.
param([string]$EngineRoot = "D:\Epic\UE_5.9")
$ErrorActionPreference = 'Stop'
$project = Join-Path $PSScriptRoot 'Aeralis\Aeralis.uproject'
$editor = Join-Path $EngineRoot 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
$inputConfig = Join-Path $PSScriptRoot 'Aeralis\Config\DefaultInput.ini'
$level = Join-Path $PSScriptRoot 'Aeralis\Content\Maps\AeralisValley.umap'
$scene = Join-Path $PSScriptRoot '..\Blender\UE5_Cities\manifest.json'
if (!(Test-Path -LiteralPath $scene)) { throw 'First export Aeralis_Cities.blend with Blender/export.py.' }
if (Test-Path -LiteralPath $level) { throw 'This project already contains a level. Use a clean copy to rebuild.' }
if (!(Test-Path -LiteralPath $inputConfig)) {
    Copy-Item -LiteralPath (Join-Path $EngineRoot 'Templates\TP_BlankBP\Config\DefaultInput.ini') -Destination $inputConfig
}
function Invoke-AeralisJob([string]$ScriptName) {
    $job = Join-Path $PSScriptRoot $ScriptName
    & $editor $project -run=pythonscript "-script=$job" -unattended -nop4 -nullrhi -nosplash -nosound -NoShaderCompile -stdout
    return $LASTEXITCODE
}
$build = Invoke-AeralisJob 'build_level.py' | Select-Object -Last 1
if ($build -ne 0) {
    if (!(Select-String -LiteralPath (Join-Path $PSScriptRoot 'build.log') -SimpleMatch 'COMPLETE')) { throw 'Level build failed. Check build.log.' }
    Write-Warning 'Import reported errors. Inspect Saved\Logs and the independent load check.'
}
if ((Invoke-AeralisJob 'finish_materials.py' | Select-Object -Last 1) -ne 0) { throw 'See materials.log.' }
if ((Invoke-AeralisJob 'check_level.py' | Select-Object -Last 1) -ne 0) { throw 'See check.log.' }
Get-Content -LiteralPath (Join-Path $PSScriptRoot 'check.log')
