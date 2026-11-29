@echo off
title LiveKit Server (Online Classroom)
cd /d "%~dp0livekit"
echo Starting LiveKit Server in Development Mode on port 7880...
livekit-server.exe --dev
pause
