@echo off
cd /d "%~dp0"
start "" http://localhost:8081/turntable/
python -m http.server 8081 --bind 127.0.0.1
