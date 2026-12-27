# From a fresh copy of the repository, after exporting the nine Blender districts,
# running `node tools/fetch_pbr.mjs`, and generating Unreal/Assets/Meshes/*.glb.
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
function Invoke-AeralisJob([string]$ScriptName, [switch]$AllowRender) {
    $job = Join-Path $PSScriptRoot $ScriptName
    if ($AllowRender) {
        & $editor $project -run=pythonscript "-script=$job" -unattended -nop4 -AllowCommandletRendering -nosplash -nosound -stdout
    } else {
        & $editor $project -run=pythonscript "-script=$job" -unattended -nop4 -nullrhi -nosplash -nosound -NoShaderCompile -stdout
    }
    return $LASTEXITCODE
}
$build = Invoke-AeralisJob 'build_level.py' | Select-Object -Last 1
if ($build -ne 0) {
    if (!(Select-String -LiteralPath (Join-Path $PSScriptRoot 'build.log') -SimpleMatch 'COMPLETE')) { throw 'Level build failed. Check build.log.' }
    Write-Warning 'Import reported errors. Inspect Saved\Logs and the independent load check.'
}
$matExit = Invoke-AeralisJob 'finish_materials.py' -AllowRender | Select-Object -Last 1
if ($matExit -ne 0) {
    if (!(Select-String -LiteralPath (Join-Path $PSScriptRoot 'materials.log') -SimpleMatch 'COMPLETE_MATERIALS')) { throw 'See materials.log.' }
    Write-Warning 'finish_materials.py reported transient errors (e.g. PackageSaveHash). Check materials.log and check_level.py.'
}
$livExit = Invoke-AeralisJob 'setup_living_world.py' | Select-Object -Last 1
if ($livExit -ne 0) {
    if (!(Select-String -LiteralPath (Join-Path $PSScriptRoot 'living.log') -SimpleMatch 'COMPLETE_LIVING_WORLD')) { throw 'See living.log.' }
    Write-Warning 'setup_living_world.py reported transient errors. Check living.log and check_level.py.'
}
if ((Invoke-AeralisJob 'wing_materials.py' -AllowRender | Select-Object -Last 1) -ne 0) { throw 'See wings.log.' }
if ((Invoke-AeralisJob 'art_direction.py' | Select-Object -Last 1) -ne 0) { throw 'See light.log.' }
if ((Invoke-AeralisJob 'check_level.py' -AllowRender | Select-Object -Last 1) -ne 0) { throw 'See check.log.' }
Get-Content -LiteralPath (Join-Path $PSScriptRoot 'check.log')
