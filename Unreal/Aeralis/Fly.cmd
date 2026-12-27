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
start "Aeralis" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%~dp0Aeralis.uproject" -game -windowed -ResX=1440 -ResY=810 -nosplash
