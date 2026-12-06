@echo off
setlocal
if "%HADEPANDA_NPC_TRANSLATION_READY%"=="1" exit /b 0
set "HADEPANDA_NPC_TRANSLATION_READY=1"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
set "REPO_ROOT=%~dp0..\.."
pushd "%REPO_ROOT%"
where py >nul 2>nul
if errorlevel 1 (
    echo [HadePanda NPC 翻譯] 找不到 Python Launcher，略過自動翻譯，使用現有快取。
    popd
    endlocal & set "HADEPANDA_NPC_TRANSLATION_READY=1"
    exit /b 0
)
echo.
echo ============================================================
echo   HadePanda NPC 繁體中文自動檢查與翻譯
echo   目標：zh-TW ^| 免費 Google GTX ^| 僅掃描 npc 資料夾
echo   翻譯完成或服務暫停後，才會繼續啟動四個伺服器。
echo ============================================================
echo.
py -3 -u -X utf8 -m tools.npc_translation.main --startup
set "TRANSLATION_EXIT=%ERRORLEVEL%"
if not "%TRANSLATION_EXIT%"=="0" echo [HadePanda NPC 翻譯] 程序結束代碼：%TRANSLATION_EXIT%，將保留進度並繼續啟動。
echo.
echo [HadePanda NPC 翻譯] 啟動前檢查結束，準備啟動伺服器。
popd
endlocal & set "HADEPANDA_NPC_TRANSLATION_READY=1"
exit /b 0
