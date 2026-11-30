@echo off
chcp 65001 >nul
rem Собрать сайт и выложить в превью на VPS (localhost:8080)
setlocal
cd /d "%~dp0.."

if not exist "tools\hugo.exe" (
  echo Не найден tools\hugo.exe
  exit /b 1
)

tools\hugo.exe --source site --minify --cleanDestinationDir || exit /b 1

if not exist "temp" mkdir temp
tar -czf temp\blog-public.tar.gz -C site\public .

set "VPS_IP="
for /f "tokens=2" %%i in ('findstr /b /c:"IP:" "..\VPN\secret\vps-koara.txt"') do set "VPS_IP=%%i"
if not defined VPS_IP (
  echo Не нашёл IP
  exit /b 1
)

set "SSH_ASKPASS=%~dp0askpass.bat"
set "SSH_ASKPASS_REQUIRE=force"
set "DISPLAY=:0"

scp -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=..\VPN\secret\known_hosts -o ConnectTimeout=25 temp\blog-public.tar.gz root@%VPS_IP%:/root/blog-public.tar.gz || exit /b 1
ssh -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=..\VPN\secret\known_hosts -o ConnectTimeout=25 root@%VPS_IP% "rm -rf /root/blog/public/* && tar --warning=no-timestamp -xzf /root/blog-public.tar.gz -C /root/blog/public && systemctl restart blog-preview.service && sleep 1 && curl -s -o /dev/null -w 'preview HTTP %%{http_code}\n' http://127.0.0.1:8080/" || exit /b 1

echo Готово. Запусти scripts\preview.bat и открой http://localhost:8080/
