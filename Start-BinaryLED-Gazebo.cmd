@echo off
cd /d "%~dp0"
start "BinaryLED AI - Gazebo" ".venv-voice\Scripts\pythonw.exe" "voice\demo.py" --gazebo
