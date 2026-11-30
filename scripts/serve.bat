@echo off
chcp 65001 >nul
rem Локальный dev-сервер: http://localhost:1313
setlocal
cd /d "%~dp0.."
tools\hugo.exe server --source site -D --bind 127.0.0.1 --port 1313
