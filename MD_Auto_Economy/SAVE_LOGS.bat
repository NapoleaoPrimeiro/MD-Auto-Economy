@echo off
rem Auto Economy for Millennium Dawn: keeps the record of your games in the folder MD_Auto_Economy_Logs
rem It only reads the two log files of the game and writes into that folder. Nothing is sent anywhere.
title Auto Economy - logs
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0save_logs.ps1"
pause
