@ECHO OFF
chcp 65001 >nul
IF "%1"=="" GOTO DIRECT
IF "%2"=="" GOTO DIRECT
IF NOT EXIST "%1" GOTO NOTFOUND

IF "%3"=="" ( set "restart_mode=on"
) else set "restart_mode=%~3"
ECHO 重新啟動模式：%restart_mode%
GOTO START_RA

REM == RESTART_9X 與 RESTART_NT 的運作方式 =========================
REM Windows 9x 的標籤名稱只有前 8 個字元有效，並會呼叫第一個符合的
REM RESTART_(9X) 標籤。Windows NT 則會呼叫名稱完全相符的 RESTART_NT。
REM 必須區分 9X 與 NT，因為這些系統的 CHOICE 語法不同，部分系統也沒有此指令。
REM ================================================================

REM Windows 95、98、ME
:RESTART_9X
REM 在 PING 中使用舊式 Ctrl+C 無法停止批次檔，只會停止 PING。
CHOICE /C:rc /N /T:R,15 正在 15 秒後重新啟動，按 C 取消。
IF NOT ERRORLEVEL 2 GOTO START_RA
GOTO END

REM Windows 2000、XP、Vista、7
:RESTART_NT
REM Windows 2000 與 XP 沒有 CHOICE；在 PING 執行期間按 Ctrl+C 時，
REM 系統會詢問是否要中止批次檔。
IF "%1"=="mapcache.exe" GOTO END
if "%restart_mode%" == "off" GOTO END
ECHO 正在 15 秒後重新啟動，按 Ctrl+C 取消。
PING -n 15 127.0.0.1 > NUL

:START_RA
%1
ECHO.
REM 傳回值 1 代表 EXIT_FAILURE
IF ERRORLEVEL 1 GOTO EXIT1
REM 傳回值不是 0，代表程序發生異常
IF NOT ERRORLEVEL 0 GOTO CRASHED
REM 傳回值 0 代表 EXIT_SUCCESS
ECHO %2 已正常結束。
GOTO RESTART_NT

:EXIT1
ECHO %2 已異常終止。
GOTO RESTART_NT

:CRASHED
ECHO %2 發生錯誤並已停止！
GOTO RESTART_NT

:DIRECT
ECHO 請勿直接執行此檔案。本檔案由 logserv.bat、charserv.bat、mapserv.bat、
ECHO webserv.bat 及其對應的伺服器啟動器呼叫。
GOTO END

:NOTFOUND
ECHO 找不到執行檔：%1。請確認已成功編譯 %2。
GOTO END

:END
PAUSE
