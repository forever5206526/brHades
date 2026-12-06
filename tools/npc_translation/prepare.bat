@echo off
if "%HADEPANDA_NPC_TRANSLATION_READY%"=="1" exit /b 0
set "HADEPANDA_NPC_TRANSLATION_READY=1"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "REPO_ROOT=%~dp0..\.."
pushd "%REPO_ROOT%"
where py >nul 2>nul
if errorlevel 1 (
    echo [HadePanda NPC Translation] Python launcher not found; continue with existing cache.
    popd
    exit /b 0
)
set "TRANSLATION_LOG=%TEMP%\HadePanda_NPC_Translation.log"
set "TRANSLATION_ERROR_LOG=%TEMP%\HadePanda_NPC_Translation_error.log"
echo [HadePanda NPC Translation] Background translation started; server startup will not wait.
echo [HadePanda NPC Translation] Progress: %TRANSLATION_LOG%
echo [HadePanda NPC Translation] Errors: %TRANSLATION_ERROR_LOG%
powershell -NoProfile -Command "Start-Process -FilePath 'py' -ArgumentList '-3 -u -X utf8 -m tools.npc_translation.main --startup' -WorkingDirectory '%REPO_ROOT%' -WindowStyle Hidden -RedirectStandardOutput '%TRANSLATION_LOG%' -RedirectStandardError '%TRANSLATION_ERROR_LOG%'"
if errorlevel 1 echo [HadePanda NPC Translation] Failed to start background process.
popd
exit /b 0
