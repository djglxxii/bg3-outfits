@echo off
setlocal
set "BLENDER_USER_CONFIG=%~dp0..\external\blender-config"
set "BLENDER_USER_SCRIPTS=%~dp0..\external\blender-scripts"
set "BLENDER_USER_DATAFILES=%~dp0..\external\blender-datafiles"
"%~dp0..\external\blender-4.5.14-windows-x64\blender.exe" %*
exit /b %errorlevel%
