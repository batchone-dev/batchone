@echo off
chcp 65001 >nul
rem Туннель к превью на VPS: http://localhost:8080
rem Сервер слушает только 127.0.0.1:8080, снаружи порт закрыт.
setlocal
cd /d "%~dp0.."

set "VPS_IP="
for /f "tokens=2" %%i in ('findstr /b /c:"IP:" "..\VPN\secret\vps-koara.txt"') do set "VPS_IP=%%i"
if not defined VPS_IP (
  echo Не нашёл IP в ..\VPN\secret\vps-koara.txt
  pause
  exit /b 1
)

set "SSH_ASKPASS=%~dp0askpass.bat"
set "SSH_ASKPASS_REQUIRE=force"
set "DISPLAY=:0"

echo Открываю туннель к %VPS_IP% ...
start "" cmd /c "%SystemRoot%\System32\timeout.exe /t 4 >nul & explorer http://localhost:8080/"
ssh -N -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=..\VPN\secret\known_hosts -o ExitOnForwardFailure=yes -o ConnectTimeout=25 -L 8080:127.0.0.1:8080 root@%VPS_IP%
echo Туннель закрыт.
