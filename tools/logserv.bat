@ECHO OFF
chcp 65001 >nul
if not "%HADEPANDA_NPC_TRANSLATION_READY%"=="1" call "%~dp0npc_translation\prepare.bat"
CALL serv.bat login-server.exe 登入伺服器 %*
