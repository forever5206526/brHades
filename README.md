# HadePanda｜仙境傳說伺服器核心

**HadePanda** 以 [brHades](https://github.com/AoShinRO/brHades) 為唯一核心基底，並選擇性整合 [PandasWS/Pandas](https://github.com/PandasWS/Pandas) develop 的相容功能。

> 本儲存庫是 HadePanda 品牌的開發分支。為遵守授權及維持相容性，保留必要的上游來源、作者與版權資訊。

## 專案原則

- 保留 brHades 原有架構、行為、自訂程式碼及既有資料相容性。
- 移植 Pandas 功能前，必須先完成架構、相依性及相容性分析；禁止以 Pandas 整套覆蓋 brHades。
- 除非另有完整遷移方案，否則不得破壞封包格式、SQL 資料表結構、設定檔契約及外部 API。
- 使用者可見名稱、文件、Visual Studio 方案／專案顯示名稱、執行檔及專案自有識別名稱統一使用 **HadePanda**。
- 僅在上游來源註記、授權、相容 API、通訊協定、資料庫契約及第三方依賴等必要情況保留原識別名稱。

## 儲存庫

- 核心開發 Fork：[forever5206526/brHades](https://github.com/forever5206526/brHades)
- 上游來源：[AoShinRO/brHades](https://github.com/AoShinRO/brHades)
- Pandas 功能參考：[PandasWS/Pandas develop](https://github.com/PandasWS/Pandas/tree/develop)
- 正式專案進度：[forever5206526/HadePanda](https://github.com/forever5206526/HadePanda)

## 建置與驗證

正式建置環境以 Visual Studio 為準。未實際執行並取得建置紀錄的項目，不得標示為通過。

### 本機實際建置紀錄（2026-12-01）

| Visual Studio 版本 | 組態 | 專案成功 | 失敗 | 略過 | 結果 |
|---|---|---:|---:|---:|---|
| Visual Studio 2026 Community | Release\|x64 | 11 | 0 | 0 | 通過 |
| Visual Studio 2026 Community | Debug\|x64 | 11 | 0 | 0 | 通過 |

- 兩組完整重建均實際執行 11 個專案，包含第三方靜態函式庫、登入／角色／地圖／網頁伺服器及 mapcache。
- 兩組建置的 C++ 編譯錯誤、連結錯誤、C4819 編碼警告及建置警告均為 0。
- 根本原因：Windows 目前字碼頁 950 無法正確解讀專案中的 UTF-8 原始碼，造成中文附近的字串界線與跳脫字元被錯誤解析。新增根目錄 Directory.Build.targets，統一為所有 C++ 編譯項目加入 /utf-8。
- Windows 主控台 UTF-8 字碼頁改用數值 65001，避免 winapi.hpp 的 NONLS 巨集使 CP_UTF8 常數無法識別。
- 修正登入主控台 logincnslif.cpp 中重複跳脫的字元，恢復正確的換行、定位、空字元及引號格式。
- 本機完整建置紀錄：VS2026-Release-x64-final.log、VS2026-Debug-x64-final.log。原始紀錄檔保留於本機；本 README 保存驗證結果。
- 此電腦目前只確認安裝 Visual Studio 2026 Community；Visual Studio 2019 與 2022 未在此電腦安裝或驗證，不列為通過。

## 文件語言規範

專案自行維護的說明文件、操作指引、設定說明及使用者介面文字，以**繁體中文（臺灣用語）**為唯一自然語言。程式碼、指令、設定鍵、資料庫欄位、封包欄位、API 符號、第三方授權原文及必要上游識別名稱維持原樣，不得翻譯或刪除而造成相容性問題。

## 授權

本專案保留上游授權及著作權聲明。請參閱儲存庫中的 LICENSE 與 [brHades 上游專案](https://github.com/AoShinRO/brHades)。

## 文件中文化進度

- doc/script_commands.txt：再修正說明段落中的延遲 1／2、X／Y 範圍、觸發範圍及精靈圖 ID 等英文參數稱呼；主要自然語言說明與參數佔位名稱已完成本輪中文化，保留真正的程式識別碼、事件標籤、常數及可執行範例，進入語法複核。
- doc/atcommands.txt：本輪再補翻字型類型、外觀 ID、HP／SP 數值及增加／減少時間等佔位名稱；管理指令參數佔位翻譯批次已完成，仍需全檔語言與語法複核。
- 文件盤點結果：已檢查 doc/ 目錄中的文字參考文件；目前抽查及掃描未發現成段未翻譯的英文／葡萄牙文說明，剩餘英文主要為程式識別碼、常數、事件標籤、協定欄位、官方名稱、網址及範例輸出。
- 中文化完成標準：保留可執行指令語法、識別碼、設定鍵及範例；完成逐段語意與語法複核後，才標示整份文件完成。

## Git 提交訊息語言規範

所有後續 Git 提交訊息（Commit message）一律使用繁體中文（臺灣用語），包含標題與內文；不得再使用英文提交標題或英文描述。提交標題應簡潔說明實際變更，例如「修正 Visual Studio UTF-8 編譯設定」或「更新繁體中文化進度」。必要的程式識別碼、檔名、API 名稱可保留原文，但提交訊息的敘述文字必須是繁體中文。此規範適用於核心 Fork 與正式進度紀錄庫的所有後續提交。


## 伺服器啟動與執行驗證（2026-12-01）

- 已執行 `runserver.bat status`，確認登入、角色、網頁及地圖伺服器當時均未執行；未在資料庫尚未確認前啟動自動重啟模式，避免產生持續重啟的錯誤程序。
- 已分別執行登入、角色、地圖伺服器的 `--run-once` 啟動檢查，並檢查網頁伺服器啟動流程。四個伺服器均能載入各自主要設定檔，但在 SQL 初始化階段遇到相同錯誤：`Unknown database 'ragnarok'`。
- 本機 MySQL 服務正在執行，專案設定中的主資料庫、記錄資料庫及 IP 封鎖資料庫名稱均為 `ragnarok`。目前資料庫尚未建立或尚未授權給專案帳號，因此伺服器無法完成初始化。
- `sql-files/main.sql`、`sql-files/logs.sql` 與 `sql-files/web.sql` 是資料表結構／資料匯入檔，不會自行建立 `ragnarok` 資料庫。必須先由具備資料庫管理權限的帳號建立資料庫，再依專案 SQL 說明匯入結構。
- 本輪僅執行唯讀檢查，沒有建立、刪除、覆蓋或修改任何 MySQL 資料；也沒有把伺服器標記為成功啟動。
- 待資料庫完成初始化後，才能繼續驗證四個伺服器的完整啟動、跨伺服器連線、NPC 腳本載入及腳本執行結果。
