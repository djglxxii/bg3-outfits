@echo off
"%~dp0..\external\texconv.exe" %*
exit /b %errorlevel%
