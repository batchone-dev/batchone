@echo off
rem Отдаёт root-пароль VPS для ssh.exe. Пароль читается из соседнего проекта VPN.
type "%~dp0..\..\VPN\secret\vps-root-pass.new"
