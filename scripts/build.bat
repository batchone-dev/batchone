@echo off
chcp 65001 >nul
rem Сборка сайта в site\public
setlocal
cd /d "%~dp0.."
if not exist "tools\hugo.exe" (
  echo Не найден tools\hugo.exe. Скачай Hugo extended и положи в tools\.
  exit /b 1
)
tools\hugo.exe --source site --minify --cleanDestinationDir %*
