@echo off
setlocal
set "UE=%UE_59_ROOT%"
if not defined UE set "UE=D:\Epic\UE_5.9"
if not exist "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" set "UE=%ProgramFiles%\Epic Games\UE_5.9"
if not exist "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" (
  echo Set UE_59_ROOT to your UE 5.9 installation or open Aeralis.uproject and press Play.
  pause
  exit /b 1
)
set "VIEW="
if /I "%~1"=="canopy" set "VIEW=-ExecCmds=BugItGo 0 36800 3340 30 -90 0"
if /I "%~1"=="street" set "VIEW=-ExecCmds=BugItGo 0 14810 4490 0 -9 0"
if /I "%~1"=="dragon" set "VIEW=-ExecCmds=BugItGo 3950 38700 15510 -6 -84 0"
start "Aeralis" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Aeralis.uproject" -game -windowed -ResX=1440 -ResY=810 -nosplash "%VIEW%"
