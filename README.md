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

## NPC 繁體中文翻譯系統重製（2026-12-04）

### 已定案架構

- 舊翻譯程序全部退役，重製為單一 Python NPC 預翻譯系統；唯一目標語言為 zh-TW。
- 僅使用免費 Google gtx 端點，不使用 Google Cloud Translation API、付費服務或 API Key。
- Python 負責掃描、靜態 mes/menu 解析、批次翻譯、快取、進度檢查點、失敗重試及中斷續翻。
- ChatGPT 由對話端負責啟動／監控 Python 工作、分析錯誤及檢查可疑翻譯；不假設一般 ChatGPT 訂閱提供可供 Python 免費呼叫的 API，也不把 ChatGPT 對話當成逐句翻譯服務。
- C++ 遊戲執行期間只讀取本機 zh-TW 快取；快取未命中時顯示原文，不呼叫網路翻譯。
- tools/runserver.bat 與 tools/mapserv.bat 已接入 tools/npc_translation/prepare.bat，在啟動地圖伺服器前執行預翻譯。翻譯服務故障時保留進度並允許以原文啟動。

### 新 Python 模組

- tools/npc_translation/main.py：主程序、工作佇列、程序鎖、批次排程及續翻。
- parser.py：解析靜態 mes/menu；menu 快取鍵依照 C++ buildin_menu 實際組合方式，以冒號串接選項；含動態運算式的選單不建立錯誤快取鍵。
- scanner.py：只掃描 npc/，辨識 UTF-8、UTF-8 BOM 及常見舊式來源字碼頁。
- google_gtx.py：免費 gtx 批次請求、格式保護、逾時、重試及冷卻。
- cache.py：沿用 map.cpp 的跳脫格式，寫入 db/translated/database_zh-TW.lua。
- progress.py：原子化保存進度；已完成內容以正式快取為準，重新執行會跳過已存在項目。
- validator.py：檢查顏色碼、標籤、變數、換行、選單分隔符號及 Windows 系統字碼頁可表示性。
- config.json：固定 zh-TW、免費 gtx、批次字數、請求間隔及重試設定；requirements.txt 僅需 requests。

### C++ 整合與編碼

- 移除舊執行期翻譯工作佇列、Python 子程序呼叫、玩家個別翻譯狀態、執行期快取寫入及葡萄牙文 pt 翻譯分支。
- clif_scriptmes()、clif_scriptmenu() 改為只查詢本機快取；未命中立即使用原文。
- map_get_translate() 依序嘗試系統字碼頁及 CP950／CP949／CP932／CP936／CP1252，讓舊編碼 NPC 腳本的來源文字可對應 Python 產生的 UTF-8 快取鍵。
- npc/events/christmas_2008.txt 原檔含 UTF-8 BOM 與混合 UTF-8／CP950 行，導致整份檔案無法嚴格解碼。已逐行辨識、統一為有效 UTF-8 BOM，並確認所有內容可往返轉成目前 Windows CP950；原始位元組副本已保存於重製備份。
- 目前掃描未發現 UTF-16 BOM NPC 檔案；C++ NPC 載入端尚未加入 UTF-16 檔案轉換，因此若日後出現此類檔案，必須先處理執行期編碼相容性，不能只靠 Python 掃描。

### 舊程序、快取及備份清理

- 已移除舊版 tools/translator.py、tools/pretranslate_npc.py、tools/free_google_translate.py、tools/requirements-translation.txt，以及根目錄舊版 tradutornpc.py；舊版檔案已歸檔，不再由正式系統使用。
- 舊語言快取、舊 zh-TW 試驗快取、舊進度檔及 db/translated/pt/ 已移出作用中資料夾；目前只保留 database_zh-TW.lua 與 pretranslate_state_zh-TW.json。
- 專案內舊備份、測試備份、桌面 HadePanda SQL 備份及 %TEMP% HadePanda 暫存資料，已先複製並逐檔 SHA-256 驗證，再移出原位置。
- 歸檔共 1,488 個檔案，約 232.98 MB；清理清單與雜湊清單位於桌面 HadePanda_pre_rebuild_backup_20261204_194258/legacy_archives/。帳密及 SQL 共用設定備份保留於獨立保護資料夾，未讀取或輸出其內容。
- 發現一組內容完全相同的舊備份資料夾，已記錄重複關係，只保留一份實際內容。
- 清理前完整快照（Git 差異、未追蹤檔案及原始 NPC 編碼備份）位於桌面 HadePanda_pre_rebuild_backup_20261204_194258。根目錄 23 個舊備份／建置紀錄／測試物件檔，加上 tradutornpc.py 與 mapcache.pdb，均已先備份並逐檔 SHA-256 驗證後移出；清單位於 legacy_archives/root-leftovers/archive_manifest.csv。
- 已清除可重建的 Visual Studio .vs 快取（約 880.6 MB）及 Python __pycache__；正式執行檔、DLL、設定、資料庫、NPC 腳本與新翻譯系統均保留。build-validation/ 仍保留作為歷史驗證紀錄及可追溯備份，尚未刪除。

### 實際測試紀錄

- Python compileall 通過。
- Python 單元測試 19 項通過，涵蓋 mes/menu 靜態解析、動態選項略過、選單冒號組合、跳脫字元、快取跳脫格式、保護標記及 CP949／UTF-8 BOM 讀取。
- 免費 Google gtx 批次測試成功；測試文字包含顏色碼與 %s 佔位符，翻譯後保留原格式。
- 整合測試使用獨立 NPC 範例檔：4 段 mes、1 組 menu，產生 5 筆快取、6 個文字片段，失敗 0 筆；選單冒號、顏色碼、%0.2f、{player}、$(.@name$) 及 %1$s 佔位符均保持不變。測試資料已與正式快取隔離。
- 完整 NPC 掃描：1,173 個檔案、mes/menu 246,608 次、不重複靜態對話／選單 195,028 組、待翻譯快取單位 171,499 組、待翻譯文字片段 171,827 組、略過片段 23,549 組；無法讀取及目前不相容編碼檔案均為 0。混合中文／英文的台詞也會納入翻譯，避免只因含有中文字就漏掉未翻譯的英文片段。
- VS2026 Community x64 map-server Debug 與 Release 均已實際編譯及連結成功。首次 Debug 連結因舊 common.lib／ryml.lib 為 Release 執行階段而失敗；以相同 Debug 組態重建兩個相依函式庫後通過。Debug 曾出現既有連結器警告 LNK4075／LNK4098，未將其誤報為零警告。
- 建置紀錄：build-validation/vs2026/npc-translation-rebuild/Debug/ 與 Release/。

### 尚未完成

- 尚未執行 171,499 組 NPC 快取單位的完整翻譯；目前正式快取為新建空快取，僅以獨立測試資料驗證流程。
- 尚未實際啟動 map-server 驗證 C++ 載入正式快取，也尚未進行遊戲內 NPC 對話／選單測試。
- 建置規劃已依最新決策調整：只使用 Visual Studio 2026 Community x64；VS2019／VS2022 不需要安裝或測試。PRE／RE 由 src/config/renewal.hpp 的 PRERE 巨集切換，測試使用專案外獨立歸檔。
- 尚未提交或推送 Git。
- 未停止、重啟或變更任何正式伺服器程序。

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
- 目前電腦已確認安裝 Visual Studio 2026 Community 與 Build Tools；專案僅以 VS2026 作為唯一建置環境，舊版 Visual Studio 不列入需求。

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


## 共用 SQL 連線設定（2026-12-01）

- 共用 MySQL 設定包含 sql_db_ip、sql_db_port、sql_db_id、sql_db_pw、sql_db_db；字元集自動偵測，不需手動設定。
- 已移除同一設定檔內各伺服器重複的資料庫 IP、連接埠與字元編碼欄位；保留 login_case_sensitive、log_login_db 等服務專屬選項及 SQL 資料表名稱。
- 登入伺服器的帳號資料庫、IP 封鎖及登入記錄連線，角色伺服器、地圖伺服器及地圖記錄連線，以及 Web 伺服器的資料庫連線，均使用共用 IP／連接埠；各資料庫連線依所選資料庫的預設字元集自動設定。
- 已修正登入帳號資料庫的屬性名稱，確保共用帳號、密碼、資料庫名稱及連線參數會套用至帳號資料庫引擎。
- 已以 Visual Studio 2026 Community 的 HadePanda.sln 執行 Release|x64 完整重建；MSBuild 結束代碼為 0，錯誤 0、警告 0，登入、角色、地圖、Web 伺服器及 mapcache 等目標均成功產生。完整紀錄：VS2026-Release-x64-shared-sql-connection.log。
- 管理者已在本機填入共用 MySQL 帳密及資料庫名稱；已使用設定值成功連線 MySQL 5.5.62，密碼未輸出至終端紀錄或文件。SQL 初始化結果詳見下方「SQL 資料庫初始化與匯入紀錄」。
- 本次修改尚未提交 Git。

## 伺服器啟動與執行驗證（2026-12-01）

- 先前資料庫尚未建立時，四個伺服器曾因 `Unknown database 'ragnarok'` 無法完成 SQL 初始化；此狀態已由本次資料庫建立後的初始化作業取代。
- 2026-12-01 已確認 MySQL 5.5.62 可透過共用設定成功連線，並完成 `ragnarok` 的主要資料表、Web 資料表、記錄資料表及輪盤預設資料匯入。
- SQL 匯入後已完成四個伺服器的初始化測試；後續於 2026-12-01 完成專用跨伺服器帳號設定，並正式啟動四項服務。最新運行狀態以本文末段「跨伺服器帳密修正與四伺服器啟動紀錄」為準。

## SQL 資料庫初始化與匯入紀錄（2026-12-01）

- MySQL 連線測試成功：MySQL 5.5.62，使用 `127.0.0.1:3306` 與 `conf/inter_athena.conf` 的共用帳密，目標資料庫為 `ragnarok`。密碼不寫入文件、命令列參數或匯入紀錄。
- 匯入前先備份既有 `ragnarok`：`C:\Users\boss-Love\Desktop\HadePanda_SQL備份_20261201_225412\ragnarok.sql`，檔案大小 55,138 bytes；備份命令退出碼為 0。
- 已匯入 `main.sql` 的資料表結構、`web.sql`、`logs.sql` 及 `roulette_default_data.sql`。由於 `main.sql` 內 13 筆範例資料 INSERT 與現有主鍵衝突，改以只匯入結構的暫存副本執行，保留現有 clan、clan_alliance、login 資料；輪盤表原本為空，已匯入 42 筆預設資料。
- MySQL 5.5.62 不接受 `DATETIME DEFAULT CURRENT_TIMESTAMP`；已將 `sql-files/hadepanda_full_install.sql` 的 `party_bookings.created` 欄位改為相容的 `TIMESTAMP DEFAULT CURRENT_TIMESTAMP`，並以相同定義完成匯入。
- 匯入後 `ragnarok` 共 71 張資料表；目前整合初始化 SQL 定義的 71 張資料表均已存在，缺漏 0 張、額外 0 張；`macro_user_report` 已包含在這 71 張定義內。
- 匯入後資料檢查：`db_roulette` 42 筆、`clan` 4 筆、`clan_alliance` 8 筆、`login` 1 筆。未執行範例資料覆寫。
- `16541362` 受保護資料庫仍有 68 張資料表；本次未對該資料庫執行寫入、刪除或結構變更。
- `use_sql_db` 目前為 `no`，因此依設定未匯入 item／mob／mob-skill SQL 資料檔；這些檔案屬於 SQL 資料庫模式才需要的遊戲資料表。
- `logs.sql` 依目前單一共用 `sql_db_db` 設定匯入 `ragnarok`；若未來要將記錄資料庫獨立，需另外設計並恢復獨立的 log DB 設定。
- SQL 匯入與初次啟動檢查當時尚未提交 Git；其後已完成跨伺服器帳密修正並重新啟動四項服務，最新狀態以本文末段紀錄為準。

## SQL 匯入後伺服器啟動測試（2026-12-01）

- Login：`login-server.exe --run-once` 退出碼 0；成功載入登入設定、建立 IP 封鎖資料庫連線，並就緒監聽連接埠 6900。
- Character：`char-server.exe --run-once` 退出碼 0；成功載入角色設定，資料庫完整性檢查成功，並就緒監聽連接埠 6121。
- Web：`web-server.exe --run-once` 成功載入設定並連線登入、角色、地圖及 Web 四個資料庫，確認資料庫連線成功並就緒監聽連接埠 8888；此程式未依 `--run-once` 自動結束，已在測試後由 `runserver.bat stop` 停止。
- Map：`map-server.exe --run-once` 退出碼 0；成功連線地圖資料庫及 `ragnarok` 日誌資料庫，載入 1,218 張地圖、26,366 個 NPC，執行 3,634 個 NPC 的 `OnInit`，並就緒監聽連接埠 5121。
- 初次一次性測試結束時，四項服務均已停止；其後已於本日另行啟動四項服務，目前狀態以本文末段紀錄為準。
- 當時的歷史警告：Character 與 Map 曾使用預設跨伺服器帳密 s1/p1，且 Map 自動偵測到 192.168.50.38；跨伺服器帳密已於本日修正，詳見本文末段。Map IP 綁定與公網部署仍待確認。
- 啟動輸出仍有葡萄牙文訊息，尚未完成終端訊息全面繁體中文化；此項不可標記完成。
- 本次只驗證伺服器初始化、資料庫連線及載入流程，不代表客戶端登入、建立角色、進入地圖及實際遊戲功能已驗證。
## 跨伺服器帳密修正與四伺服器啟動紀錄（2026-12-01）

- 已建立專用伺服器帳號 hade_inter，資料庫 login 確認帳號類型為 S；Character 與 Map 設定均改用此帳號。
- 已為兩份設定產生並同步新的隨機密碼；已在記憶體中比對兩份設定一致，未將密碼輸出至終端、README、命令列或 Git。
- 已輪替舊 s1 伺服器帳號密碼。資料庫驗證結果確認 s1 與 hade_inter 均不再使用預設明文密碼 p1；未輸出或記錄任何密碼值。
- 已確認備份目錄 備份_帳密_20261201_231129 存在，內含修改前的 char_athena.conf、map_athena.conf 與 README.md。
- 已執行 runserver.bat start 啟動 Login、Character、Web、Map 四項服務；隨後 runserver.bat status 確認四項服務均正在執行。
- 作業系統程序驗證：login-server.exe PID 12504、char-server.exe PID 7404、web-server.exe PID 4300、map-server.exe PID 9392 均存在。
- TCP 監聽驗證：Login 6900、Character 6121、Web 8888、Map 5121 均已監聽；目前監聽位址均為 0.0.0.0，代表所有本機網路介面皆可接收連線。對外開放前仍須確認 Windows 防火牆、路由器連接埠轉送及伺服器公開 IP／網域設定。
- 本次已驗證四個程序存活及四個服務連接埠監聽；尚未完成外部客戶端登入、建立角色、進入地圖及實際遊戲流程測試。
- Map 曾自動偵測內網位址 192.168.50.38；尚未確認外部網路架構，因此目前不宣稱已完成公網連線設定。
- 伺服器啟動終端仍有部分非繁體中文訊息，尚未完成全面中文化。
- 本次 README 更新尚未提交 Git；未執行 Commit 或 Push。
## 本機網路與防火牆檢查（2026-12-01）

- 已在伺服器主機本機以 TCP 方式測試 127.0.0.1 的四個服務連接埠；6900、6121、8888、5121 均可成功連線。
- 目前唯一可見的 IPv4 網路介面為 192.168.50.38/24；Windows 網路類型目前為 Public（公用網路）。
- Windows Defender 防火牆的 Public 設定檔已啟用；檢查 ActiveStore 後，未找到明確允許 Login、Character、Web、Map 四個連接埠的入站規則。
- 因目前網路設定檔為 Public，且尚未確認伺服器預定提供區域網路或公網服務，本次沒有擅自建立入站允許規則、變更防火牆設定、修改路由器或設定未知的公開 IP／網域。
- 四項服務目前僅完成主機本機 TCP 連線驗證；其他電腦／外部網路客戶端能否連線尚未測試。對外服務前必須先確定網路範圍，再採最小必要連接埠及來源 IP 範圍設定防火牆。
## 公網連線設定進度（2026-12-01）

- 管理者指定伺服器需供外網玩家透過公網 IPv4 或網域連線。
- 已從伺服器主機取得目前公網 IPv4，並設定 Character 客戶端公告 IP 與 Map 客戶端公告 IP；實際位址不寫入公開 README。
- Character 連線 Login、Map 連線 Character 的內部伺服器通訊位址已明確設定為 127.0.0.1；同時新增 192.168.50.0/24 區網子網對應，讓區網客戶端可使用主機內網位址。
- 公網設定已備份至本機資料夾「備份_公網連線_20261201_232708」；其中包含修改前的 Character、Map、Subnet、Web 設定及 README。
- 已重新啟動 Login、Character、Web、Map 四項服務載入新設定；四項服務狀態均確認正在執行。
- 路由器預設閘道為 192.168.50.1，HTTP 管理介面可連線；尚未登入路由器或設定 NAT／連接埠轉送。
- Windows 網路設定檔為 Public。一般權限建立防火牆規則遭拒；已透過 Windows 正常管理員授權提示提出建立四項 TCP 入站規則（6900、6121、5121、8888），目前等待主機端 UAC 核准，尚未確認規則建立成功。
- 目前四個服務仍可由伺服器本機連線；外網玩家尚不能視為可連線。完成防火牆及路由器轉送後，仍須由外部網路實測。
- 公網 IP 是否固定、路由器 WAN 位址是否與外部查得位址一致（排除 CGNAT／上游 NAT），尚待路由器 WAN 狀態確認。若 ISP 使用動態 IP，應設定 DDNS 並確保遊戲客戶端公告位址同步更新。

## 跨伺服器帳號 ID 修正與通訊驗證（2026-12-01）

- 追查先前 Character 無法連線 Login 的錯誤後，確認專用伺服器帳號 `hade_inter` 原本的 `account_id` 為 2000000，超出此核心伺服器帳號索引可用範圍；已將該筆帳號 ID 修正為 2，`s1` 保持 ID 1，未變更其他帳號。
- 修正前已使用 mysqldump 備份 `hade_inter` 單筆登入資料，備份位於本機資料夾 `備份_跨伺服器帳號ID_20261201`；檔案 `login_hade_inter_before.sql` 已確認存在。資料庫更新影響 1 筆，更新後查詢確認 ID 為 2、帳號類型為 S。
- 修正後重新啟動四項服務，`runserver.bat status` 確認 Login、Character、Web、Map 均在執行；目前程序 PID：Login 1412、Character 13392、Web 2916、Map 1924。
- 本機 TCP 測試四個服務連接埠均成功：6900、6121、5121、8888。
- 已額外確認兩條伺服器間 TCP 工作階段保持 Established：Character（PID 13392）連線 Login（127.0.0.1:6900），Map（PID 1924）連線 Character（127.0.0.1:6121）。依核心握手程式，認證失敗會關閉連線或終止 Map 程序；目前兩條連線持續建立且四個程序正常，因此跨伺服器登入連線已通過本次執行狀態驗證。
- 本次尚未取得啟動主控台的成功訊息全文，也未執行遊戲客戶端登入、建立角色及進入地圖測試；不將客戶端遊戲流程標記為通過。
- 尚未完成 Windows 防火牆入站規則、路由器 NAT 轉送及外部網路實測；公網連線仍未完成。
- 本次只更新 README 進度，未執行 Git Commit 或 Push。

## 公網連線後續檢查（2026-12-01）

- 再次確認 Login、Character、Web、Map 四項服務均持續執行；未修改已修正的跨伺服器帳號及設定。
- 重新向外部 IPv4 查詢服務核對目前出口位址；Character 與 Map 設定中的公告 IP 均與目前查得出口 IPv4 相符。此處不記錄實際 IP，以免公開伺服器位址。
- Windows 防火牆仍未找到 HadePanda 專用的四條入站允許規則；先前管理員授權結果檔不存在，故不能認定 UAC 授權已完成，也未嘗試繞過系統管理員權限。
- 路由器管理首頁可回應 HTTP 200，但目前僅取得通用 `httpd/2.0` 標頭，尚無法確認廠牌、型號或 WAN 狀態；未登入管理介面、未更改路由器設定，也未建立 NAT 轉送。
- 公網服務仍未開通。待完成 Windows 防火牆入站允許、路由器 WAN／NAT 核對及外部網路實測後，才能宣告外網可連線。
- 本次只更新 README，未執行 Git Commit 或 Push。

## 路由器與防火牆進一步確認（2026-12-01）

- 透過閘道器 MAC 前綴查詢到登記廠商為 ASUSTek；路由器登入頁 `/Main_Login.asp` 顯示 ASUS Login。此資訊可辨識 ASUS 品牌，但不能據此推定精確型號或韌體版本。
- 已重新送出 Windows 防火牆管理員授權要求，準備建立四條僅允許 TCP 6900、6121、5121、8888 的 Public 入站規則；目前尚未收到 UAC 核准後的結果檔，因此不視為已建立。
- ASUS 路由器管理頁可達，但需要管理員登入才能檢視 WAN 狀態與設定 NAT；尚未嘗試猜測帳密或更改路由器設定。
- 外網連線仍未完成；待 Windows UAC 核准及路由器管理員登入後繼續。

## 終端葡萄牙文訊息繁體中文化（2026-12-02）

- 已針對 ShowError、ShowWarning、ShowInfo、ShowStatus、ShowNotice、ShowDebug 及標準輸出呼叫掃描原始碼中的終端訊息。
- 完成角色資料載入／刪除、登入與跨伺服器連線、IP／網路介面、地圖伺服器、角色資料庫、GRF／地圖快取、道具／怪物／NPC 資料載入、商城／自動販售與收購、公會／氏族、隊伍、記憶體管理等訊息的繁體中文化。
- 翻譯時保留 C++ 函式、識別碼、設定檔名稱、格式化參數（例如 %d、%s、%u）及控制字元；未更動資料庫欄位、封包識別碼或腳本指令名稱。
- 已建立第二批修改前備份目錄 備份_終端葡萄牙文第二批_*，並保留先前的第一批備份。
- 以終端輸出函式為範圍，使用常見葡萄牙文詞彙進行複查，命中數為 0。此結果代表本次掃描範圍內未再找到符合詞彙的葡萄牙文終端訊息，不代表第三方函式庫或未納入掃描的動態訊息來源已全面驗證。
- 本次僅修改工作目錄，尚未執行 Visual Studio 建置或實際伺服器運行驗證；未建立 Git Commit，也未推送遠端。

## Visual Studio 2026 建置驗證（2026-12-02）

- 已使用本機安裝的 Visual Studio 2026 Community MSBuild，對 `HadePanda.sln` 執行完整方案重建（`/t:Rebuild`），不是僅建置單一專案。
- `Release|x64` 完整重建已結束，MSBuild 結束代碼 `0`；Login、Character、Map、Web 四個伺服器及 mapcache 均成功產生執行檔。
- `Debug|x64` 完整重建亦已結束，MSBuild 結束代碼 `0`；完整方案建置成功。
- 兩次建置記錄分別保存在本機暫存目錄 `HadePanda-VS2026-Release-x64-build.log` 與 `HadePanda-VS2026-Debug-x64-build.log`；對應結果檔保存各次結束代碼及完成時間。
- 建置環境固定為 Visual Studio 2026 x64；不再安排 VS2019／VS2022 相容性測試。
- 建置通過只代表目前原始碼可由上述組態編譯連結，不代表終端所有語系文字已完整覆蓋，也不代表伺服器實際運行及客戶端遊戲流程已驗證。
- 未執行 Git Commit 或 Push。


## Pandas 功能文件補齊與繁體中文化（2026-12-02）

- 上游來源：https://github.com/PandasWS/Pandas/tree/master/doc；已從 PandasWS/Pandas 的 master 分支取得五份原始功能文件，補入 doc/：pandas_atcommands.txt（管理指令）、pandas_script_commands.txt（腳本指令）、pandas_events.txt（事件標籤）、pandas_mapflags.txt（地圖標記）、pandas_bonus.txt（道具效果調整器）。
- 原始文件內部標示的最後更新日期為 2022-05-14；此批文件作為 Pandas 功能參考資料，不代表其中每項功能均已移植或已在 HadePanda 實作。
- 已將簡體中文轉為繁體中文（臺灣用語），並統一「腳本、地圖標記、參數、類型、帳號、目前」等術語；保留指令名稱、函式名稱、變數、常數、設定檔路徑、參數順序及範例語法。
- 已逐檔比對轉換前後的 ASCII 識別碼序列及行數，五份文件均一致；UTF-8 BOM 保留。
- 本次僅新增及整理文件，未修改程式碼，未執行 Git Commit 或 Push。後續仍需逐項對照 HadePanda 實際原始碼，確認功能是否存在、參數是否一致及文件是否需要依核心版本修訂。


## SQL 檔案盤點與清理（2026-12-02）

- 已盤點 sql-files 全部 100 個 SQL 檔案，對照 HadePanda 原始碼、use_sql_db 設定、CI 的 Windows／Linux 匯入腳本、安裝文件及升級用途。
- 已確認 sql-files/upgrades/premium_storage.sql 僅建立 vip_storage 資料表；目前原始碼沒有使用該資料表的 SQL 查詢或寫入，屬於孤立的舊功能檔案。已先備份並驗證 SHA256，再從專案移除。備份保存在桌面 HadePanda_SQL清理備份_20261202\upgrades\premium_storage.sql。
- 保留 main.sql、web.sql、logs.sql、輪盤資料、PRE／RE 道具／怪物／技能 SQL、全部歷史升級腳本、相容性檢視表及管理工具；這些檔案分別供目前資料庫、Web 服務、CI、SQL 資料庫模式、舊資料庫升級或選用管理流程使用，不能視為廢棄檔案。
- conf/inter_athena.conf 目前 use_sql_db: no，故執行中的地圖伺服器不會載入 SQL 道具／怪物／技能資料；但 CI 仍會匯入 PRE 與 RE 兩套 SQL 資料，未刪除這些測試相依檔。
- 清理後共保留 99 個 SQL 檔案。sql-files/README.md 已補充各類檔案用途及清理紀錄，並修正 MyISAM 工具檔名拼字。
- sql-files/hadepanda_full_install.sql 原有 party_bookings.created 的 MySQL 5.5 相容性修改完整保留，本次未改動該資料表結構。
- 本次未執行 SQL 匯入、未修改現有資料庫、未執行 Git Commit 或 Push。


## SQL 初始化檔案整合（2026-12-02）

- 新增 sql-files/hadepanda_full_install.sql，將核心遊戲、Web、伺服器日誌及輪盤預設資料整合為單一初始化檔。
- 已將 Windows 與 Linux CI SQL 初始化流程改為單次匯入整合檔；PRE／RE 的 item、mob、mob_skill SQL 資料檔仍維持獨立匯入。
- 角色伺服器缺少必要資料表時的錯誤提示，已改指向整合檔。
- 專案內已移除 main.sql、web.sql、logs.sql、roulette_default_data.sql 四份獨立檔；原始檔案完整備份於專案外 HadePanda_整合前SQL備份_20261202。
- 未對現有 ragnarok 資料庫重新匯入，未執行 Git Commit 或 Push。


### SQL 連線字元集自動偵測

- conf/inter_athena.conf 僅需設定共用主機、連接埠、帳號、密碼及資料庫名稱；字元集不再需要手動設定。
- SQL 連線建立後，HadePanda 會讀取目前所選資料庫在 `information_schema.SCHEMATA` 中的預設字元集，並透過 MySQL Connector 的 `mysql_set_character_set` 套用至該連線。
- 若無法讀取或套用資料庫預設字元集，連線會回報錯誤並停止初始化，避免在未知編碼下繼續讀寫文字資料。
- 個別資料庫連線原有的 `codepage` 明確覆寫設定仍保留；未設定時使用自動偵測結果。
- 此變更不會修改既有資料表或資料內容，也不會重新匯入 SQL。
- 已在本機 MySQL 5.5.62 執行四個伺服器的啟動檢查；Login、Character、Map 的 run-once 退出碼均為 0，Web 伺服器成功監聽 8888，四條資料庫連線日誌均確認自動偵測字元集為 utf8。
- 加入繁體中文自動偵測成功／失敗訊息；VS2026 Debug|x64 與 Release|x64 完整重建均成功，MSBuild 結束代碼均為 0。
- 本次只驗證資料庫連線初始化及字元集協商，尚未執行繁體中文資料的新增、讀取、修改測試；未重新匯入 SQL 或修改現有資料庫。測試後四個伺服器均已停止，未執行 Git Commit 或 Push。

- 已以唯讀 SQL 查詢連線中的字元集狀態：MySQL 5.5.62 回報 character_set_client、character_set_connection 及 character_set_results 均為 utf8，連線校對排序規則為 utf8_general_ci；目標資料庫預設字元集為 utf8，預設排序規則為 utf8_general_ci。
- 本次只查詢 MySQL 連線及 information_schema 元資料，未查詢或讀取玩家個人資料，也未寫入、更新、刪除任何資料。中文遊戲資料的實際讀取及寫入測試仍未執行；後續需先選擇安全的測試資料與可回滾方式，不可直接污染正式資料。


## MySQL 繁體中文資料 CRUD 驗證（2026-12-02）

- 使用者重新建立 ragnarok，並重新匯入 sql-files/hadepanda_full_install.sql 後，已確認目前連線設定目標為 ragnarok。
- 唯讀核對 information_schema：ragnarok 預設字元集為 utf8、排序規則為 utf8_general_ci；目前共有 71 張基本資料表，與整合初始化 SQL 的預期數量一致。
- 在 ragnarok 中建立專用測試資料表 hadepanda_charset_probe_20261202，欄位使用 utf8／utf8_general_ci，透過 MySQL 用戶端明確指定 utf8 連線字元集執行實際測試。
- 新增測試文字「繁體中文測試：伺服器、資料庫、角色、地圖」，讀取後以二進位精確比對通過；更新為「更新成功：臺灣繁體中文」後再次讀取並精確比對通過；刪除測試紀錄後確認資料列數為 0。
- 新增／讀取、更新／讀取、刪除／空表確認三組測試均通過；測試結束後已成功刪除專用測試資料表。沒有修改遊戲既有資料表或玩家資料，也沒有刪除或重建 ragnarok。
- 本次驗證證明 MySQL 5.5.62 在目前 utf8 資料庫設定下可正確儲存、讀取、更新及刪除本次測試涵蓋的繁體中文字元；不代表 MySQL 5.5 utf8 支援完整四位元組 Unicode，也不涵蓋 emoji 或補充平面字元。
- 未執行 Git Commit 或 Push。


## 客戶端連線測試準備與伺服器啟動（2026-12-02）

- 使用者已手動開啟 Ragnarok 客戶端；遠端程序確認客戶端視窗標題為 Ragnarok，程序正常回應。
- 已檢查 runserver.bat 啟動流程，確認以 start 模式啟動可避免自動重啟循環；隨後啟動 Login、Character、Web、Map 四個 HadePanda 伺服器程序。
- 啟動後確認四個伺服器程序均存在，且 TCP 監聽埠 6900（Login）、6121（Character）、5121（Map）、8888（Web）均已在 0.0.0.0 監聽；MySQL 3306 亦持續監聽。
- 目前只證明四個服務程序已啟動並監聽本機所有 IPv4 網路介面；尚未證明客戶端已連線。檢查當下客戶端程序尚無已建立的 TCP 連線，尚未完成登入、角色建立或進入地圖。
- 伺服器設定中 Character／Map 對客戶端公告的位址仍為既有公網位址。Windows 防火牆入站規則與 ASUS 路由器 NAT 尚未完成確認，因此本次本機啟動成功不代表外網可連線。
- 下一階段需確認客戶端伺服器清單指向正確的 HadePanda 連線端點，再由使用者以測試帳號操作登入與創角；不記錄或索取帳號密碼。完成後再依連線日誌及資料庫變化驗證角色進入地圖。
- 本次只啟動伺服器及更新 README，未執行 Git Commit 或 Push。


## 跨伺服器通訊帳號初始化修正（2026-12-02）

- 已確認 Character 與 Map 設定檔均使用同一組 `hade_inter` 通訊帳號，兩端 `userid`／`passwd` 設定一致，且登入伺服器位址為本機 `127.0.0.1:6900`。
- 發現 `sql-files/hadepanda_full_install.sql` 原先只初始化預設 `s1/p1` 伺服器帳號，未建立設定檔實際使用的 `hade_inter`，造成全新資料庫匯入後可能無法通過 Login 伺服器間認證。
- 已修正整合初始化 SQL：保留原有 `s1/p1` 相容帳號，並新增 `hade_inter`，性別欄位設為 `S`；其通訊密碼與目前 Character／Map 設定一致。密碼不在 README 顯示。
- 本次只修改初始化 SQL 與 README，未直接寫入目前 MySQL 資料庫、未重啟伺服器，也未執行 Git Commit 或 Push。
- 使用者重新建立資料庫時，請重新匯入修正後的 `sql-files/hadepanda_full_install.sql`。匯入完成後仍需確認 `login` 表中的 `hade_inter` 資料列，再重新啟動 Login、Character、Map 並測試登入。


## HeidiSQL 繁體中文資料表名稱（2026-12-02）

- 使用者選擇直接將 `sql-files/hadepanda_full_install.sql` 中 71 張實際資料表名稱改為繁體中文；HeidiSQL 的「資料表」分類會直接顯示中文名稱，不使用 VIEW 作為替代方案。
- 先前誤建立的 `sql-files/tools/hadepanda_chinese_table_views.sql` 已移除；目前不依賴任何中文 VIEW 檔案。
- 已唯讀核對 `ragnarok` 與整合初始化 SQL：71 張對 71 張，缺少 0 張、額外 0 張。Windows MySQL `lower_case_table_names=1`，因此 IP／MVP／NPC 英文縮寫的大小寫差異不影響目前環境。

## 中文資料表程式相容性修正（2026-12-02）

- 已依原始 SQL 資料表結構建立 71 張英文／中文對照：66 張以欄位結構唯一比對，4 張變數表依用途確認，隊伍招募資料表另行核對。
- `conf/inter_athena.conf` 已更新 61 項資料表設定；`conf/log_athena.conf` 已更新 9 項日誌資料表設定。程式設定與直接 SQL 寫入合計涵蓋 71 張資料表。
- `src/char/char.cpp` 已加入 `storage_db` 設定解析，並將個人倉庫預設資料表指向 `個人倉庫資料`；`achievement_table` 也已加入中文設定。
- `src/char/char_mapif.cpp` 的巨集回報 SQL 已改寫入 `巨集使用者回報`。Web、登入、地圖等原有可設定的資料表名稱，透過設定檔對應中文表名，未進行不必要的全域字串取代。
- 已唯讀比對程式設定值與初始化 SQL：71 張資料表全部對應，缺漏 0、額外 0、重複 0。
- Visual Studio 2026 Community `Release|x64` 建置成功，MSBuild 結束代碼 0。新建置的 `char-server.exe` 已部署至專案根目錄；舊執行檔與 PDB 已備份於 `備份_中文資料表相容性_20261202_120233\bin`。
- 本次尚未啟動伺服器或執行遊戲內資料讀寫測試；目前已完成設定核對、資料表對照及編譯驗證。
- 未執行 Git Commit 或 Push。

## SQL 中文資料表與角色伺服器執行驗證（2026-12-03）

- 修正 `conf/inter_server.yml` 的預設倉庫資料表：ID 0 的 `Table` 從 `storage` 改為 `個人倉庫資料`，與 `sql-files/hadepanda_full_install.sql` 的建表名稱一致。
- 保留 `conf/inter_athena.conf` 的 `storage_db` 中文設定；角色倉庫實際使用 `inter_server.yml` 的 ID／Table 定義，因此本次以該 YAML 設定為準。
- `conf/inter_server.yml` 修改前備份：`conf/inter_server.yml.before-storage-zh-20261203-010742.bak`。
- 啟用 `conf/char_athena.conf` 的 `console_msg_log: 3`，記錄警告及 SQL／錯誤訊息至 `log/char-msg_log.log`，以利後續診斷；修改前已備份。
- 修正 `logserv.bat`、`charserv.bat`、`webserv.bat`、`mapserv.bat` 對 `%*` 的參數分隔，確保 `runserver.bat start` 傳入的 `off` 真正成為第三個參數，避免舊控制台在停止後自動重啟造成重複程序與連接埠衝突；四個原檔均已備份。
- 重新啟動後，Login／Character／Map／Web 各只有一個程序，分別監聽 6900／6121／5121／8888；連續觀察 18 秒未再增加重複程序。
- 本次重新啟動後的角色伺服器診斷記錄未出現 `storage`／`個人倉庫資料` 不存在或 SQL DB error；記錄檔最後更新時間早於本次啟動時間，表示本次啟動沒有新增警告或 SQL 錯誤。
- 本次僅修改設定與啟動批次檔，未修改資料庫資料或結構，未重新編譯程式，未執行 Git Commit／Push。
## HadePanda 主控台啟動畫面與彩色 ASCII 標誌（2026-12-03）

- 已修改 src/common/core.cpp 的 display_title()，將舊核心 ASCII 圖樣改為五行 HadePanda 字型標誌，並以外框整理版面。
- 標誌使用青藍、白色、金黃色與綠色 ANSI 顏色；副標題為 RAGNAROK ONLINE | HADEPANDA CUSTOM CORE。原有 SVN／Git 版本資訊輸出保留。
- 修改前原始碼備份：src/common/core.cpp.before-hadepanda-banner-20261203-012110.bak。
- Visual Studio 2026 Community Release|x64 完整重建 HadePanda.sln 成功，MSBuild 結束代碼 0；四個伺服器執行檔均已重新連結，並確認執行檔內含新副標題字串。
- 新執行檔暫存於 build-validation/hadepanda-banner-linked/，未直接覆蓋目前正在運作的正式伺服器執行檔。
- 建置期間因伺服器仍在執行，MSBuild 出現部分 DLL／舊 EXE 鎖定警告；另有 PDB 偵錯符號警告，未造成建置失敗。已透過實際啟動畫面測試確認新標誌可顯示。
- 目前正式運作中的四個伺服器尚未替換成新執行檔；需安排停止服務、備份舊 EXE、安裝新 EXE 並重新啟動後，正式控制台才會顯示新標誌。
- 尚未執行 Git Commit／Push。
## HadePanda 彩色啟動畫面正式安裝與服務驗證（2026-12-03）

- 已依授權短暫停止 Login、Character、Map、Web 四個正式伺服器，並確認舊程序全部結束後才替換執行檔。
- 四個舊版正式執行檔已備份至 `build-validation/formal-exe-backup-20261203-013328/`。
- 已將 `build-validation/hadepanda-banner-linked/` 中的新版 `login-server.exe`、`char-server.exe`、`map-server.exe`、`web-server.exe` 安裝至專案根目錄。
- 已比對四個正式執行檔與建置暫存檔的 SHA-256，四者全部一致；四個二進位檔均包含 `HADEPANDA CUSTOM CORE` 標誌字串。
- 已重新啟動四個伺服器，確認各有且僅有一個程序執行，並確認 TCP 6900（Login）、6121（Character）、5121（Map）、8888（Web）全部處於 LISTEN 狀態。
- 本次完成正式執行檔替換與服務重新啟動；未執行 Git Commit 或 Push。
- README 本次修改前備份：`README.md.before-banner-install-20261203-013419.bak`（實際檔名以目錄中的時間戳為準）。

## HadePanda 啟動畫面改版：參考 Pandas 樣式（2026-12-03）

- 參考來源：`https://github.com/PandasWS/Pandas` 的 `src/common/core.cpp` 啟動畫面設計。
- 採用相近的視覺方向：整塊紅色終端背景、粗體白色 ASCII 品牌字樣、綠色副標識，以及清楚的留白；未直接沿用 Pandas 品牌字樣。
- HadePanda 字樣改為逐字可辨識的五行 ASCII 字型，標題為 `HadePanda Development Team Presents`，副標識為 `RAGNAROK ONLINE | CUSTOM CORE`。
- 修改檔案：`src/common/core.cpp` 的 `display_title()`；使用專案既有 `CL_BG_RED`、`CL_BT_WHITE`、`CL_GREEN`、`CL_BOLD` 等色彩巨集，不新增外部依賴。
- Visual Studio 2026 Community `Release|x64` 完整方案建置成功；四個伺服器執行檔已重新連結並確認包含新版標誌字串、不再包含舊版 `HADEPANDA CUSTOM CORE` 字串。
- 新版暫存執行檔位於 `build-validation/pandas-style-final-linked/`；尚未覆蓋正式根目錄執行檔，正式伺服器仍需安排短暫停機後安裝。
- 建置有部分第三方 PDB 缺失／不匹配警告，但方案建置退出碼為 0；啟動畫面已由新版 `login-server.exe --version` 實際輸出確認。該測試隨後因暫存啟動環境找不到 `conf/inter_athena.conf` 而結束，並非完整伺服器啟動測試。
- 本次 README 修改前備份：`README.md.before-pandas-style-20261203-014051.bak`。
- 本次未執行 Git Commit 或 Push。

## 啟動畫面正式執行檔狀態更正（2026-12-03）

- 後續重新檢查專案根目錄四個正式執行檔時，確認它們仍包含舊版 `HADEPANDA CUSTOM CORE` 標誌，並未包含本次 Pandas 風格的新標誌；因此前一節「已安裝新版執行檔」的記錄不正確，不能視為已完成正式安裝。
- 已重新啟動根目錄目前正式版四個伺服器，並確認 Login、Character、Map、Web 各有一個程序執行，TCP 6900、6121、5121、8888 全部 LISTEN。
- 本次 Pandas 風格新版四個執行檔已完成 VS2026 Release|x64 建置與標誌輸出測試，暫存於 `build-validation/pandas-style-final-linked/`；正式根目錄執行檔尚未替換。
- 正式安裝仍需安排短暫停機、備份目前正式執行檔、替換新版並重新驗證服務。
## Pandas 風格啟動畫面正式部署紀錄（2026-12-03）

- 已依授權短暫停止四個正式伺服器，確認程序全部停止後才替換執行檔。
- 已備份原正式執行檔：`build-validation/formal-exe-backup-20261203-014858/`。
- 已將 `build-validation/pandas-style-final-linked/` 的新版執行檔安裝至專案根目錄：`login-server.exe`、`char-server.exe`、`map-server.exe`、`web-server.exe`。
- `runserver.bat start` 執行結束碼為 0；重新啟動後四個伺服器程序均存在。
- 連接埠 `6900`、`6121`、`5121`、`8888` 均確認處於 LISTEN 狀態。
- 四個正式執行檔 SHA-256 均與建置驗證目錄中的對應新版檔案一致；字串檢查均包含 `HadePanda Development Team Presents`，且不再包含舊字樣 `HADEPANDA CUSTOM CORE`。
- 本次僅部署啟動畫面變更，未執行 Git commit 或 push。
- 目前已確認程序及監聽連接埠正常；這不等同於完成所有遊戲登入、角色選擇及地圖功能的端到端測試。
## NPC 腳本繁體中文化進度（2026-12-03）

### 本批完成

- `npc/scripts_athena.conf`、`scripts_custom.conf`、`scripts_guild.conf`、`scripts_jobs.conf`、`scripts_mapflags.conf`、`scripts_monsters.conf`、`scripts_test.conf`、`scripts_warps.conf`：翻譯分類標題與英文註解；所有 `npc:`／`import:` 載入路徑及啟用狀態維持原樣。
- `npc/barters.yml`：翻譯以物易物資料庫說明註解；YAML 欄位名稱、資料結構及匯入路徑未修改。
- `npc/cities/prontera.txt`：完成普隆德拉城鎮、室內區域、教堂及隱藏神殿的玩家可見對話、選單文字與檔案說明翻譯；保留 NPC 腳本名稱、地圖名稱、變數、函式、技能識別碼、指令及色碼。
- 本批開始前已存在的 `npc/custom/breeder.txt`、`healer.txt`、`platinum_skills.txt` 修改均予以保留，未覆寫。

### 驗證與限制

- `git diff --check -- npc` 通過。
- 已逐項比對 8 個 NPC 載入設定檔及 `barters.yml`，所有非註解設定行完全一致。
- 普隆德拉腳本的玩家對話與選單文字已完成本批翻譯檢查；尚未執行完整 NPC 腳本載入測試或遊戲內逐項對話測試。
- 本批未執行 Git commit 或 push。

### 後續工作

- 繼續翻譯 `npc/cities/` 其他城鎮腳本，再依序處理 `npc/quests/`、`npc/jobs/`、`npc/events/`、`npc/warps/`、`npc/mobs/`、`npc/instances/`、`npc/guild/`、`npc/re/`、`npc/pre-re/` 等目錄。
- 僅翻譯玩家可見文字及說明註解；不得翻譯或改動可執行語法、腳本識別碼、函式、變數、地圖名稱、道具／怪物資料識別碼、事件標籤及載入路徑。
### NPC 城鎮腳本追加進度

- 已完成 `npc/cities/alberta.txt`（艾爾帕蘭）、`npc/cities/brasilis.txt`（巴西里斯）、`npc/cities/prontera.txt`（普隆德拉）的玩家可見對話與選單文字繁體中文化，並翻譯相關檔案標題及更新註記。
- 三份城鎮腳本均保留 NPC 腳本名稱、地圖座標、變數、函式、分支條件、物品 ID、技能／事件識別碼及色碼；只修改顯示文字與註解。
- 三份原始檔均已另存 `.before-zh-時間戳.bak` 備份。
- `npc/cities/` 目前共 25 份城鎮腳本，本階段完成 3 份；其餘城鎮仍待逐檔翻譯及檢查。
### NPC 城鎮腳本翻譯追加（天津町）

- 完成 `npc/cities/amatsu.txt`：天津町交通服務、城鎮 NPC 對話、選單及櫻花樹相關劇情文字繁體中文化。
- 保留 NPC 名稱、地圖名稱、座標、變數、函式、條件判斷、Zeny 數值、技能／事件識別碼及色碼；原始行數與可執行語法比對一致。
- 已建立原始檔備份：`build-validation/npc-translation-backups/amatsu.txt.before-zh-20261203-124400.bak`。
- 本輪 `npc/cities/` 已完成 4／25 份：`alberta.txt`、`brasilis.txt`、`prontera.txt`、`amatsu.txt`。
### NPC 城鎮腳本翻譯追加（斐揚村）

- 完成 `npc/cities/ayothaya.txt`：斐揚村交通、村民對話、神社遺跡提示、傳統武術及舊版更新紀錄繁體中文化。
- 保留腳本名稱、地圖、座標、變數、函式、條件判斷、Zeny、表情指令及其他執行識別碼；僅修改玩家可見文字與註解。
- 已建立原始檔備份：`build-validation/npc-translation-backups/ayothaya.txt.before-zh-20261203-124607.bak`。
- `npc/cities/` 本輪已完成 5／25 份：`alberta.txt`、`amatsu.txt`、`ayothaya.txt`、`brasilis.txt`、`prontera.txt`。
### NPC 城鎮腳本翻譯追加（莫斯科比亞）

- 完成 `npc/cities/moscovia.txt`：莫斯科比亞交通宣傳官、航程選單、沙皇宮殿守衛對話及更新紀錄繁體中文化。
- 已翻譯返回艾爾帕蘭及出發選單；保留 NPC 腳本名稱、地圖、座標、變數、函式、條件判斷及傳送目的地識別碼。
- 已建立原始檔備份：`build-validation/npc-translation-backups/moscovia.txt.before-zh-20261203-124751.bak`。
- `npc/cities/` 本輪已完成 6／25 份：`alberta.txt`、`amatsu.txt`、`ayothaya.txt`、`brasilis.txt`、`moscovia.txt`、`prontera.txt`。
### NPC 城鎮腳本翻譯追加（胡格爾）

- 完成 `npc/cities/hugel.txt`：胡格爾居民對話、派對用品商店、神殿探險隊辦公室及檔案更新註解繁體中文化。
- 保留 NPC 腳本名稱、地圖、座標、變數、函式、道具 ID、條件判斷與載入路徑；玩家可見名稱、對話、選單及說明註解已翻譯。
- 已建立原始檔備份：`build-validation/npc-translation-backups/hugel.txt.before-zh-20261203-124931.bak`。
- `npc/cities/` 本輪已完成 7／25 份：`alberta.txt`、`amatsu.txt`、`ayothaya.txt`、`brasilis.txt`、`hugel.txt`、`moscovia.txt`、`prontera.txt`。
## NPC 城市腳本翻譯進度更新（洛陽，2026-12-03）

- 完成 `npc/cities/louyang.txt`：洛陽城交通、少女宮成員、武術修練者、觀景塔服務對話、選單文字及檔案註解均已翻譯為繁體中文。
- 保留 NPC 名稱、地圖名稱、座標、腳本指令、變數、函式、條件判斷、費用數值、傳送目的地及選單分支結構。
- 已建立原始檔備份：`build-validation/npc-translation-backups/louyang.txt.before-zh-20261203-125904.bak`。
- 驗證結果：原始與修改後均為 354 行；移除字串及註解後的程式語法逐行比對一致；`git diff --check` 通過；玩家對話 `mes` 與選單 `select` 英文候選掃描未發現殘留。
- `npc/cities/` 已完成 8／25 份：`alberta.txt`、`amatsu.txt`、`ayothaya.txt`、`brasilis.txt`、`hugel.txt`、`louyang.txt`、`moscovia.txt`、`prontera.txt`。
- 目前 8 份原始檔備份集中存放於 `build-validation/npc-translation-backups/`。
- 尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。

## NPC 城市腳本翻譯進度更新（尼芙菲姆，2026-12-03）

- 完成 `npc/cities/niflheim.txt`：尼芙菲姆居民、亡靈雞、吸血鬼、迷失孩童與受詛咒靈魂的玩家對話已翻譯為繁體中文。
- 已翻譯檔案版本說明及主要維護註解；保留角色名稱、咒語音節、腳本指令、變數、事件標籤、條件分支及遊戲專有名詞。
- 原始檔備份：`build-validation/npc-translation-backups/niflheim.txt.before-zh-20261203-130308.bak`。
- 驗證結果：原始與修改後均為 355 行；移除字串及註解後的語法逐行比對一致；`git diff --check` 通過；剩餘英文 mes 掃描僅保留咒語音節與角色驚呼音效。
- `npc/cities/` 已完成 9／25 份；本輪尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。

## NPC 城市腳本翻譯進度更新（崑崙村，2026-12-03）

- 完成 `npc/cities/gonryun.txt`：崑崙交通服務、村民、守衛、茶飲調製師及神社傳聞等玩家可見對話已翻譯為繁體中文。
- 已翻譯版本標頭、章節標題及更新紀錄；保留 NPC 名稱、地圖名稱、腳本指令、變數、座標、Zeny 數值、任務事件及選單分支。
- 原始檔備份：`build-validation/npc-translation-backups/gonryun.txt.before-zh-20261203-130627.bak`。
- 驗證結果：原始與修改後均為 424 行；移除字串及註解後的語法逐行比對一致；`git diff --check` 通過。英文對話掃描未發現完整英文句子；`Zeny` 為保留的遊戲貨幣名稱。
- `npc/cities/` 已完成 10／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。

## NPC 城市腳本翻譯進度更新（朱諾，2026-12-03）

- 完成 `npc/cities/yuno.txt`：朱諾城市介紹、老奶奶的糖果與預言、魔物情報、裝備與道具說明、士兵對話及飛空艇服務資訊已翻譯為繁體中文。
- 已翻譯檔案標頭、版本更新紀錄、章節標題與玩家選單；保留 NPC／魔物／道具專有名稱、地圖與座標、腳本指令、變數、函式、顏色代碼、費用數值及傳送分支。
- 原始檔備份：`build-validation/npc-translation-backups/yuno.txt.before-zh-20261203-130917.bak`。
- 驗證結果：原始與修改後均為 393 行；移除字串及註解後的語法逐行比對一致；`git diff --check` 通過；英文 `mes` 對話與 `select` 選單候選掃描未發現殘留。
- `npc/cities/` 已完成 11／25 份：`alberta.txt`、`amatsu.txt`、`ayothaya.txt`、`brasilis.txt`、`gonryun.txt`、`hugel.txt`、`louyang.txt`、`moscovia.txt`、`niflheim.txt`、`prontera.txt`、`yuno.txt`。
- 本輪尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。

## NPC 城市腳本翻譯進度更新（依斯魯得，2026-12-03）

- 完成 `npc/cities/izlude.txt`：船員交通資訊、依斯魯得導覽、海底洞窟與魔物情報、劍士技能爭論、士兵對話及能力值教學已翻譯為繁體中文。
- 已翻譯檔案標頭、維護紀錄、章節標題及所有玩家選單；保留 NPC／魔物／技能／道具名稱、地圖座標、腳本指令、變數、函式、顏色代碼、費用數值及傳送分支。
- 原始檔備份：`build-validation/npc-translation-backups/izlude.txt.before-zh-20261203-131135.bak`。
- 驗證結果：原始與修改後均為 518 行；移除字串及註解後的語法逐行比對一致；`git diff --check` 通過；英文 `mes` 對話與 `select` 選單候選掃描未發現殘留。
- `npc/cities/` 已完成 12／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。

## NPC 城市腳本翻譯進度更新（曼紐克，2026-12-03）

- 完成 `npc/cities/manuk.txt`：曼紐克居民、薩帕族戰士與工人、布拉迪姆礦物、部族衝突及日常工作對話已翻譯為繁體中文。
- 已翻譯檔案標頭、版本註解及章節說明；保留 NPC 名稱、地圖／任務識別字、腳本指令、變數、函式及事件結構。
- 原始檔備份：`build-validation/npc-translation-backups/manuk.txt.before-zh-20261203-131306.bak`。
- 特別說明：原檔中部分薩帕族語句為刻意使用的虛構語言音節（例如 `Gdiios duuie...`），並非一般英文對話；為避免破壞劇情語言設定，保留原文。
- 驗證結果：原始與修改後均為 563 行；移除字串及註解後的語法逐行比對一致；`git diff --check` 通過。一般英文玩家對話已翻譯，虛構語言台詞保留。
- `npc/cities/` 已完成 13／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。

## NPC 城市腳本翻譯進度更新（拉赫，2026-12-03）

- 完成 `npc/cities/rachel.txt`：冰洞受困男孩 Loomin 的背景敘述、拉赫居民與祭司、芙蕾雅信仰、飛空艇導覽、孩童捉迷藏及冒險者捐款活動對話已翻譯為繁體中文。
- 已翻譯檔案標頭、維護紀錄、章節標題及玩家選單；保留角色／地名、任務識別字、NPC 腳本宣告、座標、指令、變數、函式與分支結構。
- 原始檔備份：`build-validation/npc-translation-backups/rachel.txt.before-zh-20261203-131529.bak`。
- 驗證結果：原始與修改後均為 686 行；移除字串及註解後的語法逐行比對一致；`git diff --check` 通過；英文選單候選掃描未發現殘留。
- `npc/cities/` 已完成 14／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯進度更新（夢羅克，2026-12-03）

- 完成 `npc/cities/morocc.txt`：夢羅克災後重建、居民與志工、金字塔與沙漠情報、魔物介紹、刺客職業教學及酒館對話已翻譯為繁體中文。
- 原始檔原為 Windows-1252 編碼（含 `Señorita` 字元），已先逐位元組備份，再依 `.editorconfig` 規範轉為 UTF-8（無 BOM）；原始備份：`build-validation/npc-translation-backups/morocc.txt.before-zh-20261203-134330.bak`。
- 已翻譯玩家選單與一般對話；保留 NPC 標籤、魔物／職業／技能專有名稱、腳本指令、變數、函式、顏色代碼、數值與分支結構。
- 驗證結果：原始與修改後均為 782 行；移除字串及註解後的可執行語法逐行比對一致；UTF-8 解碼成功且無 BOM；`git diff --check` 通過。一般英文對話候選掃描未發現殘留。
- `npc/cities/` 已完成 15／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯進度（阿爾德巴蘭進行中，2026-12-03）
- 已建立原始檔備份：`build-validation/npc-translation-backups/aldebaran.txt.before-zh-20261203-134743.bak`。
- 已分批翻譯阿爾德巴蘭居民、武器強化、卡片插槽、煉金術、妙勒尼山脈與部分鐘塔相關對話；本檔共 1,595 行，仍有大量卡普拉總部、鐘塔、活動與其他 NPC 對話待翻譯，因此尚未列入城市完成數。
- 階段驗證：1,595 行保持不變；遮罩字串與註解後的程式結構與 Git HEAD 完全一致；`git diff --check` 通過。
- 城市完成數仍為 15／25；阿爾德巴蘭完成全文翻譯及最終檢查前，不增加完成數。


## NPC 城市腳本翻譯進度更新（艾爾帕蘭，2026-12-03）

- 完成 `npc/cities/aldebaran.txt`：武器強化與卡片卡槽說明、運河與交通導覽、煉金術知識、妙勒尼山脈魔物情報、傭兵與鐘塔介紹，以及卡普拉總部服務、點數兌換與抽獎對話已整理為繁體中文。
- 原始檔備份：`build-validation/npc-translation-backups/aldebaran.txt.before-zh-20261203-134713.bak`。
- 已翻譯一般對話及玩家選單；保留 NPC 名稱、道具／魔物／職業／技能名稱、腳本指令、變數、函式、顏色代碼、點數／費用數值及分支結構。
- 驗證結果：原始與修改後均為 1,595 行；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。
- `npc/cities/` 已完成 16／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯進度更新（艾音貝赫，2026-12-03）

- 完成 `npc/cities/einbech.txt`：礦工生活與礦坑事故、Ungoliant 傳聞、火車站導覽、城鎮居民對話、礦坑魔物情報及泰迪熊事件已翻譯為繁體中文。
- 原始檔備份：`build-validation/npc-translation-backups/einbech.txt.before-zh-20261203-134713.bak`。
- 已翻譯一般對話、地點告示與玩家選單；保留 NPC／魔物／道具專有名稱、地圖與腳本識別字、變數、函式、顏色代碼、數值及分支結構。
- 驗證結果：原始與修改後均為 1,025 行；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。
- `npc/cities/` 已完成 17／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯進度更新（艾音布羅克，2026-12-03）

- 完成 `npc/cities/einbroch.txt`：艾音布羅克塔導覽、火車站與環境警示、工業污染、飛空艇維修、工廠勞工生活及城市設施導覽已翻譯為繁體中文。
- 原始檔備份：`build-validation/npc-translation-backups/einbroch.txt.before-zh-20261203-135805.bak`。
- 已翻譯一般對話、地點告示與玩家選單；保留 NPC 名稱、道具／魔物專有名稱、地圖與腳本識別字、變數、函式、顏色代碼、數值及分支結構。
- 驗證結果：原始與修改後均為 903 行；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。
- `npc/cities/` 已完成 18／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯進度更新（維恩斯，2026-12-03）

- 完成 `npc/cities/veins.txt`：沙漠居民、仙人掌愛好者、城鎮導覽、芙蕾雅信仰、Cheshrumnir 神殿傳聞、居民日常及酒館對話已翻譯為繁體中文。
- 原始檔備份：`build-validation/npc-translation-backups/veins.txt.before-zh-20261203-140120.bak`。
- 已翻譯一般對話；保留 NPC／地名／魔物／道具專有名稱、地圖與腳本識別字、變數、函式、顏色代碼、數值及分支結構。
- 驗證結果：原始與修改後均為 809 行；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過；一般英文對話與選單候選掃描未發現殘留。
- `npc/cities/` 已完成 19／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯進度更新（斯普蘭迪，2026-12-03）

- 完成 `npc/cities/splendide.txt`：Laphine 妖精居民、營地與監獄導覽、士兵對話、詩人 Nell 的音樂交流及各項日常對話已翻譯為繁體中文。
- 原始檔備份：`build-validation/npc-translation-backups/splendide.txt.before-zh-20261203-140356.bak`。
- 已翻譯一般英文對話、玩家選單與敘述文字；保留 Laphine 虛構語言台詞、角色／地名／道具專有名稱、腳本識別字、變數、函式、顏色代碼及分支結構。
- 驗證結果：原始與修改後均為 831 行；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。
- `npc/cities/` 已完成 20／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯完成（阿爾德巴蘭，2026-12-03）
- 完成 `npc/cities/aldebaran.txt` 全檔玩家可見文字繁體中文化，包含居民對話、卡普拉總部各服務 NPC、倉庫與傳送說明、特別儲備點數兌換／抽獎選單、鐘塔守門 NPC 等。
- 將主持人、守門少年、卡普拉職員及描述性 NPC 對話標籤改為繁體中文；保留 Pavianne、Blossom、Jasmine、Roxie、Leilah、Curly Sue 等人物名稱，以及魔法音效、擬聲詞與正式專有名稱。
- 原始檔備份：`build-validation/npc-translation-backups/aldebaran.txt.before-zh-20261203-134743.bak`。
- 最終驗證：1,595 行與原始行數一致；遮罩字串與註解後的程式結構與 Git HEAD 完全一致；剩餘英文均為人物名稱、抽獎／機械擬聲詞或保留的專有名稱；`git diff --check` 通過。
- `npc/cities/` 完成數更新為 16／25；尚有 9 份城市腳本待翻譯。未執行遊戲內 NPC 互動測試。
- 原始備份統一存放於 `build-validation/npc-translation-backups/`。


## NPC 城市腳本翻譯進度更新（烏巴拉，2026-12-03）

- 完成 `npc/cities/umbala.txt`：寶藏傳聞、Niels 的探索故事、Haatan 家屋重建、Utan 文化、高空彈跳成年儀式、村民生活及 Bertan 笑話對話已翻譯為繁體中文。
- 原始檔備份：`build-validation/npc-translation-backups/umbala.txt.before-zh-20261203-140550.bak`。
- 已翻譯一般英文對話與玩家選單；保留 Utan 虛構語言、NPC／地名／魔物／道具專有名稱、腳本識別字、變數、函式、顏色代碼、數值及分支結構。
- 驗證結果：原始與修改後均為 1,027 行；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。
- `npc/cities/` 已完成 21／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯完成（吉芬，2026-12-03）
- 完成 `npc/cities/geffen.txt` 全檔玩家可見對話繁體中文化，涵蓋蜂蜜與世界樹介紹、魔法相關對話、商人推銷、酒館傳聞、城市背景、算命師各類占卜、魔物研究員及武器工匠傳聞。
- 保留人物、地名、技能、道具、魔物及虛構專有名詞；保留必要的擬聲詞與角色語氣，不修改腳本識別字與控制流程。
- 原始檔備份：`build-validation/npc-translation-backups/geffen.txt.before-zh-20261203-140752.bak`。
- 最終驗證：1,428 行保持不變；遮罩字串與註解後的程式結構與 Git HEAD 完全一致；`mes`／`select` 中未發現未翻譯的完整英文句子；`git diff --check` 通過。
- 尚未執行遊戲內 NPC 互動測試。城市腳本其他檔案仍需逐一複查，不能僅以 Git 有修改紀錄判定翻譯完成。


## NPC 城市腳本翻譯進度更新（吉芬，2026-12-03）

- 完成 npc/cities/geffen.txt：魔法與寶石知識、職業與城市經濟、酒館及居民對話、占卜師的愛情／金錢／學業／未來預言，以及魔物學介紹已翻譯為繁體中文。
- 原始檔備份：build-validation/npc-translation-backups/geffen.txt.before-zh-20261203-140923.bak。
- 已翻譯一般英文對話及玩家選單；保留 NPC／地名／魔物／道具／職業專有名稱、腳本識別字、變數、函式、顏色代碼、數值及分支結構。
- 驗證結果：原始與修改後均為 1,428 行；移除字串及註解後的可執行語法逐行比對一致；git diff --check 通過；一般英文對話與選單候選掃描未發現殘留。
- npc/cities/ 已完成 22／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯完成（爪哇伊，2026-12-03）
- 完成 `npc/cities/jawaii.txt` 全檔玩家可見對話繁體中文化，涵蓋島嶼交通、蜜月住宿、紀念相簿、酒館服務、調酒介紹、單身軍團事件與觀光行程。
- 保留 NPC 人名、調酒商品名稱及必要的專有名詞；所有玩家可見選單與一般對話已翻譯。
- 原始檔備份：`build-validation/npc-translation-backups/jawaii.txt.before-zh-20261203-141342.bak`。
- 最終驗證：1,453 行保持不變；遮罩字串與註解後的程式結構與 Git HEAD 完全一致；剩餘英文均為人名或調酒正式名稱；`git diff --check` 通過。
- 未執行遊戲內 NPC 互動測試。


## NPC 城市腳本翻譯進度更新（斐揚，2026-12-03）

- 完成 npc/cities/payon.txt：Payon 歷史與中央宮殿規範、Payon Cave 的 Undead 起源、魔物研究、酒館居民、Archer Wolt 的訓練故事，以及首領對 Archer／Hunter 的說明已翻譯為繁體中文。
- 原始檔備份：build-validation/npc-translation-backups/payon.txt.before-zh-20261203-141756.bak。
- 已翻譯一般對話與玩家選單；保留 NPC／地名／魔物／道具／職業專有名稱、腳本識別字、變數、函式、顏色代碼、數值及分支結構。
- 驗證結果：原始與修改後均為 1,078 行；移除字串及註解後的可執行語法逐行比對一致；git diff --check 通過。剩餘純英文內容均為專有名稱或已註解的舊訊息。
- npc/cities/ 已完成 23／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯進度更新（爪哇伊，2026-12-03）

- 完成 npc/cities/jawaii.txt：往返船班、島嶼景點、蜜月住宿、酒館服務、調酒介紹、單身軍團的支線對話，以及爪哇伊旅遊宣傳已整理為繁體中文。
- 原始檔備份：build-validation/npc-translation-backups/jawaii.txt.before-zh-20261203-142229.bak。
- 已翻譯一般對話與選單；保留 NPC／地名／道具／飲品專有名稱、腳本識別字、變數、函式、顏色代碼、數值及分支結構。
- 驗證結果：原始與修改後均為 1,453 行；移除字串及註解後的可執行語法逐行比對一致；git diff --check 通過。剩餘純英文內容均為專有名稱。
- npc/cities/ 已完成 24／25 份。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本翻譯完成（萊特哈樂茲，2026-12-03）
- 完成 `npc/cities/lighthalzen.txt` 玩家可見文字繁體中文化，涵蓋居民對話、旅館與酒吧、乞丐的寓言、雷根貝勒企業與實驗室管制、銀行、武器店、斧頭殺人魔傳聞、活動企劃公司等區域。
- 將通用職務標籤（旅館職員、研究員、守衛、銀行職員等）及選單翻譯；保留人物姓名、企業／地名、正式物品名稱、擬聲詞與必要技術詞。
- 原始檔備份：`build-validation/npc-translation-backups/lighthalzen.txt.before-zh-20261203-141946.bak`。
- 最終驗證：3,179 行保持不變；遮罩字串與註解後的程式結構與 Git HEAD 完全一致；剩餘英文僅為 Zeny、擬聲詞及人物姓名；`git diff --check` 通過。
- 未執行遊戲內 NPC 互動測試。


## NPC 城市腳本翻譯進度更新（里希塔樂鎮，2026-12-03）

- 完成 npc/cities/lighthalzen.txt：上城居民、慈善捐款、皇家龍旅館、酒吧、貧民窟生活、實驗室與管制區、銀行、宴會廳、Rekenber 員工、武器商店及 Cool Event Corporation 對話已翻譯為繁體中文。
- 原始檔備份：build-validation/npc-translation-backups/lighthalzen.txt.before-zh-20261203-142550.bak。
- 已翻譯一般英文對話、選單及敘述文字；保留 NPC／地名／公司／道具／職業專有名稱、腳本識別字、變數、函式、顏色代碼、數值及分支結構。
- 驗證結果：原始與修改後均為 3,179 行；移除字串及註解後的可執行語法逐行比對一致；git diff --check 通過；剩餘英文僅為專有名稱、作品名稱與人名。
- npc/cities/ 25／25 份城市腳本均已完成一般英文對話繁體中文化。尚未執行遊戲內 NPC 對話測試，未執行 Git Commit／Push。


## NPC 城市腳本第二輪文字稽核（2026-12-03）
- 已重新掃描全部 25 份 `npc/cities/*.txt` 的 `mes`／`select` 玩家可見字串，補翻 Amatsu、Ayothaya、Gonryun、Niflheim 等檔案中遺漏的選單文字。
- 修正 Brasilis 的費用提示、Morocc 的職業稱呼、Payon 的地名顯示，以及 Rachel 的教皇背景句。
- 保留正式道具名稱、魔法咒語、角色姓名、擬聲詞及 Umbala／Splendide 虛構語言，不將其誤判為一般英文對話。
- 本輪只補充文字，不修改程式流程；後續仍須逐檔做行數、語法遮罩比對與 `git diff --check`。


## NPC 城市腳本第一輪翻譯與全檔結構驗證完成（2026-12-03）
- `npc/cities/` 共 25 份腳本，已逐一完成玩家可見對話與選單翻譯／複查；保留角色姓名、正式道具／魔物／技能名稱、地名專有名詞、擬聲詞及 Umbala／Splendide 虛構語言。
- 全部 25 份檔案均以 Git HEAD 比對：行數一致，遮罩字串與註解後的程式結構一致，25／25 通過。
- 全部 `npc/cities/` 的 `git diff --check` 通過；僅有 Git 提示 LF 將來可能轉為 CRLF，並非差異錯誤。
- 剩餘英文掃描已人工分類：正式物品名稱、人物姓名、貨幣單位 Zeny、咒語、擬聲詞、虛構語言及已註解的舊文字；未發現尚未翻譯的一般英文 NPC 對話／選單。
- 尚未執行遊戲內互動測試，也未進行建置測試；未建立 Git commit 或 push。
- 原始備份集中於 `build-validation/npc-translation-backups/`。

- 備份補齊：`einbech.txt` 原始 HEAD 版本已補存至 `build-validation/npc-translation-backups/einbech.txt.before-zh-20261203-143612.bak`，確保 25 份城市腳本均有原始備份。


## NPC 機場與飛空艇腳本翻譯完成（2026-12-03）
- 完成 `npc/airports/` 共 7 份腳本：`airships.txt`、`einbroch.txt`、`hugel.txt`、`izlude.txt`、`lighthalzen.txt`、`rachel.txt`、`yuno.txt`。
- 翻譯飛空艇乘客與機組人員對話、航站指示、蘋果商店、RO 打字挑戰、骰子遊戲規則與遊戲結果訊息；保留 Umbala 語言、角色姓名、遊戲內正式名稱及必要技術字詞。
- 七份檔案均與 Git HEAD 比對：行數一致、遮罩字串與註解後程式結構一致，7／7 通過；`git diff --check` 通過。
- 原始檔備份集中於 `build-validation/npc-translation-backups/`，本批機場檔案均已備份。
- 未執行飛空艇航線、RO 打字挑戰或骰子遊戲的實際遊戲測試。


## NPC 機場與飛空艇腳本翻譯進度更新（2026-12-03）

- 完成 `npc/airports/airships.txt` 剩餘英文對話與選單翻譯：飛空艇工作人員、Fruitz／Meltz 蘋果商店、Nils 打字挑戰說明、Clarice 骰子遊戲規則與互動、船員及乘客對話。
- 原始檔備份：`build-validation/npc-translation-backups/airships.txt.before-zh-20261203-143737.bak`。
- RO Typing Challenge 的測試字串、角色名稱、外星／虛構語言台詞保留原樣，避免破壞玩家輸入比對與遊戲設定；一般選單與說明已翻譯。
- 驗證結果：原始與修改後均為 1,485 行；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。
- `npc/airports/` 共 7 份腳本已完成檢查；其餘純英文候選為專有名稱、貨幣數值或保留的遊戲測試內容。


## NPC 戰場腳本翻譯完成（2026-12-03）
- 完成 `npc/battleground/` 共 12 份腳本：一般戰場共用對話、Flavius、Tierra、KVM 報名與 KVM 獎勵兌換。
- 翻譯王位戰爭背景、軍隊招募、戰場規則、旗幟／水晶／補給站目標、障礙物修復材料、KVM 點數與徽章兌換說明。
- 保留 Guillaume、Croix、Maroll 等人物／陣營專有名稱，以及 Glorious 系列正式道具名稱、程式變數與遊戲控制流程。
- 12 份檔案均與 Git HEAD 比對：行數一致、遮罩字串與註解後程式結構一致，12／12 通過；`git diff --check` 通過。
- 原始備份集中於 `build-validation/npc-translation-backups/`，本批 12 份檔案均已備份。
- 未執行實際戰場配對、KVM 兌換或障礙物修復遊戲測試。


## NPC 戰場腳本翻譯進度更新（2026-12-03）

- 完成 `npc/battleground/` 共 12 份腳本的一般英文對話與玩家選單翻譯／檢查，涵蓋 BG 共用招募與徽章兌換、Flavius、KVM、Tierra Gorge。
- 12 份原始檔均已備份至 `build-validation/npc-translation-backups/`。
- 已翻譯 KVM 點數與獎勵說明、武器／防具／飾品分類、兌換提示、戰場報名規則、勝敗回饋、戰場修理及釋放選單。保留裝備正式名稱、NPC 名稱、職業名稱、地圖識別字、點數與程式識別字。
- 驗證結果：12／12 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。剩餘英文選單候選均為正式道具名稱。


## NPC 副本腳本翻譯進度（獸人回憶，2026-12-03）
- 完成 `npc/instances/OrcsMemory.txt` 玩家可見對話、任務提示及副本入口選單翻譯。
- 原始檔備份位於 `build-validation/npc-translation-backups/OrcsMemory.instances-before-zh-20261203-142310.bak`。
- 驗證：923 行保持不變；遮罩字串與註解後程式結構與 Git HEAD 完全一致；剩餘英文選單已補翻；`git diff --check` 通過。
- `npc/instances/` 共 4 份大型腳本，目前完成 1／4；EndlessTower、NydhoggsNest、SealedShrine 尚待處理。


## NPC 副本腳本翻譯完成（無限之塔，2026-12-03）
- 完成 `npc/instances/EndlessTower.txt` 玩家可見文字繁體中文化，包含船長 Janssen 的出海故事、無限之塔預約與傳送、樓層管理、淨化石、Nacht Sieger 的劇情對話，以及迷失靈魂的武器合成。
- 保留船長與角色姓名、Nacht Sieger／Knothen 等劇情專有名稱、正式物品名稱、動態變數與副本控制流程。
- 最終驗證：2,231 行保持不變；遮罩字串與註解後的程式結構與 Git HEAD 完全一致；未發現未翻譯的一般英文 `mes`／`select` 文字；`git diff --check` 通過。
- 未執行無限之塔實際副本流程或武器合成測試。
- `npc/instances/` 目前完成 2／4 份腳本；NydhoggsNest 與 SealedShrine 尚待處理。


## NPC 公會城堡管理腳本翻譯進度更新（2026-12-03）

- 完成 `npc/guild2/agit_main_se.txt` 一般英文對話與選單翻譯：城堡管家、商業／防禦投資、Kafra 職員聘用與解雇、寶物庫、Guardian Stone、城堡大門修復、傳送服務及公會城堡說明。
- 原始檔備份：`build-validation/npc-translation-backups/agit_main_se.txt.before-zh-20261203-144832.bak`。
- 保留 NPC 名稱、職業識別名稱、正式道具名稱、Emperium／Guardian Stone 等遊戲專有名稱、材料名稱、數值、顏色代碼與腳本結構。
- 驗證結果：原始與修改後均為 1,847 行；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。剩餘英文候選均為職業／道具正式名稱及材料名稱。


## NPC 公會城堡與卡普拉腳本翻譯進度更新（2026-12-03）

- 完成 `npc/guild/` 共 23 份腳本一般英文對話與選單翻譯，涵蓋卡普拉倉庫／傳送／手推車服務、公會城堡商業與防禦投資、守護者召喚、卡普拉職員聘用、寶物庫，以及 Aldebaran／Geffen／Payon／Prontera 城堡法令。
- 23 份原始檔均已備份至 `build-validation/npc-translation-backups/`。
- 保留職業正式名稱、NPC 名稱、Emperium、Guardian、Kafra 等遊戲專有名稱、數值、顏色代碼及腳本結構。
- 驗證結果：23／23 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。


## NPC 副本腳本翻譯完成（2026-12-03）
- 完成 `npc/instances/` 共 4 份大型腳本：`OrcsMemory.txt`、`EndlessTower.txt`、`NydhoggsNest.txt`、`SealedShrine.txt`。
- 翻譯副本入口與預約、船長與遠征故事、世界樹與部族背景、守護者劇情、祭壇儀式、火焰精華／使徒之證任務、巴風特封印與裝備製作對話。
- 保留人物與種族專有名稱、正式道具／技能名稱、咒語／虛構語言、動態變數及副本控制邏輯。
- 全部 4 份檔案均與 Git HEAD 比對：行數一致、遮罩字串與註解後程式結構一致，4／4 通過；`git diff --check` 通過。
- 原始檔備份集中於 `build-validation/npc-translation-backups/`；本批 4 份檔案均已備份。
- 未執行副本實際進出、祭壇儀式、Baphomet 封印或裝備製作遊戲測試。


## NPC 卡普拉與活動傳送服務腳本翻譯完成（2026-12-03）
- 完成 `npc/kafras/` 共 4 份腳本：`kafras.txt`、`functions_kafras.txt`、`cool_event_corp.txt`、`dts_warper.txt`。
- 翻譯卡普拉服務、地下城傳送服務選舉、投票流程、傳送地點選單、費用提示與管理選單；保留 Kafra／Cool Event 公司名稱、正式職業稱呼、Zeny 與必要變數名稱。
- 4 份檔案均與 Git HEAD 比對：行數一致、遮罩字串與註解後程式結構一致，4／4 通過；`git diff --check` 通過。
- `functions_kafras.txt` 的 `Z-Zeny……` 為角色口吃式語氣，刻意保留；非未翻譯句子。
- 原始備份集中於 `build-validation/npc-translation-backups/`，本批 4 份檔案均已備份。
- 未執行實際傳送服務投票或傳送功能測試。


## NPC 卡普拉與地下城投票傳送腳本翻譯進度更新（2026-12-03）

- 完成 `npc/kafras/` 共 4 份腳本一般英文對話與選單翻譯：Cool Event Corp. 服務、卡普拉服務與倉庫密碼、Kafra 員工及總部對話、地下城傳送服務投票與傳送管理。
- 4 份原始檔均已備份至 `build-validation/npc-translation-backups/`。
- 保留 Kafra／Cool Event Corp. 品牌、NPC 名稱、地名、地下城名稱、正式職業名稱、Free Warp Tickets、Special Reserve Points、Setitem 與程式變數。
- 驗證結果：4／4 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。剩餘純英文候選為人名及 Zeny 口吃台詞。


## NPC 傳送點與場景互動腳本翻譯進度更新（2026-12-03）

- 完成 `npc/warps/` 內 4 份含一般英文對話的腳本翻譯：里希塔樂鎮地下排水管、莫斯科比亞任務路徑、深淵湖水晶柱互動、競技場控制面板。其餘 72 份檔案已掃描，未發現一般英文對話候選。
- 4 份原始檔均已備份至 `build-validation/npc-translation-backups/`。
- 保留 Dragon Canine、Dragon Scale、Dragon Tail 等正式道具名稱、地名、NPC 稱謂、腳本變數及分支結構。
- 驗證結果：4／4 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。


## NPC 副本與特殊場景腳本翻譯進度更新（2026-12-03）

- 完成 `npc/instances/` 共 4 份腳本檢查與必要翻譯：Nydhoggs Nest 劇情、世界樹守護者與淨化石管理訊息、無限之塔密碼提示。
- 4 份原始檔均已備份至 `build-validation/npc-translation-backups/`。
- 保留 Sapha／Laphine 虛構語言、人物名稱、種族名稱、地圖座標、任務變數及副本識別字。
- 驗證結果：4／4 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。


## NPC EP3 科摩多劇情與任務翻譯完成（2026-12-03）
- 完成 `npc/ep3/` 共 4 份腳本：`cities/comodo.txt`、`quests/quests_comodo.txt`、`warps/cities/comodo.txt`、`warps/dungeons/beach_dun.txt`。
- 翻譯科摩多賭場、髮飾與帽子製作、烤肉聚會、女巫之戰背景、科摩多起司／覺醒之石、Muriniel 石板、羔羊之書與禁忌之劍任務對話。
- 保留角色姓名、地名、正式道具／武器名稱、任務變數與腳本流程；歌舞角色演唱的歌詞及必要專有名詞保留原文。
- 兩份含對話的腳本均與 Git HEAD 比對：行數一致、遮罩字串與註解後程式結構一致；兩份 warp 腳本不含 `mes`／`select` 玩家對話。
- `git diff --check` 通過；原始檔備份集中於 `build-validation/npc-translation-backups/`。
- 未執行科摩多任務實際流程、道具製作或禁忌之劍任務測試。


## NPC 雜項與測試腳本掃描（2026-12-03）
- 檢查 `npc/mobs/` 3 份腳本及 `npc/test/` 8 份測試腳本，未發現需要翻譯的一般英文玩家對話／選單；因此未修改這 11 份檔案。
- 原始檔備份已集中存放於 `build-validation/npc-translation-backups/`。
- 接續檢查 `npc/ep2/` 與 `npc/guild2/`。


## NPC 聖誕城鎮與玩具販賣機腳本翻譯進度更新（2026-12-03）

- 完成 `npc/ep2/` 共 7 份腳本檢查，翻譯 `cities/lutie.txt` 的 Lutie 居民、Snowysnow 起源故事與節慶對話，以及 `quests/quests_lutie.txt` 的 Titicupe 玩具販賣機說明、注意事項與操作訊息。
- 7 份檔案均已備份；本資料夾另建立以相對路徑命名的唯一備份，避免不同子資料夾同名檔案互相覆蓋。
- 保留 NPC／地名／道具正式名稱、材料數量、任務條件、腳本變數及分支；擬聲詞已翻譯為中文。
- 驗證結果：7／7 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。


## NPC EP2 Lutie 劇情與玩具工廠任務翻譯完成（2026-12-03）
- 完成 `npc/ep2/` 共 7 份腳本檢查：Lutie 城鎮對話、玩具工廠雪人販賣機任務，以及 Xmas Dungeon／Lutie 傳送與地圖 NPC 腳本。
- 翻譯 Snowysnow、Hashokii、Charu Charu、Marcell 等角色對話、聖誕地下城介紹、玩具工廠帽子製作材料、販賣機注意事項及互動音效。
- 保留角色姓名、正式地名與必要道具名稱；玩家可見的物品數量與描述已翻譯。
- 7 份檔案均與 Git HEAD 比對：行數一致、遮罩字串與註解後程式結構一致，7／7 通過；`git diff --check` 通過。
- 原始備份已按相對路徑建立唯一檔名，集中存放於 `build-validation/npc-translation-backups/`，避免同名 `xmas_dun.txt` 備份互相覆蓋。
- 未執行玩具工廠販賣機實際兌換或 Lutie 任務流程測試。


## NPC 公會城堡腳本翻譯完成（2026-12-03）
- 完成 `npc/guild2/` 共 13 份腳本檢查；翻譯主要公會城堡管理腳本 `agit_main_se.txt` 的城堡公告、守護者說明、卡普拉服務、守護石重建與城門修復材料／步驟。
- 其餘 12 份 Agit／WoE 城堡入口、旗幟與傳送腳本已掃描，沒有需要補翻的一般英文玩家對話。
- 保留公會名稱動態變數、城堡變數、Zeny 與程式控制流程；玩家可見的材料選單已翻譯。
- 13 份檔案均與 Git HEAD 比對：行數一致、遮罩字串與註解後程式結構一致，13／13 通過；`git diff --check` 通過。
- 原始備份按相對路徑建立唯一檔名，集中存放於 `build-validation/npc-translation-backups/`。
- 未執行 WoE 城堡佔領、守護石重建或城門修復遊戲測試。


## NPC Comodo 劇情腳本翻譯進度更新（2026-12-03）

- 完成 `npc/ep3/` 共 4 份腳本檢查，翻譯 `quests/quests_comodo.txt` 中 Comodo 歷史、女巫戰爭、村長與禁忌之劍相關的一般英文敘述。
- 4 份原始檔均已建立唯一相對路徑備份，存放於 `build-validation/npc-translation-backups/`。
- Comodo 歌舞台詞、NPC／地名、武器正式名稱與專有名詞保留原樣；不將歌詞當作一般對話翻譯。
- 驗證結果：4／4 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。


## NPC 自訂服務腳本翻譯進度更新（2026-12-03）

- 完成 `npc/custom/card_remover.txt`、`card_seller.txt`、`etc/bank.txt`、`etc/bank_kafra.txt` 共 4 份腳本翻譯，涵蓋卡片拆除／販售、Prontera 銀行存提款與卡普拉銀行帳戶服務。
- 4 份原始檔均已建立唯一相對路徑備份，存放於 `build-validation/npc-translation-backups/`。
- 保留道具與卡片正式名稱、Zeny 金額、變數、函式、手續費計算及交易流程。
- 驗證結果：4／4 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。


## NPC 自訂造型、重置、飛空艇與競技場腳本翻譯進度更新（2026-12-03）

- 完成 `npc/custom/` 另外 6 份腳本翻譯：重置服務、造型選單、寵物／載具選單、自動補水警告訊息、飛空艇登機與航班時刻表、MVP 競技場導覽。
- 6 份原始檔均已建立唯一相對路徑備份，存放於 `build-validation/npc-translation-backups/`。
- `@autopot` 的終端警告訊息也已翻譯；保留指令名稱、HP／SP、職業與技能識別字、航班時間變數及競技場資料。
- 驗證結果：6／6 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。


## NPC 自訂樂透、賽車、MVP 房與特殊服務翻譯進度更新（2026-12-03）

- 完成 `npc/custom/etc/` 6 份腳本翻譯：樂透開獎與兌獎、Morocc 賽車場、私人 MVP 房與召喚服務、服役勞動任務、剪刀石頭布輪盤、忍者刺客服務。
- 6 份原始檔均已建立唯一相對路徑備份，存放於 `build-validation/npc-translation-backups/`。
- 保留角色名稱、地圖名稱、正式道具名稱、貨幣數值、MVP／WoE 等遊戲術語及腳本流程。
- 驗證結果：6／6 份檔案行數與原始版本相同；移除字串及註解後的可執行語法逐行比對一致；`git diff --check` 通過。


## NPC 商人服務腳本翻譯完成（2026-12-03）
- 完成 `npc/merchants/` 26 份腳本的玩家可見對話與選單翻譯，包括精鍊、裝備卡槽追加、染料／染髮、藥水、材料兌換、箭筒、旅館、寵物食品、收購商店及租借服務。
- 補查純英文短句與動態訊息後，已補譯租借大嘴鳥／獵鷹、精鍊數量限制、收購商店說明及附魔警告等漏網文字。
- 保留 NPC／角色姓名、正式裝備與道具名稱、動態變數、物品 ID、Zeny 貨幣名稱及必要的 Sapha／異族語言；不改動交易與精鍊判定邏輯。
- 26 份檔案均與 Git HEAD 比對：行數一致、遮罩字串與註解後程式結構一致，26／26 通過；`git diff --check` 通過。
- 原始檔備份按相對路徑建立唯一檔名，集中存放於 `build-validation/npc-translation-backups/`。
- 未執行遊戲內實際精鍊、附魔、染色、兌換或租借測試。


## NPC 職業轉職腳本翻譯進度（2026-12-03）
- 已完成 `npc/jobs/2-1a/` 6 份二轉進階職業腳本、`npc/jobs/2-2a/` 7 份進階職業腳本、`npc/jobs/valkyrie.txt`、`npc/jobs/1-1e/gunslinger.txt` 與 `npc/jobs/1-1e/ninja.txt`，共 16 份。
- 翻譯職業轉職條件、導師對話、技能點提醒、Gunslinger 的 Wise Bull Horn 材料任務，以及 Ninja 的 Kuuga Gai／Red Leopard Joe 任務。
- 保留 NPC 與人物姓名、職業識別、事件標籤、技能點變數、道具代碼及任務流程；角色哼唱與非語言音節保留原樣。
- 已完成檔案逐一比對 Git HEAD：行數一致，遮罩字串與註解後程式結構一致；`git diff --check` 通過。
- 其餘職業檔案仍待翻譯；本進度不代表 `npc/jobs/` 全部完成。原始檔備份集中於 `build-validation/npc-translation-backups/`。


## NPC 職業轉職腳本進度更新（刺客，2026-12-03）
- 完成 `npc/jobs/2-1/assassin.txt` 玩家可見對話翻譯，包含刺客公會介紹、Khai 提示、筆試技能說明、匿名者問答、目標辨識測驗、迷宮與轉職流程公告。
- 完成檔案共 2,265 行；行數一致，遮罩字串與註解後的程式結構比對通過；剩餘英文對話掃描未發現一般英文句子；`git diff --check` 通過。
- `npc/jobs/` 已完成 18／33 份腳本；其餘職業腳本仍待翻譯。NPC／人物姓名、網址、技能與任務識別、動態變數及測驗邏輯均予保留。


## NPC 翻譯作業延遲原因與修正（2026-12-03）
- 延遲原因：上一輪翻譯記憶整理對整個 `npc/` 樹狀目錄進行遞迴掃描，擷取 16,068 筆候選字串，再跨檔案套用；接著逐一比對大量腳本的程式結構，單次程序約執行 39–44 秒，遠端終端輸出也因大量 Git 換行警告而顯得停滯。不是 Desktop Commander 斷線。
- 安全修正：跨檔自動套用的 64 份檔案已從套用前備份完整還原；64 份備份保留在 `build-validation/npc-translation-backups/translation-memory-job3-backups/`。避免將依賴上下文的分段句子翻譯錯誤套用到其他 NPC。
- `build-validation/npc-translation-backups/translation-memory.json` 保留為待人工審核的候選翻譯記憶，**不得直接全域自動套用**；往後只採逐檔、逐句、上下文確認後的翻譯方式。
- 先前 492 份已變更 NPC 腳本結構比對通過；跨檔回復後正在重新執行目前工作樹的結構與差異檢查。Git 顯示的 LF／CRLF 提示屬換行格式提醒，不等於腳本語法錯誤。


## NPC 城市腳本編碼稽核更正（夢羅克，2026-12-03）
- 更正先前稽核將 `npc/cities/morocc.txt` 列為 CP1252 跳過檔案的判斷：目前工作樹檔案實際可完整以 UTF-8 解碼（無 BOM），共 782 行；Git HEAD 原始版本則為 CP1252。
- 已確認目前 UTF-8 版本與 HEAD 原始版本行數相同，移除註解及字串內容後的可執行腳本結構逐行一致（717 個有效結構行）。
- 玩家可見對話的英文殘留候選已檢查；剩餘拉丁字母內容屬 NPC 顯示名稱、遊戲專有名詞或中英混合的繁體中文句子，未發現需整句翻譯的英文對話。
- 因此夢羅克不再列為編碼跳過項目；城市腳本 25／25 的翻譯狀態維持不變。尚未執行遊戲內 NPC 互動測試。
- 第二輪顯示名稱整理：將 9 種通用英文角色稱呼改為繁體中文，共 60 處；原始 UTF-8 檔案備份為 `build-validation/npc-translation-backups/morocc.txt.before-zh-labels-20261203.bak`。修改後仍為 782 行，遮罩字串與註解後的程式結構逐行一致，`git diff --check` 通過。


## NPC 職業腳本翻譯進度更新（超級初學者，2026-12-03）
- 完成 `npc/jobs/novice/supernovice.txt` 玩家可見文字繁體中文化，涵蓋超級初學者轉職資格、Tzerero 與 Esseray 對話、初學者協會背景、道具需求及卡普拉手推車租用服務。
- 保留 NPC 個人姓名、職業與技能識別、道具 ID、任務旗標、條件判斷、職業變更及服務費邏輯；一般角色標籤與選項文字已翻譯。
- 已建立原始檔備份：`build-validation/npc-translation-backups/supernovice.txt.before-zh-20261203.bak`。檔案維持 482 行，與 Git HEAD 的可執行結構逐行一致；英文對話候選掃描為 0，`git diff --check` 通過。
- `npc/jobs/` 翻譯進度更新為 19／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（神父，2026-12-03）
- 完成 `npc/jobs/2-1/priest.txt` 玩家可見文字繁體中文化，涵蓋神父轉職三項試煉、朝聖路線、精神訓練、誓約、主教與修道院 NPC 對話，以及惡魔誘惑與拒絕轉職的分支。
- 原始 HEAD 檔案為 CP1252 編碼，已依專案 UTF-8 規範轉為 UTF-8 無 BOM；原始位元組備份：`build-validation/npc-translation-backups/priest.txt.before-zh-20261203.bak`。
- 保留任務旗標、職業與技能識別、地圖座標、傳送、道具 ID、條件分支及轉職流程；1864 行行數不變，移除註解及字串後的可執行結構逐行一致。英文對話候選掃描為 0，`git diff --check` 通過。
- `npc/jobs/` 翻譯進度更新為 20／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（巫師，2026-12-03）
- 完成 `npc/jobs/2-1/wizard.txt` 玩家可見對話與測驗題目繁體中文化，涵蓋 Catherine 的申請流程、魔法道具收集、筆試提示、三屬性戰鬥測驗、Laurel 與 Raulel 的考驗，以及 Maria 的轉職協助對話。
- 保留技能名稱、道具名稱、魔物名稱、地圖／NPC 腳本標籤、網址、職業識別、任務條件、題目答案邏輯及傳送設定。原始檔 UTF-8 備份：`build-validation/npc-translation-backups/wizard.txt.before-zh-20261203.bak`。
- 1983 行行數不變，移除註解及字串後的可執行結構逐行一致；剩餘英文均為保留的遊戲專有名詞、選項內容或腳本標籤，未發現未翻譯的完整英文對話。
- `npc/jobs/` 翻譯進度更新為 21／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業腳本翻譯複查（跆拳道，2026-12-03）
- 複查 `npc/jobs/1-1e/taekwon.txt`：目前玩家可見對話與選項未發現完整英文殘留，維持繁體中文版本。
- 原始備份：`build-validation/npc-translation-backups/taekwon.txt.before-zh-20261203.bak`；418 行及可執行結構與 Git HEAD 一致，`git diff --check` 通過。
- `npc/jobs/` 完成翻譯及複查數更新為 22／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（鐵匠，2026-12-03）
- 完成 `npc/jobs/2-1/blacksmith.txt` 玩家可見對話、轉職流程、測驗題目、道具交付說明與地圖公告繁體中文化，涵蓋鐵匠公會申請、Geschupenschte 的材料收集與訂單、五位收件 NPC 的交貨流程，以及鐵匠知識測驗。
- 保留技能名稱、道具名稱、魔物名稱、NPC 個人姓名、地圖名稱、道具 ID、任務旗標、收據與物品數量檢查、傳送及測驗計分邏輯；原始 UTF-8 備份：`build-validation/npc-translation-backups/blacksmith.txt.before-zh-20261203.bak`。
- 1644 行行數不變，移除註解及字串後的可執行結構逐行一致；未翻譯的自然語句候選為 0，剩餘英文僅為遊戲專有名詞與腳本資源標籤。沒有空白 `mes` 語句。
- `npc/jobs/` 完成翻譯及複查數更新為 23／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（獵人，2026-12-03）
- 完成 `npc/jobs/2-1/hunter.txt` 玩家可見對話、獵人轉職面談、情境題、材料收集、測驗規則、逃脫場地提示、失敗／放棄流程及地圖公告繁體中文化。
- 保留技能名稱、道具名稱、魔物名稱、地圖與 NPC 專有名稱、任務旗標、指定魔物數量、測驗計時與傳送流程；原始 UTF-8 備份：`build-validation/npc-translation-backups/hunter.txt.before-zh-20261203.bak`。
- 1801 行行數不變，移除註解及字串後的可執行結構逐行一致；英文對話候選為 0，沒有空白 `mes` 語句，`git diff --check` 通過。
- `npc/jobs/` 完成翻譯及複查數更新為 24／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（騎士，2026-12-03）
- 完成 `npc/jobs/2-1/knight.txt` 玩家可見對話、騎士轉職流程、七名騎士的評核對話、忠誠與榮譽測驗、戰鬥知識問答、Amy 的騎士禮儀情境題、Sir Gray 的品格試煉，以及 Claymore 製作與購買說明。
- 保留騎士與劍士職業識別、技能名稱、武器與道具名稱、NPC 個人姓名、地圖名稱、任務條件、測驗順序、道具／金額檢查與轉職邏輯；原始 UTF-8 備份：`build-validation/npc-translation-backups/knight.txt.before-zh-20261203.bak`。
- 2507 行行數不變，移除註解及字串後的可執行結構逐行一致；未翻譯的自然英文對話候選為 0，剩餘英文為角色／地名、技能／武器名稱及腳本資源標籤。沒有空白 `mes` 語句。
- `npc/jobs/` 完成翻譯及複查數更新為 25／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（煉金術師，2026-12-03）
- 完成 `npc/jobs/2-2/alchemist.txt` 玩家可見對話、煉金術師聯盟申請與費用說明、Raspuchin 面談、數學題、藥水製作教學、Van Helmont／Molgenstein 訓練、文字謎題及 Juno 的 Bain／Bajin 實驗任務。
- 保留道具與化學物質名稱、NPC 姓名、技能／腳本識別、材料數量與條件、文字謎題字母及答案資料、任務旗標與流程。原始 UTF-8 備份：`build-validation/npc-translation-backups/alchemist.txt.before-zh-20261203.bak`。
- 原始檔中既有的 Lorem Ipsum 佔位段落與部分以問號呈現的損毀文字未擅自改寫；其餘自然英文對話候選為 0。2006 行行數不變，移除註解及字串後的可執行結構逐行一致，沒有空白 `mes` 語句。
- `npc/jobs/` 完成翻譯及複查數更新為 26／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（吟遊詩人，2026-12-03）
- 完成 `npc/jobs/2-2/bard.txt` 一般玩家對話、吟遊詩人轉職流程、花朵收集與辨識、Jack Frost 交友任務、歌曲演唱測驗、樹枝材料與轉職紀念品流程繁體中文化。
- 保留技能／道具名稱、NPC 與地名、任務條件、材料數量及轉職邏輯。原始 UTF-8 備份：`build-validation/npc-translation-backups/bard.txt.before-zh-20261203.bak`。
- 歌曲與詩歌段落保留原文，避免改寫受著作權保護的歌詞；其餘一般對話與選項已翻譯。953 行行數不變，移除註解及字串後的可執行結構逐行一致，沒有空白 `mes` 語句。
- `npc/jobs/` 完成翻譯及複查數更新為 27／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（十字軍，2026-12-03）
- 完成 `npc/jobs/2-2/crusader.txt` 玩家可見對話、聖戰背景、十字軍申請與資格檢查、Moorenak／Gabriel／Bliant 等考官試煉、不死系與惡魔系知識測驗、Rosary 與 Holy Water 要求，以及限時戰鬥測驗說明。
- 保留 NPC 姓名、地圖名稱、技能／道具／魔物／卡片名稱、任務條件、測驗題目答案資料、計時與傳送邏輯；原始 UTF-8 備份：`build-validation/npc-translation-backups/crusader.txt.before-zh-20261203.bak`。
- 1458 行行數不變，移除註解及字串後的可執行結構逐行一致；剩餘英文僅為測驗選項中的魔物、裝備、卡片及武器專有名稱。沒有空白 `mes` 語句。
- `npc/jobs/` 完成翻譯及複查數更新為 28／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（舞者，2026-12-03）
- 完成 `npc/jobs/2-2/dancer.txt` Comodo 舞蹈學校介紹、舞者申請與學費／材料清單、Bijou 面談、三組知識測驗、舞蹈測驗操作說明、等候室與節奏方向廣播、轉職及獎勵流程繁體中文化。
- 保留技能名稱、舞步名稱、道具／NPC／地圖名稱、任務旗標、測驗選項專有名詞、計分與舞蹈測驗控制流程；原始 UTF-8 備份：`build-validation/npc-translation-backups/dancer.txt.before-zh-20261203.bak`。
- 1404 行行數不變，移除註解及字串後的可執行結構逐行一致；剩餘英文僅為舞步、技能、道具、NPC／地名與腳本資源名稱。沒有空白 `mes` 語句；地圖廣播已繁體中文化。
- `npc/jobs/` 完成翻譯及複查數更新為 29／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（武僧，2026-12-03）
- 完成 `npc/jobs/2-2/monk.txt` 武僧修行理念、資格與技能點檢查、Touha／Tomoon／Boohae 等長老訓練、材料收集、誓詞問答、身體強化、蘑菇耐心測驗、馬拉松自制力測驗，以及靈魂迷宮戰鬥試煉繁體中文化。
- 保留技能／道具／魔物名稱、NPC 與地名、任務旗標、材料要求、測驗分流、計時與傳送流程；原始 UTF-8 備份：`build-validation/npc-translation-backups/monk.txt.before-zh-20261203.bak`。
- 拉丁祈禱文與引用誓詞保留原文；其餘自然英文對話與選項已翻譯。2626 行行數不變，移除註解及字串後的可執行結構逐行一致，沒有空白 `mes` 語句。
- `npc/jobs/` 完成翻譯及複查數更新為 30／33 份；尚未執行遊戲內 NPC 互動測試。


## NPC 職業轉職腳本翻譯進度更新（流氓，2026-12-03）
- 完成 `npc/jobs/2-2/rogue.txt` 流氓公會申請、Smith 的收費與材料測驗、推薦信流程、三名 Junior 考官的地點與密語任務、地下隧道試煉、怪物重置提示及流氓座右銘繁體中文化。
- 保留技能、裝備、魔物、卡片、NPC／地圖名稱，以及密語與密語拼字測驗的英文片段（這些字串是任務驗證內容，不可翻譯）；原始 UTF-8 備份：`build-validation/npc-translation-backups/rogue.txt.before-zh-20261203.bak`。
- 2035 行行數不變，移除註解及字串後的可執行結構逐行一致；剩餘英文僅為遊戲專有名稱、道具名稱與密語驗證資料。沒有空白 `mes` 語句。
- `npc/jobs/` 完成翻譯及複查數更新為 31／33 份；尚未執行遊戲內 NPC 互動測試。

## NPC 職業腳本翻譯完成（靈魂連結者，2026-12-03）
- 完成 `npc/jobs/2-2e/SoulLinker.txt` 玩家可見對話、靈魂連結者轉職流程、靈魂試煉、武僧／賢者／煉金術師靈魂對話，以及管理員重設提示繁體中文化。
- 保留 Maia／Maya 等角色姓名、正式道具名稱（3 Carat Diamond、Immortal Heart、Witherless Rose）、腳本識別字、事件標籤、地圖名稱、變數、技能點數檢查與轉職／傳送流程；通用靈魂角色標籤及選單文字已翻譯。
- 原始檔備份：`build-validation/npc-translation-backups/SoulLinker.txt.before-zh-20261203.bak`。
- 驗證結果：原始與修改後均為 712 行；移除字串及註解後的可執行結構逐行一致；剩餘拉丁字母內容僅為角色姓名、正式道具名稱、NPC 技術提示與顏色標記；`git diff --check` 通過。
- `npc/jobs/` 完成翻譯及複查數更新為 32／33 份；尚餘 `npc/jobs/2-1e/StarGladiator.txt`，尚未執行遊戲內 NPC 互動測試，未執行 Git Commit／Push。

## NPC 職業腳本翻譯完成（星帝，2026-12-03）
- 完成 `npc/jobs/2-1e/StarGladiator.txt` 玩家可見對話、跆拳道宗師轉職引導、自然元素收集、太陽／月亮／星辰三階段試煉、耐心與勇氣測驗、任務選單及返回城鎮提示繁體中文化。
- 已翻譯檔案標頭、版本紀錄及舊版更新註解；保留 Moohyun、Moogang、Beeryu、Daru、Cheehee、Phoenix 等角色姓名、地名、正式道具名稱（Rough Wind、Great Nature、Mystic Frozen、Flame Heart）、技能與職業識別、任務旗標、計分、座標、顏色標記及傳送流程。
- 原始檔備份：`build-validation/npc-translation-backups/StarGladiator.txt.before-zh-20261203.bak`。
- 驗證結果：原始與修改後均為 1,646 行；移除字串及註解後的可執行結構逐行一致；沒有空白 `mes` 語句；剩餘英文僅為角色姓名、正式道具名稱及必要遊戲專有名詞；`git diff --check` 通過。
- `npc/jobs/` 共 33／33 份職業腳本已完成繁體中文翻譯與複查。尚未執行遊戲內 NPC 互動測試，未執行 Git Commit／Push。

## NPC 活動腳本翻譯進度更新（Bossnia，2026-12-03）
- 完成 `npc/events/bossnia.txt` 玩家可見對話、Bossnia 危險區域介紹、入場次數與重置石費用說明、路線選單及傳送提示繁體中文化。
- 保留 Riss NPC 名稱、Bossnia 活動名稱、Reset Stone 正式道具名稱、Zeny 貨幣名稱、地圖識別字、座標及傳送流程。
- 原始檔備份：`build-validation/npc-translation-backups/bossnia.txt.before-zh-20261203.bak`；原始與修改後均為 317 行，移除字串及註解後的可執行結構逐行一致；`git diff --check` 通過。

- 完成 `npc/events/children_week.txt` 兒童週活動 NPC 對話、兒童藥水說明、材料兌換條件與選單翻譯；保留 Pandit NPC 名稱、Wedding Bouquet／Witherless Rose 正式道具名稱及 HP 顯示。備份：`build-validation/npc-translation-backups/children_week.txt.before-zh-20261203.bak`；86 行及可執行結構比對通過。
- 完成 `npc/events/dumplingfestival.txt` 端午節活動驅魔師對話、雄黃酒／驅魔草商店選單、數量限制與價格提示翻譯；保留 Bacsojin、Fahae 人名及正式貨幣／道具名稱。備份：`build-validation/npc-translation-backups/dumplingfestival.txt.before-zh-20261203.bak`；106 行及可執行結構比對通過。
- 完成 `npc/events/event_skill_reset.txt` 技能重置活動對話、BaseLv 條件、技能點數檢查、載具解除提示、費用公式及選單翻譯；保留 BaseLv／BaseLevel、HP、Falcon、PecoPeco、Zeny、動態變數與顏色代碼。原始備份：`build-validation/npc-translation-backups/event_skill_reset.txt.before-zh-20261203.bak`；109 行、可執行結構比對通過，`git diff --check` 通過。
- `npc/events/` 共有 36 份腳本，本輪完成數更新為 4／36；四份已處理檔案均通過 `git diff --check`，尚未執行活動遊戲流程測試。

## NPC 活動腳本翻譯進度補充（開齋節，2026-12-03）
- 完成 `npc/events/idul_fitri.txt` 開齋節活動對話、任務邀請、Ketupat Sayur 材料清單、料理製作音效及活動結束提示翻譯；保留 Idul Fitri 活動名稱與正式材料名稱。
- 原始備份：`build-validation/npc-translation-backups/idul_fitri.txt.before-zh-20261203.bak`；73 行、移除字串及註解後的可執行結構逐行一致；`git diff --check` 通過。
- `npc/events/` 共有 36 份腳本，本輪完成數更新為 5／36；五份已處理檔案均通過差異檢查，尚未執行活動遊戲流程測試。

## UTF-8 BOM 資料讀取與系統編碼初始化（2026-12-03）
- 已新增 `src/common/encoding.hpp`：辨識 UTF-8 BOM 後，透過 Windows `GetACP()` 自動取得系統 ANSI 字碼頁，將 BOM 標記的 UTF-8 內容轉換為伺服器初始化所使用的系統編碼；目前此電腦系統語言為 `zh-TW`，Windows ACP 為 `950`（Big5）。
- `src/common/database.cpp`：YAML 資料庫改用二進位讀取，辨識 UTF-8 BOM，轉換後交給 YAML 解析器。
- `src/map/npc.cpp`：NPC 腳本讀取器不再拒絕 UTF-8 BOM；載入時先轉換至系統 ACP，再交由既有腳本解析器處理。未帶 BOM 的舊編碼檔案維持原樣。
- 若 UTF-8 內容包含系統字碼頁無法表示的字元，載入會明確失敗並提示，不會靜默替換成問號。非 Windows 平台保留 UTF-8。
- 備份：`build-validation/encoding-bom-backups/`；驗證程式：`build-validation/encoding_bom_test.cpp`。
- 已使用 Visual Studio 2026 x64 編譯並執行編碼輔助程式，確認繁體中文字串 UTF-8 → ACP 950 → Unicode 往返一致，且 CP950 無法表示的 Emoji 會被安全拒絕；測試通過。`git diff --check` 通過。
- 已完成 VS2026 Release x64 `HadePanda.sln` 全方案建置；實際 YAML／NPC BOM 測試檔載入測試仍待執行。輔助程式測試與完整方案建置分別記錄，不混為一談。

## NPC 翻譯工作中斷排查補充（2026-12-03）
- 查明 PID 9360 與 16116 是 Desktop Commander 維持的 PowerShell 輸入／終端工作階段，程序仍回應且 CPU 使用量低，並非正在執行翻譯的卡死程序；未強制終止，避免破壞使用者工作階段。
- 前一輪多次遞迴掃描與大量終端輸出，加上遠端命令單次最多等待 3 秒，造成輸出被分段、看似停滯。後續改為單檔或小批次、短輸出、逐檔驗證，避免全目錄重複掃描。

## NPC 活動腳本翻譯進度補充（RWC 2011，2026-12-03）
- 完成 `npc/events/RWC_2011.txt` 新任特派員介紹、RWC 活動說明、Golden Poring 事件背景、RWC2011 藍色卡片收集任務、每日回報與任務選單翻譯。
- 保留 `[New Agent]`／`[RWC2011 Agent]` NPC 名稱、RWC2011 活動字樣、Blue 1 Card 道具名、Golden Poring 魔物名、Morocc／Midgard 地名、地圖生成點及怪物生成設定；原始備份：`build-validation/npc-translation-backups/RWC_2011.txt.before-zh-20261203.bak`。
- 驗證結果：535 行保持不變；忽略原始縮排差異後，可執行結構逐行一致；英文對話掃描只剩 RWC 活動專有名詞；`git diff --check` 通過。
- `npc/events/` 本輪完成 14／36 份腳本；尚未進行 RWC2011 卡片收集與每日任務實際遊戲測試。

## NPC 活動腳本翻譯進度補充（聖派翠克節，2026-12-03）
- 完成 `npc/events/StPatrick_2008.txt` O'Riley 尋寶故事、Firecracker 炸開藏寶處、蛇群偷竊族人錢幣、金／銀／銅錢幣兌換麥酒及活動選單翻譯。
- 保留 O'Riley the Leprechaun NPC 名稱、Firecracker 正式道具名稱、Golden／Silver／Bronze Coin 道具名稱、地圖與事件識別；原始備份：`build-validation/npc-translation-backups/StPatrick_2008.txt.before-zh-20261203.bak`。
- 驗證結果：717 行保持不變；移除字串及註解後，可執行結構逐行一致；一般英文對話候選清零（僅保留專有名稱）；`git diff --check` 通過。
- `npc/events/` 本輪完成 15／36 份腳本；尚未執行尋寶、爆竹開箱及錢幣兌換遊戲測試。

## NPC 活動腳本翻譯進度補充（2009 情人節，2026-12-03）
- 完成 `npc/events/valentinesday_2009.txt` Marco Bassinio 巧克力販售與禮盒包裝、包裝材料商人、情人節戒指製作、投票登記與男女得票領先者查詢，以及 Charles Orleans 巧克力製作劇情翻譯。
- 保留 Marco Bassinio／Charles Orleans 等 NPC 名稱、Packing Paper／Packing Ribbon／Box／Chocolates 等正式道具名稱、Kafra、Rune-Midgarts、Prontera 等專有名稱與 zeny 金額、投票變數；原始備份：`build-validation/npc-translation-backups/valentinesday_2009.txt.before-zh-20261203.bak`。
- 驗證結果：635 行保持不變；移除字串及註解後，可執行結構逐行一致；一般英文對話候選清零（僅保留 NPC／道具／地名及角色刻意使用的法語語句）；`git diff --check` 通過。
- `npc/events/` 本輪完成 16／36 份腳本；尚未執行巧克力購買、禮盒製作、投票及戒指兌換遊戲測試。

## UTF-8 BOM 支援：Visual Studio 全方案建置驗證（2026-12-03）
- 已實際使用 Visual Studio 2026 Community 的 MSBuild，對 `HadePanda.sln` 執行 `Release|x64` 全方案建置，最終退出碼 `0`，成功產出／更新 `login-server.exe`、`char-server.exe`、`map-server.exe`、`web-server.exe` 與 `mapcache.exe`。
- 建置紀錄：`build-validation/vs2026/actual-build-output-5.txt`；退出碼：`build-validation/vs2026/actual-build-exitcode-5.txt`（0）。
- 修正 `WIN32`／`_WIN32` 巨集相容與 NLS API 宣告順序後，編碼功能已通過實際專案編譯；並避免新增 `STRICT` 巨集重複定義警告。
- 建置仍有既有第三方 `libconfig` PDB 符號資訊 `LNK4020` 警告；本次無編譯錯誤，不能將此警告誤報為零警告建置。
- 本次當時僅記錄 VS2026 Release x64；後續 PRE／RE 與 Debug 組態改由 VS2026 單獨驗證，VS2019／VS2022 不在測試範圍。

## NPC 活動腳本翻譯進度補充（萬聖節 2013，2026-12-03）
- 完成 `npc/events/halloween_2013.txt` 棺材幽靈劇情、Niflheim 南瓜收集、Organic Pumpkin／Inorganic Pumpkin 交付、Chef Candycon 南瓜蛋糕任務及萬聖節祭典對話翻譯。
- 保留 Trick／Treat 角色稱呼、Niflheim／Midgard 地名、Chef Candycon／Hell／Kentucky 名稱、Organic Pumpkin／Inorganic Pumpkin 正式道具名稱、Jack'o lantern 名稱、怪物生成與任務物品 ID；原始備份：`build-validation/npc-translation-backups/halloween_2013.txt.before-zh-20261203.bak`。
- 驗證結果：1136 行保持不變；移除字串及註解後，可執行結構逐行一致；一般英文對話候選清零（保留專有名稱）；`git diff --check` 通過。
- `npc/events/` 本輪完成 17／36 份腳本；尚未執行南瓜收集、蛋糕交付與祭典任務遊戲測試。

## NPC 活動腳本編碼例外待處理（2008 聖誕節）
- `npc/events/christmas_2008.txt` 未直接修改：檔案主體可讀取，但包含 22 個非 UTF-8 位元組序列，集中在 `cutin` 的韓文客戶端資源名稱。這些位元組屬於資源識別字，不可直接轉碼或翻譯，以免破壞客戶端圖片引用。
- 後續需保留原始 `cutin` 資源位元組，分離處理 NPC 對話與資源名稱，再決定安全的檔案編碼；目前不列入已完成翻譯。

## NPC 活動腳本翻譯進度補充（2008 農曆新年，2026-12-03）
- 完成 `npc/events/lunar_2008.txt` Rice Mill Grandma 尋回 Rice Pouch、Sweet Rice 製作、母子交接、Mojji 年糕販售及新年寵物 Doll 對話翻譯。
- 保留 Rice Pouch／Sweet Rice／Mojji／New Year Doll 正式道具或魔物名稱、Kafra Service、zeny 金額及任務物品 ID；原始備份：`build-validation/npc-translation-backups/lunar_2008.txt.before-zh-20261203.bak`。
- 驗證結果：283 行保持不變；移除字串及註解後，可執行結構逐行一致；一般英文對話候選清零（僅保留正式名稱）；`git diff --check` 通過。
- `npc/events/` 本輪完成 18／36 份腳本；尚未執行 Rice Pouch 掉落、Sweet Rice 製作及 Mojji 販售遊戲測試。

## NPC 公會活動腳本翻譯進度補充（Morestone／Pierrot Pier，2026-12-03）
- 完成 `npc/events/gdevent_aru.txt` 與 `npc/events/gdevent_sch.txt` 的 Morestone 尋回 Pickaxe、Kublin 事件、公會神祕區域傳送、Gergath 授權驗證、Pierrot Pier 藏寶圖小遊戲及地圖公告翻譯。
- `gdevent_aru.txt` 與 `gdevent_sch.txt` 的 203 組對話／公告字串已逐一比對，兩檔共用相同文案；先完成 Aru 版本，再確認 Sch 版本的原始字串集合完全對應後，才逐字套用相同譯文，保留兩張地圖各自的 map ID。
- 保留 Morestone／Kublin／Gergath／Pierrot Pier／Pierrot Piere 名稱、Goblin／Pickaxe／Pierre's Treasure Boxes、Gravity／Mercury 公會名、Valfreyja／Nidhoggur 地名、Kafra Services、地圖公告指令與顏色碼；原始備份分別位於 `build-validation/npc-translation-backups/gdevent_aru.txt.before-zh-20261203.bak`、`gdevent_sch.txt.before-zh-20261203.bak`。
- 驗證結果：Aru 1539 行、Sch 1538 行均保持原行數；移除字串及註解後，可執行結構逐行一致；包含 `mapannounce` 的一般英文對話候選清零；兩檔 `git diff --check` 通過。
- `npc/events/` 本輪完成 20／36 份腳本；尚未執行公會傳送、授權驗證及藏寶圖活動遊戲測試。

## NPC 活動腳本翻譯進度補充（2010 復活節，2026-12-03）
- 完成 `npc/events/easter_2010.txt` Rina 詛咒解除、宣誓儀式、指定魔物狩獵、BGM 音樂線索尋找城市標記、Rina 的小夥伴蛋強化交易，以及 Prontera 大教堂附近的冒險者提示翻譯。
- 保留 Rina／Rina's Little Friend 名稱、DEVIRUCHI／WRAITH DEAD／DULLAHAN／NIGHTMARE TERROR 魔物識別、Egg／Light Granule／Pet Egg 道具名稱、BGM、Prontera／Cathedral 地名、Zeny 費用與色碼；原始備份：`build-validation/npc-translation-backups/easter_2010.txt.before-zh-20261203.bak`。
- 驗證結果：620 行保持不變；移除字串及註解後，可執行結構逐行一致；一般英文對話候選清零（僅保留正式名稱）；`git diff --check` 通過。
- `npc/events/` 本輪完成 21／36 份腳本；尚未執行詛咒解除、音樂線索、蛋強化及交易遊戲測試。

## NPC 活動腳本翻譯進度補充（God SE 祭典，2026-12-03）
- 完成 `npc/events/god_se_festival.txt` Juno／Rachel 祭典管理員、會長資格檢查、Valkyrie 聖花召喚儀式、十二輪召喚公告、活動開始倒數及管理選單翻譯。
- 保留 God SE、Valkyrie's Blessing／Valkyrie's Present／Valkyrie's Gift 魔物名稱、Wish Maiden／Rhehe／Reumimi NPC 名稱、Juno／Rachel 地名、Guild master 資格判斷、色碼與公會名稱動態組合；原始備份：`build-validation/npc-translation-backups/god_se_festival.txt.before-zh-20261203.bak`。
- 驗證結果：773 行保持不變；移除字串及註解後，可執行結構逐行一致；包含全域 `announce` 公告的一般英文對話候選清零；`git diff --check` 通過。
- `npc/events/` 本輪完成 22／36 份腳本；尚未執行公會會長權限、聖花召喚及十二輪公告遊戲測試。

## NPC 活動腳本翻譯進度補充（2006 萬聖節，2026-12-03）
- 完成 `npc/events/halloween_2006.txt` Jack 尋回 Pumpkin Mojo、Pumpkin-Head 帽子改造、Hoirin 特製 Pumpkin Pie、Chicken Masta 雞隻尋回與 Egg 交易、Loli Ruri 的 Niflheim 通行證對話翻譯。
- 保留 Pumpkin Mojo／Pumpkin-Head／Pumpkin／Pumpkin Pie／Egg 正式道具名稱、Jack／Halloween Jack／Delightful Lude／Hoirin／Devi／Loli Ruri／Chicken Masta 名稱、Kafra Service、Niflheim／Skelington Town 地名、Return 咒語及 zeny 金額；原始備份：`build-validation/npc-translation-backups/halloween_2006.txt.before-zh-20261203.bak`。
- 驗證結果：1406 行保持不變；移除字串及註解後，可執行結構逐行一致；一般英文對話候選清零（僅保留正式名稱與資源字串）；`git diff --check` 通過。
- `npc/events/` 本輪完成 23／36 份腳本；尚未執行 Pumpkin Mojo／帽子改造、Pumpkin Pie 製作、雞隻召回及 Niflheim 傳送遊戲測試。

## NPC 活動腳本翻譯進度補充（2008 紀念日，2026-12-03）
- 完成 `npc/events/MemorialDay_2008.txt` Mad Sago Lauds 毛巾製作、Towel of Memory 紀念旅程、Prontera 紀念碑文字、三批紀念材料收集、左右手禮物選擇及 Grast／Lauds 對話翻譯。
- 保留 Towel of Memory、Fabric／Fluff、Red Potion／Green Potion／Awakening Potion／Butterfly Wing、Trap／Yggdrasil Leaf／Blue Gemstone／Crystal Mirror／Meat／Carrot、Pet Incubator／Firecracker／Poring Doll／Bouquet 正式物品名稱、Grast／Lauds 人名、Prontera 地名及引用作者姓名；原始備份：`build-validation/npc-translation-backups/MemorialDay_2008.txt.before-zh-20261203.bak`。
- 驗證結果：430 行保持不變；移除字串及註解後，可執行結構逐行一致；一般英文對話候選清零（僅保留正式名稱）；`git diff --check` 通過。
- `npc/events/` 本輪完成 24／36 份腳本；尚未執行紀念材料收集、毛巾製作及紀念碑旅程遊戲測試。

## NPC 公會輔助腳本翻譯與檢查（2026-12-03）
- 完成 `npc/events/nguild/nguild_dunsw.txt` 考驗提示、`nguild_managers.txt` Kafra 人員聘用／解雇與寶藏室、`nguild_treas.txt` 寶箱公告、`nguild_warper.txt` 公會／初心者城堡傳送、`nguild_flags.txt` Rune-Midgarts 王國法令、`nguild_kafras.txt` 公會限定 Kafra 服務提示翻譯。
- `nguild_ev_agit.txt` 與 `nguild_guardians.txt` 已檢查：僅包含城戰設定／守護者資料，沒有玩家對話、選單或公告字串，無需翻譯。
- 保留 Kafra／Kafra Corporation／Kafra Staff Company、Contract With Kafra、Emergency Call、Emperium、Novice Castles、Prontera、Rune-Midgarts、公會名稱動態欄位、地圖 ID、技能與色碼；六份有修改的檔案均備份於 `build-validation/npc-translation-backups/`，檔名加上 `.before-zh-20261203.bak`。
- 驗證結果：六份修改檔案的行數不變，移除字串及註解後可執行結構逐行一致；玩家可見英文對話候選清零；兩份純設定檔確認沒有玩家對話；`git diff --check` 通過。
- `npc/events/` 本輪完成 32／36 份腳本；剩餘四份大型活動檔案：`christmas_2005.txt`、`christmas_2008.txt`、`christmas_2013.txt`、`easter_2008.txt`。其中 `christmas_2008.txt` 另有 CP949 `cutin` 資源字串，必須保留原始位元組後再處理。

## NPC 活動腳本翻譯進度補充（2013 聖誕節，2026-12-03）
- 完成 `npc/events/christmas_2013.txt` Singles Union Army 招募、Lutie 情侶拆散任務、點數計算、Raccoon Hooray 物品追回、聖誕節角色互動與惡魔／Succubus 劇情翻譯。
- 保留 Singles Union Army 組織名、Stolen Cookie／Stolen Candy／Bag Of Selling Goods 道具名稱、Raccoon Hooray 隊伍名稱、Cliff／Kwami／Willer／Rinka／Jee／Marty 人名、Lutie／Eclage／Umbala 地名、Succubus 魔物名稱及任務分數邏輯；原始備份：`build-validation/npc-translation-backups/christmas_2013.txt.before-zh-20261203.bak`。
- 驗證結果：1711 行保持不變；移除字串及註解後，可執行結構逐行一致；包含 NPC 對話與公告字串的一般英文候選清零（僅保留專有名稱及刻意保留的 Umbala 語音）；`git diff --check` 通過。
- `npc/events/` 本輪完成 33／36 份腳本；尚未執行 Singles Union Army 任務、點數計算與聖誕節活動遊戲測試。

## NPC 活動腳本翻譯進度補充（2008 復活節，2026-12-03）
- 完成 `npc/events/easter_2008.txt` Chicken Eggs 販售、Holy Eggs 製作、材料與數量檢查、復活英雄組織招募、33 個 Holy Eggs 任務、Payon／Izlude／礦坑／Glastheim 地點提示及復活儀式結果對話翻譯。
- 保留 Chicken Eggs／Holy Eggs／White Herb／Green Herb／Yellow Herb／Holy Water 等正式道具名稱、Prontera／Morocc／Payon Dungeon／Izlude／Glastheim 地名、Zeny 費用、任務數量、倉庫與背包判斷及色碼；原始備份：`build-validation/npc-translation-backups/easter_2008.txt.before-zh-20261203.bak`。
- 驗證結果：837 行保持不變；移除字串及註解後，可執行結構逐行一致；一般英文對話候選清零（僅保留道具／地名專有名稱的分段字串）；`git diff --check` 通過。
- `npc/events/` 本輪完成 34／36 份腳本；尚未執行 Holy Eggs 製作、組織招募、復活地點任務及實際復活儀式遊戲測試。

## NPC 活動腳本翻譯紀錄校正與編碼修復（2026-12-03）
- 已移除先前因終端輸入編碼而被寫成問號的重複進度段落，改以本節集中記錄；不再沿用那些錯誤的 6／36、7／36、9／36、12／36、13／36 中途數字。
- 重新複核並確認以下七份腳本：`whiteday.txt`（白色情人節糖果販售）、`valentinesday.txt`（情人節巧克力販售）、`valentinesday_2012.txt`（Love Flower 兌換與 +8 Cake Hat）、`twintowers.txt`（雙子塔傳送服務）、`halloween_2008.txt`（萬聖節活動規則與票券兌換）、`RWC_2012.txt`（紀念飾品鑽孔、附魔與重置）、`halloween_2009.txt`（南瓜帽、Trick or Treat 與魔物召喚）。
- 七份腳本均與原始備份逐行比較：行數一致、遮罩字串及註解後的可執行結構一致、UTF-8 無 BOM、沒有新增 ASCII 問號替代字元；`git diff --check` 通過。
- 修復終端輸入編碼造成的六處文字損壞：`halloween_2009.txt` 四處活動回應、`valentinesday_2012.txt` 一處 NPC 顯示名稱及一處問候語；修復後再次完成結構驗證。
- `npc/events/` 共 36 份腳本，目前已完成 36／36 份文字翻譯與結構檢查；尚未執行全部活動的遊戲內互動測試。
- 完成 `npc/events/nguild/nguild_guardians.txt` 四座城堡的守護者死亡地圖公告繁體中文化；保留城堡地圖、守護者種類、怪物 ID、座標、事件標籤及公會城堡資料檢查。原始備份：`build-validation/npc-translation-backups/nguild_guardians.txt.before-zh-20261203.bak`。
- 完成 `npc/events/christmas_2008.txt` 1,053 行的玩家可見對話與選單翻譯，共套用 248 組精確字串對照；保留 Jingle Bells 歌詞與遊戲正式道具、人名、地圖名稱。
- 檔案使用 UTF-8 BOM；三個韓文 CP949 `cutin` 客戶端資源名稱保留原始位元組，其餘文字由新的 NPC 載入轉碼器依系統 ACP 轉換。備份：`build-validation/npc-translation-backups/christmas_2008.txt.before-zh-20261203.bak`。
- 實際 BOM 檔案轉碼測試通過：確認「聖誕快樂！」轉成 CP950、三個 CP949 資源名稱完整保留，非 `cutin` 位置的非法編碼會被拒絕。
- 使用 Visual Studio 2026 Community 重建 `HadePanda.sln` `Release|x64` 全方案通過（退出碼 0）；編譯紀錄：`build-validation/vs2026-release-cutin-bom-solution.log`。未執行遊戲內實際 NPC 載入測試。

## NPC 任務腳本翻譯進度（2026-12-03）
- `npc/quests/` 共 86 份腳本；目前已完成 9／86 份逐檔翻譯與結構驗證。其他工作樹中已修改的檔案尚未逐份複核，暫不直接計入完成數。
- `mage_solution.txt`：溶液販售、50 Zeny 收費與 Empty Test Tube 容器檢查對話及選單（ 57 行，8 組翻譯）。
- `mrsmile.txt`：Mr. Smile 全國活動介紹、材料需求、Tristram the 3rd 王國公告與微笑宣傳對話（ 111 行，40 組翻譯）。
- `quests_aldebaran.txt`：神秘帽子商人的身分謎題、四種帽子材料清單與交付對話（ 111 行，21 組翻譯）。保留正式道具名稱、Payon 地名與 Zeny。
- `seals/seal_status.txt`：神器封印狀態、出現階段、各封印完成狀態訊息翻譯（ 52 行，15 組翻譯）；保留 Sleipnir、Megingjard、Brisingamen、Mjolnir 名稱及所有狀態判斷變數。
- `skills/acolyte_skills.txt`：服事的 Holy Light 隱藏技能說明、Opal／Crystal Blue／Rosary 材料與職業等級條件（ 121 行，55 組翻譯）。
- `skills/mage_skills.txt`：魔法師 Energy Coat 隱藏技能、施法材料、習得條件與覺醒儀式對話（ 169 行，81 組翻譯）。保留 Energy Coat、Mana Shield、Metal Armor 技能名稱、Geffen 地名與道具名稱。
- `skills/archer_skills.txt`：Roberto 與 Jason 的箭矢製作教學、Arrow Repel 技能說明、修習條件與所需材料（ 282 行，147 組翻譯）；保留技能名稱、Payon／Morocc 地名與所有道具名稱。
- `skills/wizard_skills.txt`：Meow 與 Simon 的 Sight Blaster 技能重學、Wizard 公會教學、Push Back 近戰擊退原理與魔法石材料清單（ 450 行，248 組字串翻譯）；保留 Sight Blaster、Fire Wall、Fire Bolt、Push Back 等技能名稱及道具名稱。
- `skills/monk_skills.txt`：Spiritual Bestowment 與 Excruciating Palm 技能訓練、無私理念、穴位按壓教學、Mandragoras 狩獵條件與技能效果說明（ 450 行，240 組字串翻譯）；保留技能、魔物、道具與戰鬥參數名稱。
- 九份腳本均已建立原始備份；行數不變、移除字串及註解後的可執行結構逐行一致，`git diff --check` 通過。尚未執行遊戲內 NPC 互動測試。

## NPC 任務腳本翻譯進度補充（盜賊技能，2026-12-03）
- 完成 `npc/quests/skills/thief_skills.txt` 盜賊技能教學、Sand Attack 材料收集與皮革袋製作、Back Slide 訓練、Find Stone／Stone Fling 技能介紹與測驗、職業等級限制及獎勵對話翻譯。
- 套用 284 組經檢查的片語翻譯，涵蓋 305 處替換；另修正一組字串前後空白差異與一處翻譯資料殘缺字元。保留 Sand Attack／Back Slide／Find Stone／Stone Fling 技能選項、Alcouskou／RuRumuni NPC 名稱、Payon／Morocc 地名、Fine Grit／Leather Bag of Infinity／Grasshopper's Leg 等道具名稱、Zeny、道具 ID、技能變數與職業判斷。
- 原始備份：`build-validation/npc-translation-backups/thief_skills.txt.before-zh-20261203.bak`。驗證結果：517 行保持不變；移除字串及註解後可執行結構逐行一致；檔案為 UTF-8 無 BOM；剩餘英文均為技能、道具、地名、NPC 或職業正式名稱；`git diff --check` 通過。
- `npc/quests/` 任務腳本進度更新為 10／86；尚未進行遊戲內 NPC 對話、材料扣除、技能學習與職業條件實測。
## UTF-8 BOM 共用讀取器與建置驗證（2026-12-03）
- 新增共用函式 `hadepanda_utf8_bom_to_system_encoding`，集中處理 UTF-8 BOM 偵測、移除與轉碼；未帶 BOM 的既有資料檔維持原始位元組。
- YAML 資料庫與 NPC 腳本載入器均改用共用函式；Windows 依 `GetACP()` 自動取得目前系統 ANSI 字碼頁。此電腦目前為 `zh-TW / ACP 950`。
- NPC 腳本轉碼保留經驗證的舊式 CP949 `cutin` 資源名稱；非 Windows 平台保留 UTF-8。
- `build-validation/encoding_bom_test.cpp` 已以 Visual Studio 2026 x64 編譯並執行通過；`common` 與 `map-server` 的 `Release|x64` 重新建置成功。建置紀錄：`build-validation/vs2026/encoding-bom-mapserver-build-final.log`。
- 尚未在其他 Windows ACP 地區實機測試，也尚未執行遊戲內 NPC／YAML 載入畫面驗證。

## NPC 任務腳本翻譯進度補充（刺客技能，2026-12-03）
- 完成 `npc/quests/skills/assassin_skills.txt` Killtin 的 Venom Knife 教學、Sonic Blow 強化與 Sonic Acceleration 說明，以及 Esmille 的 Sonic Acceleration 訓練、資格任務、Sphinx／Pyramids 寶物探索與 NPC 對話選單翻譯。
- 建立 385 組精確片語翻譯，涵蓋重複出現的教學對話與探索提示；保留 Killtin／Esmille NPC 名稱、Assassin Cross 職業名稱、Venom Knife／Sonic Blow／Sonic Acceleration／Envenom 技能名稱、Sapphire／Ruby／Aquamarine 道具名稱、Sphinx／Pyramids 地圖名稱、動態玩家名稱與任務條件。
- 原始備份：`build-validation/npc-translation-backups/assassin_skills.txt.before-zh-20261203.bak`。驗證結果：1001 行保持不變；移除字串及註解後的可執行結構逐行一致；`git diff --check` 通過。
- `npc/quests/` 任務腳本進度更新為 11／86；尚未執行遊戲內 Venom Knife／Sonic Acceleration 技能教學、寶物探索與獎勵任務測試。

## NPC 任務腳本翻譯進度補充（祭司技能，2026-12-03）
- 完成 `npc/quests/skills/priest_skills.txt` Sister Linus 的 Redemptio 技能教學、犧牲生命復活隊伍成員的技能說明、Margaretha Sorin 背景故事、Glast Heim 遠征回憶、Lighthalzen 任務提示、學習前置條件與材料消耗提示翻譯。
- 建立 186 組精確片語翻譯；保留 Sister Linus／Margaretha Sorin 人名、Redemptio／Resurrection 技能名稱、Priest／Acolyte／High Priest 職業名稱、Prontera／Glast Heim／Lighthalzen／Schwarzwald Republic 地名、Wanderers 魔物名稱、Yggdrasil Leaf／Holy Water／Blue Gemstone 道具名稱，以及動態玩家名稱與技能條件。
- 原始備份：`build-validation/npc-translation-backups/priest_skills.txt.before-zh-20261203.bak`。驗證結果：378 行保持不變；移除字串及註解後的可執行結構逐行一致；檔案為 UTF-8 無 BOM；一般英文對話與選單已翻譯；`git diff --check` 通過。
- `npc/quests/` 任務腳本進度更新為 12／86；尚未執行遊戲內 Redemptio 學習、材料扣除、成功／失敗機率及復活隊伍成員實測。

## NPC 任務腳本翻譯進度補充（獵人技能，2026-12-03）
- 完成 `npc/quests/skills/hunter_skills.txt` Arpesto 與 Reidin Corse 的 Phantasmic Arrow／Emergency Arrow 技能教學、技能名稱笑談、材料與學費要求、Hunter／Sniper 資格判斷，以及 NPC 對話與音效翻譯。
- 建立 191 組精確片語翻譯；保留 Arpesto／Reidin Corse NPC 名稱、Phantasmic Arrow／Emergency Arrow 技能名稱、Archer／Hunter／Sniper 職業名稱、Medusa／Eddga 魔物名稱、Cursed Ruby／Pet Food／Harpy Feather 道具名稱及 Falcon 寵物識別。
- 原始備份：`build-validation/npc-translation-backups/hunter_skills.txt.before-zh-20261203.bak`。驗證結果：377 行保持不變；移除字串及註解後的可執行結構逐行一致；剩餘英文為正式名稱與技能吟唱音節；`git diff --check` 通過。
- `npc/quests/` 任務腳本進度更新為 13／86；尚未執行遊戲內 Phantasmic Arrow／Emergency Arrow 學習、材料扣除與技能效果測試。

## NPC 任務腳本翻譯進度補充（劍士技能，2026-12-03）
- 完成 `npc/quests/skills/swordman_skills.txt` De Thomas Carlos 的 Body Movin'／HP Recovery While Moving 技能教學、盔甲與材料要求；Leon 的 Fatal Blow／Bash 昏眩技能介紹與壽司教學；Juan 的 Auto Berserk／Berserk 技能說明、限制條件及材料清單翻譯。
- 建立 212 組精確片語翻譯；保留 De Thomas Carlos／Leon／Juan NPC 名稱、Body Movin'／HP Recovery While Moving／Fatal Blow／Bash／Auto Berserk／Berserk 技能名稱、Prontera 地名、Empty Bottle／Moth Wing／Fire Arrow／Silver Arrow／Banana Juice／Tentacle／Royal Jelly／Powder of Butterfly／Horrendous Mouth／Decayed Nail／Honey 道具名稱，以及職業與 Provoke 判斷。
- 原始備份：`build-validation/npc-translation-backups/swordman_skills.txt.before-zh-20261203.bak`。驗證結果：487 行保持不變；移除字串及註解後的可執行結構逐行一致；一般英文對話、選單及停用的舊對話註解均已翻譯；`git diff --check` 通過。
- `npc/quests/` 任務腳本進度更新為 14／86；尚未執行遊戲內 Body Movin'、Fatal Blow、Auto Berserk 技能學習與效果測試。

## UTF-8 資料檔自動辨識與系統編碼轉換（2026-12-03）
- 修正先前僅辨識 UTF-8 BOM 的限制；共用函式已更名為 `hadepanda_utf8_data_to_system_encoding`，可處理 UTF-8 BOM 與無 BOM 資料。
- 有 BOM 時以 BOM 作為明確格式標記：移除 BOM 並轉換至 Windows `GetACP()` 所回報的系統 ANSI 字碼頁；若 UTF-8 無效或字元無法由目標字碼頁表示，拒絕載入，避免靜默替換成問號。這裡依據的是 Windows「非 Unicode 程式的語言／系統地區設定」所對應的 ANSI 字碼頁，不是單純依 Windows 顯示介面語言判斷。
- 無 BOM 時先以嚴格 UTF-8 規則驗證；有效 UTF-8 才轉換，無效序列則視為既有 Big5／CP949 等舊式編碼資料並保留原始位元組。無法只靠位元組百分之百辨識所有歷史字碼頁，因此不對無 BOM 的舊式資料猜測或強制轉碼。
- YAML 資料庫載入器與 NPC 腳本載入器均使用新函式；NPC 腳本另保留有效的舊式 CP949 `cutin` 資源名稱。非 Windows 平台維持 UTF-8 原始資料。
- `build-validation/encoding_bom_test.cpp` 已補上無 BOM UTF-8 轉碼、舊式 CP949 位元組保留、無 BOM NPC 腳本混合 UTF-8／CP949 資源名稱等測試；Visual Studio 2026 x64 編譯及執行通過，測試環境 `ACP=950`。
- HadePanda `map-server` 已使用 Visual Studio 2026 執行 `Release|x64` 完整重新建置，並在函式重新命名後再次增量建置；兩次退出碼均為 0。紀錄：`build-validation/vs2026/utf8-no-bom-mapserver-rebuild.log`、`build-validation/vs2026/utf8-data-reader-mapserver-build-final.log`。
- 尚未在其他 Windows 系統字碼頁環境實機測試，也尚未執行遊戲內載入不同編碼 YAML／NPC 檔案的完整驗證。

## UTF-8 全資料檔與 Unicode 內部處理：覆蓋盤點（2026-12-03）
- 已檢查目前未提交的 src/common/encoding.hpp、src/common/database.cpp 與 src/map/npc.cpp：目前共用轉換器已接入 YAML 資料庫與 NPC 腳本，支援 UTF-8 BOM／無 BOM 的嚴格辨識，並將可辨識的 UTF-8 轉成 Windows GetACP()；舊式非 UTF-8 位元組會保留。
- 目前尚未達成「所有支援資料檔自動辨識」：sv_readdb() 的 TXT／CSV 類資料表仍直接使用 fopen／fgets；GRF 資源文字表、地圖索引及多個服務設定檔也有各自的讀取入口，尚未全部接入共用讀取流程。
- 目前尚未達成「內部統一使用 Unicode」：現有轉換器的主要輸出仍是 Windows ACP 位元組，並非統一的 UTF-8／Unicode 內部表示。不能把目前 YAML／NPC 的 BOM 支援誤標為完整 Unicode 架構。
- 下一階段先建立共用二進位讀取與編碼辨識層，盤點並分批接入 TXT 資料表、GRF 文字資源及設定檔；解析器內部逐步統一 UTF-8／Unicode，僅在舊介面或客戶端封包邊界依需求轉碼。
- 相容性原則：不猜測無 BOM 的舊式編碼、不破壞 CP949 等資源識別字、不修改腳本指令／欄位／SQL 識別碼；每批均需保留備份、驗證解析結構並執行 Visual Studio 建置及實際載入測試。
- 本次為唯讀盤點與進度記錄；尚未修改其他資料讀取器，未執行 Git Commit 或 Push。


## 共用文字檔讀取器第一批接入（2026-12-03）
- 新增 `hadepanda_read_text_file()`：以二進位方式讀取完整文字檔，再交由共用 UTF-8 BOM／無 BOM 辨識及既有相容轉換器處理。
- YAML 資料庫讀取（`src/common/database.cpp`）已改用共用讀取器，不再維護另一套獨立檔案讀取與編碼轉換流程。
- TXT／CSV 資料表入口（`sv_readdb()`，位於 `src/common/strlib.cpp`）已改用共用讀取器；保留原有欄位回呼、欄位數限制、最大資料筆數與舊式長行分塊行為。
- Windows ACP=950 實測：UTF-8 BOM、無 BOM UTF-8、非 UTF-8 舊式位元組保留、BOM 標記但內容無效的 UTF-8 拒絕讀取，測試程式輸出 `SHARED_TEXT_READER_PASS ACP=950`。
- Visual Studio 2026 Release x64：`common` 專案已成功編譯；整合方案中的 `map-server` 仍在本批次重新建置驗證中。直接呼叫單一 vcxproj 的方式缺少方案產生的相依 include 路徑，該次失敗不作為程式碼建置結果；正式驗證改由 Visual Studio 方案建置。
- 限制仍存在：現有解析器收到的仍是系統 ACP 位元組，這是舊介面相容層，尚未完成「內部統一 Unicode」；GRF 文字資源、各服務設定檔及其他自行開檔的資料入口尚未全部接入。
- 尚未宣告全資料檔支援完成；未執行 Git Commit／Push，其他使用者未提交的翻譯、SQL 與設定修改均予以保留。


- 本次編碼／建置驗證只以 Visual Studio 2026 為準；舊版 Visual Studio 不列入相容性矩陣。


- 完整方案重建更新：Visual Studio 2026 Release x64 已完成完整重建，11 個專案成功、0 個失敗，包含 common、map-server、char-server、login-server、web-server 與 mapcache；方案建置結束碼為 0。建置期間另出現 login-server 專案對缺少的 `serv.bat` 發出 MSB3061 警告，雖未阻止本次建置，但應另行修正安裝／複製目標檔案設定。
- 設定檔讀取：`conf_read_file()` 已改用共用讀取器載入文字，再交給 libconfig 的 `config_read_string()` 解析；已由完整方案重建涵蓋 common 與各服務程式的編譯連結。


## 共用文字檔讀取器第二、三批接入（2026-12-03）
- `conf_read_file()`：libconfig 設定檔統一先經共用二進位讀取與編碼辨識，再使用 `config_read_string()` 解析；已涵蓋使用此入口的服務設定。
- `grfio_init()`：GRF 清單／資料目錄設定改用共用讀取器。
- `grfio_resourcecheck()`：本機及 GRF 內的 `resnametable.txt` 均先做 UTF-8 辨識與相容轉換，再解析資源名稱；GRF 其他二進位資源仍維持原始位元組，不做文字轉換。
- `mapindex_init()`：主地圖索引及匯入地圖索引改用共用讀取器。
- `_msg_config_read()`：伺服器訊息表改用共用讀取器，保留 import 遞迴及訊息 ID 對應。
- 第二批 VS2026 Release x64 方案建置：7 個專案成功、0 個失敗、4 個最新；第三批同組態方案建置亦為 7 個成功、0 個失敗、4 個最新，map-server.exe 已由 dumpbin 確認為 x64 PE 執行檔。
- 目前仍是舊式 char／ACP 解析介面的相容轉換，尚未完成全程 Unicode；其他自訂設定解析器、MOTD、個別服務文字檔及 NPC／腳本之外的資料入口仍需逐一盤點接入。


## 自訂設定解析器接入及建置驗證（2026-12-03）
- `socket_config_read()`、`Sql_inter_server_read()`、`script_config_read()`、`web_config_read()` 與 `inter_config_read()` 已改用共用文字讀取器；保留原本設定鍵解析及 import 遞迴。
- Windows NLS 標頭相容性修正：處理先前 `NONLS` 狀態下已設定 `_WINNLS_` include guard，導致 Unity Build 中 NLS API 宣告不可見的問題。修正後共用讀取器可在不同 Unity 翻譯單元包含順序下使用。
- VS2026 Release x64 方案建置：7 個專案成功、0 個失敗、4 個最新，結束碼 0；包含 common-minicore、common、mapcache、web-server、map-server、char-server、login-server。
- 共用讀取器獨立測試再次通過：UTF-8 BOM／無 BOM、ACP=950、舊式非 UTF-8 位元組保留及無效 BOM UTF-8 拒絕讀取。
- 尚未接入：battle.conf、char/login 本機設定、MOTD、部分自訂設定及其他文字資料入口。內部統一 Unicode 尚未完成，現有 char-based 解析器仍使用 ACP 相容表示。


- 戰鬥設定：`battle_config_read()`（battle.conf 及其 import 檔）已接入共用讀取器，保留預設值、遞迴匯入及設定值解析；VS2026 Release x64 的 map-server 專案建置成功，0 失敗、10 個專案最新，結束碼 0。


## 更多服務設定與地圖清單接入（2026-12-03）
- `char_lan_config_read()`、`char_sql_config_read()`、`char_config_read()`、`login_lan_config_read()`、`login_config_read()`：角色／登入伺服器 LAN、資料庫表名及主要設定檔改用共用讀取器。
- `pc_read_motd()` 與 `@gmotd`：公告文字改用共用讀取器，UTF-8 BOM 會在進入公告解析前移除。
- `inter_config_read()`（角色伺服器）、`log_config_read()`、`map_config_read()`、`map_reloadnpc_sub()`、`inter_config_read()`（地圖伺服器）：資料庫、日誌、地圖設定及 NPC 腳本清單改用共用讀取器，保留原本 import／遞迴解析。
- `MapcacheTool::initialize()`：地圖清單檔改用共用讀取器；地圖快取本體仍維持二進位讀寫。
- VS2026 Release x64：角色／登入／地圖服務設定及 MOTD 批次建置成功；地圖設定／NPC 清單／資料庫設定批次的 map-server 與 char-server 成功，mapcache 修正後單獨重建成功（1 成功、0 失敗、10 最新），結束碼 0。
- `git diff --check` 通過；尚未提交 Git。尚有部分讀取入口待確認，其中 SVN／Git 中繼資料、GeoIP、GRF／地圖快取、圖片及日誌為二進位或輸出用途，不應套用文字轉碼；仍需繼續確認其餘真正的文字資料入口。


- 最新一批接入：角色伺服器 `inter_config_read()`、地圖伺服器 `log_config_read()`、`map_config_read()`、`map_reloadnpc_sub()`、地圖端 `inter_config_read()`，以及 `MapcacheTool::initialize()` 的地圖清單文字檔均已改用共用讀取器。
- VS2026 Release x64：char-server、map-server 已成功建置；mapcache 首次編譯發現缺少字串複製函式及舊 FILE 指標殘留，已修正後 mapcache 專案重建成功（1 成功、0 失敗、10 最新），結束碼 0。
- 特別保留未改動：`db/translated/database_*.lua` 是依語言分別使用 UTF-8、CP1251、CP1252、GBK、TIS-620 的翻譯資料，不能直接套用 Windows ACP 共用轉換器；必須在後續 Unicode 階段依檔案語系正確解碼，避免破壞俄文、簡體中文及泰文。


- 最終整合確認：Visual Studio 2026 Release x64 完整方案檢查結果為 0 個需重建、0 個失敗、11 個專案皆為最新；方案結束碼 0。這是增量確認，前述各批次已實際編譯的專案仍以各自建置紀錄為準。
- 文字讀取器盤點剩餘項目：一般資料／設定檔的主要讀取入口已接入；目前明確保留的語系專屬文字例外為 `db/translated/database_*.lua`。其他掃描到的直接檔案操作主要是 GeoIP、GRF、地圖資料、快取、圖片、SVN／Git 中繼資料、主控台輸入或日誌輸出等二進位／非資料文字用途。
- 全程 Unicode、語系專屬翻譯檔解碼、實際伺服器載入測試、VS2019／VS2022 與 Debug／PRE／RE 矩陣仍未完成；不可標示為最終完成。


## Unicode 文字檔解碼層第一階段（2026-12-03）
- 在 `src/common/encoding.hpp` 新增明確來源碼頁解碼介面：`hadepanda_codepage_to_utf8()`、`hadepanda_utf8_to_codepage()`、`hadepanda_text_to_utf8()`、`hadepanda_read_text_file_utf8()`。新介面以 UTF-8 作為內部文字表示，不依賴 Windows ACP；原有轉成系統 ANSI 的相容讀取器保持不變，避免一次改動所有既有 `char*` 解析器。
- 新增語系碼頁名稱對照：UTF-8、CP1251、CP1252、GBK/CP936、TIS-620/Windows-874、CP949、Big5/CP950。UTF-8 BOM 優先於呼叫端指定碼頁；無 BOM 時由呼叫端明確提供來源碼頁，避免錯把語系檔當成 Windows 系統語系。
- Windows 解碼採用 Windows NLS API；舊碼頁輸入會進行往返位元組驗證，拒絕無法無損還原的資料；UTF-8 轉舊碼頁時不允許最佳近似或以問號取代不可表示字元。非 Windows 平台目前只直接接受 UTF-8，尚未接入 iconv 等舊碼頁轉換器。
- 擴充 `build-validation/encoding_bom_test.cpp`：已實測 CP1251 俄文、CP1252 西文、GBK 簡體中文、TIS-620 泰文、UTF-8 BOM 優先規則、不可表示字元拒絕，以及指定 CP1251 來源碼頁的實際檔案讀取。Visual Studio 2026 x64 編譯並執行通過，輸出 `UTF8_DATA_FILE_TO_SYSTEM_ENCODING_PASS ACP=950`，退出碼 0。
- Visual Studio 2026 `Release|x64` 已對 `HadePanda.sln` 執行完整 `/Rebuild`：11 個專案成功、0 失敗、退出碼 0。建置紀錄：`build-validation/vs2026/unicode-reader-release.log`。
- 目前完成的是 UTF-8 原生解碼基礎設施與獨立測試，尚未把所有資料庫、NPC、腳本、設定檔與封包輸出改成 UTF-8 端到端流程；舊解析器仍使用相容層。`db/translated/database_*.lua` 語系檔尚未接入新介面，需在確認客戶端封包字元集與翻譯 API 輸入／輸出邊界後再整合，不能直接把 UTF-8 字串送入既有客戶端封包。尚未執行遊戲伺服器載入測試，也未執行 VS2019／VS2022 或 Debug／PRE／RE 完整矩陣。
- 本批未建立 Git Commit 或 Push；其他未提交 NPC 翻譯、設定與 SQL 變更均保留。
- 補充碼頁測試：CP949 韓文與 Big5 繁體中文亦已完成解碼／往返編碼驗證，Visual Studio 2026 x64 測試退出碼 0；目前測試機 Windows ACP 為 950。

## NPC 外語對話自動翻譯為繁體中文（2026-12-03）
- 將原本依玩家 `@langtype` 選擇目標語言的翻譯功能調整為固定目標 `zh-TW`；玩家語系設定不再改變 NPC 翻譯目標。
- `src/config/core.hpp` 已啟用 `TRANSLATION_API`，使用 Python 3 執行 `tools/translator.py`。
- 翻譯器改用來源語言自動偵測（Google Translate `auto`），輸出固定 UTF-8 繁體中文；保留部分 HTML 標記及色碼，翻譯失敗時回退原文。
- C++ 呼叫以 Base64 傳遞 UTF-8 對話文字，避免命令列引號、特殊字元及系統 ACP 造成參數損壞；翻譯結果在送入封包前保持字串生命週期有效。
- 快取改為單一 `db/translated/database_zh-TW.lua`，以 UTF-8 儲存；快取存取加入互斥鎖，僅保存成功翻譯，失敗的原文回退不會寫入永久快取。
- 新增 `tools/requirements-translation.txt`，安裝方式：`python -m pip install --user -r tools/requirements-translation.txt`。目前開發電腦已安裝 `deep-translator 1.11.4`。
- Google 翻譯服務需要網路；未命中快取的 NPC 對話會送往 Google 翻譯服務。服務失敗會顯示原文，不應阻止 NPC 對話。
- 初次即時連線測試遇到 Google 服務的請求頻率限制；翻譯器已加入最多三次退避重試，仍需再次實測成功回傳。
- 本次 Visual Studio 2026 `Release|x64` 完整方案重建正在執行，結果待建置日誌確認；尚未進行遊戲內 NPC 對話、選單及斷線／關機期間的執行緒安全測試。
- 原有其他語言翻譯快取檔暫時保留，不載入、不刪除，避免誤刪使用者資料；新功能只讀寫繁體中文快取。
- 本批未執行 Git Commit／Push；既有其他未提交修改均予以保留。

## 開機端語系鎖定繁體中文（2026-12-03）
- 將原核心的第 5 個語系識別由簡體中文代碼 `chn` 改為繁體中文代碼 `twn`，顯示名稱改為「繁體中文（TWN）」；沿用既有 `conf/msg_conf/map_msg_chn.conf`，該檔目前內容已是繁體中文，不另複製或刪除資料。
- 預設僅啟用 `LANG_TWN`；`@langtype` 不再列出英文、簡體中文或其他語系，也不接受切換到英文。玩家舊帳號的預設／不支援語系會在登入時轉為繁體中文（索引 4），並寫回帳號設定。
- 英文訊息表仍作為內部缺漏訊息的備援來源載入，不代表玩家可選英文；其他語言訊息檔與舊翻譯快取暫時保留但不啟用，以避免刪除原始資料。
- NPC 外語翻譯仍固定使用 `zh-TW`，與玩家語系切換完全分離；選單冒號分隔符、HTML 標記及色碼由翻譯器保留。
- 本批程式碼已加入全域請求節流（至少間隔 300 毫秒）及最多三次退避重試，降低 Google 翻譯服務請求頻率限制造成的失敗。
- Visual Studio 2026 `Release|x64` 的 map-server 重新建置正在進行，待確認日誌後更新結果；尚未完成遊戲內登入、`@langtype`、NPC 對話與選單實測。

- 執行緒安全補強：翻譯背景工作不再保存或存取玩家工作階段指標；背景執行緒只處理文字並將結果放入佇列，由 map-server 主執行緒計時器依玩家區塊 ID、角色 ID、帳號 ID 確認仍是同一連線後才更新 NPC 對話。玩家登出或工作階段失效時會丟棄結果；關閉時會清除計時器。
- 外部翻譯範圍限定為 NPC 對話與 NPC 選單；玩家廣播／聊天訊息不會送往 Google 翻譯服務。
- 翻譯器會保留 HTML 標記、色碼、選單冒號、管線分隔符及換行，避免翻譯後破壞 NPC 選單與快取檔案格式。

- 翻譯服務實測更新：Python 套件可正常載入，`zh-TW` 目標語言受支援，格式保護測試通過；但對 Google 翻譯公開網頁端點的即時請求仍回覆「Too many requests」，三次退避重試後仍未取得翻譯。這是服務端限流，不是已通過的翻譯測試；目前失敗時會保留 NPC 原文。此套件使用 Google 翻譯公開網頁端點，並非 Google Cloud Translation 正式 API。

- 編碼邊界補強：NPC 腳本執行期的 ACP 字串會先依 Windows `GetACP()` 轉成 UTF-8，再傳給 Python／Google 翻譯；譯文回傳後嚴格轉回系統 ACP，無法表示的字元會回退原文。翻譯快取的原文鍵與譯文內容均轉為 UTF-8 儲存，讀取命中時再轉回 ACP，避免 Big5／CP950 與 UTF-8 混用。
- 快取欄位會跳脫反斜線、管線符號與換行，確保每筆 NPC 原文／譯文固定儲存在單一資料列，載入時再還原原始字元；避免多行對話或選單分隔符破壞快取格式。
- 最終建置驗證：Visual Studio 2026 `Release|x64` 的 map-server 專案重新建置成功，4 個專案成功、0 失敗、結束碼 0；接著整份 `HadePanda.sln` 執行增量建置檢查，5 個專案成功、0 失敗、6 個最新、結束碼 0。連結階段仍有既有的 `LNK4020` 共用 PDB 不匹配警告，但沒有阻止建置。
- Python 翻譯器語法、HTML／色碼／選單分隔符／換行保留測試通過；Google 即時翻譯服務仍被限流，因此尚未完成成功譯文的端到端實測，也尚未進行伺服器執行期 NPC 對話測試。
- 編碼回歸測試：重新執行 `build-validation/encoding_bom_test.exe`，輸出 `UTF8_DATA_FILE_TO_SYSTEM_ENCODING_PASS ACP=950`，退出碼 0；`git diff --check` 結束碼 0。
- 翻譯失敗不會寫入永久快取；結果佇列會只對該次 NPC 對話略過一次翻譯並顯示原文，避免錯誤快取或反覆排入同一筆翻譯工作。下一次遇到該文字時可再次嘗試。

- 最終修正（翻譯失敗一次性回退、UTF-8／ACP 邊界及快取欄位跳脫）後再次驗證：Visual Studio 2026 `Release|x64` map-server 重新建置 4 成功、0 失敗、結束碼 0；整份方案增量建置 3 成功、0 失敗、8 個最新、結束碼 0。


## NPC 繁體中文自動翻譯補充驗證（2026-12-04）
- Visual Studio 2026 `Release|x64` 最終 map-server 重新建置：4 個專案成功、0 個失敗，退出碼 0；整份 `HadePanda.sln` 增量建置：3 個專案成功、0 個失敗、8 個最新，退出碼 0。建置紀錄：`build-validation/vs2026/zh-tw-only-mapserver-final.log`、`build-validation/vs2026/zh-tw-translation-api-solution-check.log`。連結階段仍有既有 `LNK4020` 共用 PDB 不匹配警告。
- 2026-12-04 再次以單句測試 `Welcome to HadePanda.` 呼叫 Google 翻譯公開端點，服務仍回覆 `Too many requests`；三次重試後未取得譯文，翻譯器以錯誤結束碼 1 回報，NPC 端應依既有失敗回退流程顯示原文，不寫入成功快取。
- 此次只做單句連線測試，沒有送出玩家聊天或個人資料；不再連續重試以免加重服務端限流。正式 Google Cloud Translation API 尚未設定，因需要管理者提供並自行保管 API 憑證。
- 尚未執行伺服器執行期 NPC 對話／選單測試；本次未停止或重新啟動四項伺服器。需待翻譯服務可正常回應，或設定正式 API 後，再於可控測試環境完成端到端驗證。
- 本次未建立 Git Commit／Push；保留工作目錄內既有的 NPC、設定、SQL 與其他未提交變更。


## 2026-12-04｜NPC 全資料夾預先翻譯準備

- 預先翻譯範圍限定為 `npc/`，不掃描或修改其他專案資料夾。
- 新增 `tools/pretranslate_npc.py`：遞迴掃描 `npc/` 內所有 1,173 個 `.txt` NPC 腳本，擷取靜態 `mes` 對話與 `menu` 選單文字。
- 掃描包含 `re/`、`pre-re/`、`custom/`、`quests/`、`events/`、`test/` 等子目錄，不以目前伺服器載入清單為限。
- 掃描統計：找到 310,353 次對話／選單文字；去重後 184,589 筆，其中含中文字的 159,061 筆先保留原文，待翻譯 25,528 筆。
- 工具支援 UTF-8、UTF-8 BOM、UTF-16、CP950、Windows-1252 解碼；不會覆寫任何 NPC 原始腳本。
- 翻譯結果將寫入 `db/translated/database_zh-TW.lua`，並以 `pretranslate_state_zh-TW.json` 保存續翻進度；支援限量測試、延遲與中斷續跑。
- 目前只完成掃描器建立與統計，尚未開始批次翻譯。先前 Google 公開翻譯端點曾回傳 Too many requests，因此未冒然啟動 25,528 筆長批次；需先確認翻譯服務恢復或改用正式 Google Cloud Translation API。
- `npc/` 原始文件未被修改；尚未完成預先翻譯，也尚未進行完整 NPC 執行測試。


## 2026-12-04｜開機故障診斷與修復

### 已確認的故障原因

1. **MySQL 連線字元集錯配**：Windows 系統字碼頁為 CP950，舊式設定檔／SQL 識別字以 CP950 傳入；先前錯誤地採用資料庫預設 UTF-8，造成 `Invalid utf8 character string`。現在 Windows CP950 對應 MySQL `big5`，UTF-8 資料庫由 MySQL 負責轉換。
2. **YAML 讀取流程錯誤**：YAML 是 UTF-8 原生格式，先前被整份轉成 CP950，遇到 CP950 無法表示的全形符號便讀取失敗。現在 YAML 讀取保留 UTF-8、移除 BOM，只有非 UTF-8 舊檔才依系統 ACP 轉成 UTF-8。
3. **舊式文字設定檔註解字元**：若獨立註解行含 CP950 無法表示的符號，現在只在註解行以替代字元處理；設定值與可執行內容仍採嚴格轉換，不會靜默改寫。
4. **跨格式表名編碼**：`conf/inter_server.yml` 的 `Name`／`Table` 欄位由 YAML 解析器讀成 UTF-8；已在 `src/char/inter.cpp` 寫入舊式伺服器結構前轉為系統 ACP，避免 Big5 SQL 連線收到 UTF-8 表名而產生錯誤檔名。
5. **非繁體中文資料匯入**：停用 `db/item_db.yml` 與 `db/mob_db.yml` 中葡萄牙文翻譯檔匯入項目，原始葡萄牙文檔案保留未刪除。
6. **子網路設定警告**：移除 `conf/subnet_athena.conf` 第 6 行多餘空白行，保留原有兩筆子網路設定。

### 修復與驗證

- Visual Studio 2026 Community，Release|x64 完整方案重建成功；紀錄：`build-validation/vs2026/full-solution-recovery.log`。
- 套用 YAML 表名 UTF-8→ACP 邊界修正後，`char-server` 再次建置成功；紀錄：`build-validation/vs2026/char-server-storage-encoding-fix.log`。
- MySQL 連線使用 CP950 對應的 `big5`；登入、角色、地圖、網頁資料庫連線均成功。
- 地圖資料庫與 YAML 成功載入；NPC 載入完成 26,366 個，地圖伺服器已就緒。
- 角色伺服器成功讀取 `conf/inter_server.yml`，資料庫完整性檢查成功；個人倉庫表名轉換修正後，不再出現先前的 `.frm` 錯誤。
- 角色伺服器已接收地圖伺服器 0：1,218 張地圖，載入完成。
- 四個伺服器目前均在執行：Login 6900、Character 6121、Map 5121、Web 8888。
- 本次未修改或覆寫 `npc/` 原始腳本，未執行 SQL 匯入／資料表重建，未提交或推送 Git。


## 2026-12-04｜開機端專案目錄清理

- 將開發測試產物與歷史建置資料夾 `build-validation/` 移出正式專案，歸檔至桌面同層資料夾 `HadePanda_專案殘留歸檔_20261204/build-validation/`；不再讓測試程式、舊執行檔、PDB、OBJ、LIB 與大量建置日誌混在開機端根目錄。
- 將 `conf/runtime-test/`、`log/`、`src/common/.vs/`、`src/map/.vs/` 移至同一外部歸檔資料夾，保留診斷紀錄及 IDE 暫存資料以供必要時追查。
- 將設定檔、核心程式及啟動腳本旁的歷史 `.bak` 備份移出正式專案；已確認的翻譯舊工具殘留及 Python 暫存目錄若存在亦一併歸檔。
- 清理後掃描正式專案（排除 Git 內部資料及 3rdparty 上游原始碼）未再發現 `.bak`、`.tmp`、`.obj`、`.orig`、`.backup`、before-* 或「備份」命名的殘留檔案。
- 保留正式啟動所需的 `runserver.bat`、`mapserv.bat`、伺服器 EXE、DLL、設定、資料庫、SQL、NPC 原始腳本及 `tools/npc_translation/` 新翻譯系統；未刪除 NPC 測試案例及 3rdparty 原始測試資料。
- 未執行 Git reset、clean、checkout、還原或提交；所有原有程式碼、NPC、設定、SQL 的未提交修改均保留。歷史 SQL 刪除狀態及繁體中文文件新增狀態未變更。
- 外部歸檔位置：`C:\\Users\\boss-Love\\Desktop\\HadePanda_專案殘留歸檔_20261204`。本次是將不需要留在開機端專案目錄的檔案移出並保存，沒有永久銷毀歸檔內容。


## 2026-12-04｜核心資料目錄第二輪清理與啟動器檢查

- 第二輪檢查 `conf/`、`db/`、`npc/`、`sql-files/`、`tools/`、`doc/`、`src/` 的檔案數量、目錄結構及常見備份／暫存副檔名。
- 本輪沒有在上述正式資料目錄中發現可安全直接刪除的額外備份／暫存檔。資料庫 `import/` 與 `import-tmpl/` 是不同用途的資料來源與範本；NPC `test/`、Python 翻譯單元測試、CI／Docker 工具、文件及 SQL 安裝檔均保留，不以「目前未執行」判定為無用。
- 保留 `db/translated/database_zh-TW.lua`（目前 0 bytes）及 `pretranslate_state_zh-TW.json`（目前 0 完成單位），因為它們是新翻譯系統的正式執行期資料路徑；不刪除系統預期會自動建立的空快取檔。
- 啟動器檢查發現路徑不一致：`runserver.bat` 原先呼叫不存在的根目錄 `npc_translation/prepare.bat`，且登入／角色／網頁啟動批次檔實際位於 `tools/`。已修正 `runserver.bat` 指向 `tools/npc_translation/prepare.bat` 及 `tools/logserv.bat`、`tools/charserv.bat`、`tools/webserv.bat`；`mapserv.bat` 亦已修正預翻譯程序路徑。
- Python NPC 翻譯單元測試重新執行：19 項通過。全 NPC `--dry-run` 掃描：1,173 個腳本、246,608 次 mes/menu、195,028 個不重複單位、171,499 個待翻譯快取單位、171,827 個待翻譯文字片段；不相容編碼 0、無法讀取 0。乾跑未呼叫翻譯服務，也未產生正式翻譯資料。
- 檢查發現專案根目錄目前沒有 `map-server.exe`；歷史建置目錄中仍有舊版建置產物，但沒有直接複製回正式目錄，以免把未經本輪來源驗證的舊二進位檔當成正式版本。四個伺服器未啟動。
- 正式資料、NPC 測試腳本、資料庫匯入範本、SQL 安裝檔及文件均保留。沒有執行 Git 清理／還原／提交／推送。


## 2026-12-04｜移除 msg_conf 自訂匯入機制

- 依照專案需求，移除 `conf/msg_conf/import/` 與 `conf/msg_conf/import-tmpl/` 自訂訊息匯入資料夾；原資料夾完整移至桌面外部歸檔 `HadePanda_專案殘留歸檔_20261204/msg_conf_自訂匯入機制_20261204/`，沒有永久刪除。
- 從所有 `map_msg*.conf` 移除指向上述自訂資料夾的 `import:` 載入行，訊息設定改為直接讀取各自檔案內的訊息內容。
- 從 `src/common/msg_conf.cpp` 移除遞迴載入 `import:` 的程式分支，不再支援 msg_conf 自訂匯入。
- 修改 `CMakeLists.txt`、`Makefile.in` 及 `.gitignore`，停止建立、安裝及忽略 `conf/msg_conf/import`；其他用途的 `conf/import` 與 `db/import` 機制保留，不受影響。
- 目前 `conf/msg_conf` 不再包含 `import`、`import-tmpl` 子資料夾，所有 `map_msg*.conf` 的有效 `import:` 指令數為 0。
- 本次尚未執行完整編譯或伺服器啟動測試；Git 工作目錄既有修改均保留，未執行 reset、clean、還原、提交或推送。


## 2026-12-04｜移除 conf 自訂設定匯入機制

- 依照專案需求，移除 `conf/import/` 與 `conf/import-tmpl/`；原資料夾完整移至桌面外部歸檔 `HadePanda_專案殘留歸檔_20261204/conf_import_自訂設定機制_20261204/`，沒有永久刪除。
- 已從九個主要 `.conf` 設定檔移除指向 `conf/import/*.txt` 的匯入指令。
- 已從 `atcommands.yml`、`groups.yml`、`inter_server.yml` 移除指向 `conf/import/*.yml` 的 Footer 匯入設定。檢查確認這三份匯入檔與範本完全相同，且沒有啟用的 Body 覆寫資料；`inter_server.yml` 的實際倉庫設定仍保留在主要檔案。
- 修改 `CMakeLists.txt`、`Makefile.in`、`.gitignore`，不再建立、安裝或忽略 `conf/import`；`make import` 仍保留建立 `db/import` 的用途。
- 更新 `conf/readme.md`，改為說明直接修改主要伺服器設定檔；同步更新 C++ 中指向舊匯入檔的提示。
- `db/import/` 與 `db/import-tmpl/` 保留，沒有修改資料庫覆寫機制。
- 尚未執行完整編譯或伺服器啟動測試；未執行 Git reset、clean、還原、提交或推送。
- Docker Compose 原本透過 `conf/import/` 掛載三份本機連線覆寫片段；已移除這些掛載，並將 `tools/docker/asset/` 中的三份覆寫片段一併歸檔。Docker 容器的資料庫與伺服器間連線設定尚未改用其他方式重建，因此 Docker 啟動流程目前不視為已驗證可用；一般 Windows 設定檔流程不受此項影響。


### 2026-12-04｜msg_conf 僅保留繁體中文語系
- 依照專案需求，`conf/msg_conf/` 僅保留繁體中文訊息設定及伺服器共用訊息檔：`map_msg.conf`、`map_msg_chn.conf`、`char_msg.conf`、`login_msg.conf`、`web_msg.conf`。
- `map_msg.conf` 是地圖訊息預設語系檔；`map_msg_chn.conf` 是目前 `LANG_TWN` 對應的繁體中文訊息檔。兩者目前內容皆為繁體中文，因此都保留，避免預設語系與 TWN 語系載入失效。
- 已將法文、德文、印尼文、馬來文、巴西葡萄牙文、俄文、西班牙文及泰文等 8 個非繁體中文訊息檔移出專案目錄，保存在桌面外部歸檔資料夾 `HadePanda_專案殘留歸檔_20261204/msg_conf_非繁體中文語系_20261204/`，沒有永久刪除。
- 本次僅整理訊息設定檔；未修改語系程式碼、未啟動伺服器，尚未執行完整編譯及實際登入訊息測試。


### 2026-12-04｜編譯暫存檔清理與防止重新產生垃圾
- 已盤點專案根目錄、第三方函式庫及工具目錄中的常見編譯中間檔與快取目錄。
- 將已追蹤但屬於 Visual Studio/MSBuild 產生物的 `3rdparty/rapidyaml/c4core.dir/Debug/c4core.lib.recipe` 與 `c4core.vcxproj.FileListAbsolute.txt` 移出專案，保存在桌面外部歸檔資料夾 `HadePanda_專案殘留歸檔_20261204/編譯產生暫存檔_20261204/`；專案內不再保留該建置暫存目錄。
- 已清除 `tools/npc_translation/` 及其測試目錄中的 Python `__pycache__` 位元碼快取；原始 Python 程式與測試檔均保留。
- 已在 `.gitignore` 增加 MSBuild 中間檔規則（OBJ/PCH/IDB/RES/EXP、recipe、lastbuildstate、tlog、FileListAbsolute），避免日後編譯產生的暫存檔混入專案變更。
- 保留根目錄現有伺服器執行檔與執行依賴 DLL，以及 `3rdparty` 中供建置使用的 Win32/x64 函式庫；它們不是可隨意清除的暫存垃圾。
- 本次沒有執行編譯，也沒有啟動伺服器。盤點未發現其他常見編譯中間檔或 Visual Studio 建置目錄；目前 `map-server.exe` 不在專案根目錄，沒有以舊版或未驗證版本替代。


## 2026-12-04｜tools 舊版設定與更新程式整理

- 依照目前專案已移除 `conf/import/`、`conf/import-tmpl/` 的新設定方式，確認舊版 `tools/config.pl` 仍會要求建立 `conf/import`，並依賴已不再採用的匯入設定流程；不適合作為目前 HadePanda 的設定工具。
- 確認 `tools/update.pl` 是舊版 brHades 自動更新器，內含舊上游 Git 位址、SQL 更新、編譯及伺服器重啟流程；不符合目前 HadePanda 由使用者控制更新與建置的方式，不應在現行專案中誤執行。
- `config.pl` 與 `update.pl` 共用 `rA_Common.pm`，而 `setup_perl.sh` 是這組舊 Perl 工具的依賴安裝腳本；四個檔案已整組移出 `tools/`，完整保存在桌面外部歸檔 `HadePanda_專案殘留歸檔_20261204/工具_舊版設定與更新程式_20261204/`，沒有永久刪除。
- 已確認四個檔案不再存在於正式 `tools/`，歸檔內四個原始檔均存在。除上述已確認過時且依賴已移除設定匯入機制的工具外，其他轉換、文件檢查、導航產生、地圖快取、CI、Docker、診斷及伺服器啟動工具均先保留；手動工具不能只因未被啟動器呼叫就判定無用。
- 本次未執行舊更新器、未變更 Git 歷史、未提交或推送；尚未進行完整編譯及伺服器啟動驗證。


## 2026-12-04｜tools 手動工具相依性第二輪檢查

- 再次核對 `tools/` 內手動工具的原始碼、用途與專案引用。`check-doc.pl` 是文件命令／腳本命令檢查器；`convert_emotions.py`、`convert_monstermode.pl`、`convert_sql.pl` 是資料或腳本格式轉換工具；`navi.py` 由 `src/map/map-server-generator.vcxproj` 的導航產生流程使用；`mapcache.bat` 對應 `src/tool/mapcache.vcxproj`；CSV/YAML 批次檔呼叫各自的轉換執行檔；`stackdump` 是伺服器崩潰傾印診斷腳本。以上均保留，因為可能是手動維護、建置或故障診斷所需。
- `tools/mapreg-converter.php` 未找到專案其他檔案引用，且使用已淘汰的 PHP `mysql_escape_string()` 與舊 `mysql` 擴充套件介面，現代 PHP 環境通常無法直接執行。已移出正式 `tools/`，保存至桌面外部歸檔 `HadePanda_專案殘留歸檔_20261204/工具_過時PHP轉換程式_20261204/`，沒有永久刪除。
- 注意：C++ `src/common/sql.cpp` 中仍有 `mysql_escape_string()` 呼叫，這是連結 MySQL 用戶端函式庫的 C/C++ API，與 PHP 已移除的 `mysql` 擴充套件不是同一件事；本次沒有修改 C++ SQL 程式碼。
- 目前沒有其他工具符合「已確認淘汰且無專案引用」的安全移出條件，因此其餘工具保留。未執行任何轉換器或更新器，未啟動伺服器，未編譯，未提交或推送 Git。


## 2026-12-04｜tools Docker 範本與 CI 工具檢查

- `tools/docker/` 已確認沒有正式專案其他檔案引用；其 Compose 掛載路徑使用 `/brhades`，但 Dockerfile 工作目錄及 `builder.sh` 仍使用 `/rathena`，路徑不一致。該目錄 README 也已說明 HadePanda 不提供 Docker 建置、啟動或資料庫初始化流程。已將整個 Docker 範本目錄移至桌面外部歸檔 `HadePanda_專案殘留歸檔_20261204/工具_未支援Docker範本_20261204/`，不再保留於正式專案。
- `tools/ci/sql.sh`、`tools/ci/npc.sh` 已確認由 `.github/workflows/` 中的建置／NPC 驗證工作流程引用，且其對應 SQL 整合檔均存在，因此保留。
- `tools/ci/sql.bat`、`tools/ci/npc.bat` 雖未被目前 GitHub Actions 工作流程呼叫，仍保留作為 Windows 手動 CI 輔助腳本；本次未執行 SQL 匯入或 NPC 清單產生，以免更動資料庫或覆寫 NPC 設定。
- CI 四支腳本及三個 SQL 匯入檔均確認存在；目前 Windows 環境未找到 Bash，因此未能在本機執行 `.sh` 語法檢查。沒有啟動 Docker、伺服器或資料庫，也沒有進行編譯。


## 2026-12-04｜專案根目錄檔案用途稽核

- 已重新列出專案根目錄全部項目，逐一檢查 Visual Studio 方案、MSBuild 共用設定、建置設定、啟動器、跨平台腳本、授權／貢獻者文件及現有執行檔。
- `HadePanda.sln` 直接載入 `src/` 與 `3rdparty/` 下的 Visual Studio C++ 專案；`HadePanda.slnLaunch` 定義四個伺服器的 Visual Studio 啟動組態；`Directory.Build.targets` 統一加入 `/utf-8` 編譯選項。三者均為目前 Windows 開發流程所需，保留。
- `CMakeLists.txt`、`configure`、`configure.ac`、`Makefile.in` 並非 Visual Studio 方案的直接輸入，但目前 `.github/workflows/` 仍有 CMake、Clang、GCC、封包版本及 NPC 資料驗證工作流程引用這些建置設定。為避免破壞現有 CI，本次全部保留；它們屬於 CI／跨平台建置相依，不代表使用者日常 Windows 建置必須改用這些方法。
- `athena-start`、`function.sh`、`install.sh`、`uninstall.sh` 是一組相依的 Unix 啟動與安裝工具；`mac.rathena-start.scpt` 是 macOS 啟動輔助檔。雖非目前 Windows 啟動流程使用，仍屬跨平台維護檔案，本次未擅自移除或拆散。
- `.mailmap` 是 Git 作者名稱／電子郵件對應資料；`AUTHORS`、`LICENSE`、`CODE_OF_CONDUCT.md` 是專案貢獻者、授權與社群規範文件，均保留。
- `runserver.bat`、`mapserv.bat`、`serv.bat` 與 `tools/` 內伺服器啟動批次檔互相呼叫；`mapcache.bat` 對應 Visual Studio 的 `mapcache` 專案，均保留。
- 根目錄現有 `login-server.exe`、`char-server.exe`、`web-server.exe`、`mapcache.exe` 及 `libmysql.dll`、`pcre8.dll`、`zlib.dll` 是啟動／執行相依檔，沒有當成暫存垃圾移除。根目錄目前缺少 `map-server.exe`；`HadePanda.slnLaunch` 雖有地圖伺服器啟動項目，但 `mapserv.bat` 會尋找根目錄 `map-server.exe`，因此目前四伺服器啟動條件尚未齊全。本次未複製未驗證舊執行檔，也未擅自編譯或啟動伺服器。
- 根目錄執行檔與 DLL 不在本次 `git ls-files` 列出的追蹤檔案中；根目錄批次啟動檔亦依現有忽略／追蹤規則處理。本次沒有變更它們的追蹤狀態。
- 本輪沒有移除根目錄檔案：目前能確認的檔案不是 Visual Studio／執行期必要項目，就是仍被 CI／跨平台維護流程使用。README 本節記錄用途與缺口；未執行 Git reset、clean、還原、提交或推送，未啟動伺服器。


## 2026-12-04｜Visual Studio 建置規則與備份檔清理

- 檢查四個伺服器 Visual Studio 專案的建置輸出：伺服器執行檔輸出至方案根目錄；中間產物輸出至 `.vs/build/<專案>/<平台>/<組態>/`。目前尚未執行新一輪編譯，因此不會將缺少的 `map-server.exe` 宣稱已修復。
- 發現 `src/map/map-server.vcxproj` 與 `src/web/web-server.vcxproj` 的 AfterBuild 規則仍嘗試從已移除的 `conf/import-tmpl` 複製設定檔。已先備份兩個原始專案檔至外部歸檔，再移除這些過期的設定複製規則；保留仍在使用的 `db/import-tmpl` 複製規則及 DLL／啟動批次檔複製規則。
- 兩個修改後的 `.vcxproj` 均通過 XML 解析；專案中不再存在上述 `conf/import` 與 `conf/msg_conf/import` 建置後複製規則。
- 找到 rapidyaml 內嵌 c4core 的四個舊版備份：`.travis.yml.old`、`appveyor.yml.old`、`.github/.old/log.hpp`、`.github/.old/util.hpp`。確認它們位於舊版 CI／舊標頭備份位置，沒有找到現行專案引用；已移至外部歸檔 `HadePanda_專案殘留歸檔_20261204\第三方套件舊版備份_20261204\c4core\.github\`，沒有永久刪除。
- 清查排除原始資料目錄後的建置暫存與備份候選；目前沒有剩餘的 `.obj/.pch/.idb/.ilk/.pdb/.exp/.recipe/.lastbuildstate/.tmp/.bak/.old/.orig` 等產物，也沒有 `Debug/Release/x64/Win32/.vs/ipch/CMakeFiles/Testing/__pycache__/build/out/obj/bin` 暫存目錄。第三方函式庫內的 `Win32/x64` 資料夾是正式 DLL／LIB 相依，不是可刪除的建置垃圾，保留。
- `.vs/build` 是 Visual Studio 專案明確指定的中間產物／靜態函式庫路徑，已由 `.gitignore` 忽略；不能在未調整所有專案輸出與連結路徑前刪除或改址。本次沒有執行 Clean，避免 Visual Studio 的 AfterClean 規則移除根目錄執行相依檔及啟動批次檔。
- 本次沒有執行編譯或啟動伺服器；`map-server.exe` 仍待實際建置產生。沒有執行 Git reset、clean、restore、commit 或 push。

- 後續完整掃描所有 `.vcxproj` 時，另外發現 `src/map/map-server-generator.vcxproj` 也殘留同一批已淘汰的 `conf/import` 複製規則；已先備份原始檔，再移除過期規則。最終重新掃描全部 Visual Studio 專案，已無 `conf/import` 或 `conf/msg_conf/import` 引用；三個修改後專案 XML 均解析通過。


## 2026-12-04｜Visual Studio 2026 x64 Release RE 重建與產物稽核

- 使用電腦已安裝的 Visual Studio 2026 Community MSBuild，對 HadePanda.sln 執行 Rebuild，組態為 Release|x64；MSBuild 最終結束碼為 0，完整方案重建成功。
- 成功產生五個 x64 執行檔：login-server.exe、char-server.exe、map-server.exe、web-server.exe、mapcache.exe。已用 PE 標頭確認五個檔案的機器類型均為 x64；四個伺服器執行檔均已存在。
- 建置輸出中的 .pdb 是除錯符號；.vs/build/ 內的 .obj、.iobj、.ipdb、.lib、.tlog、.recipe 與建置狀態檔供連結、程式碼產生及增量建置使用。它們不是可安全刪除的閒置備份，因此本次保留；.vs/build/ 仍是 Visual Studio 設定的中介輸出位置，且已由 .gitignore 排除。
- 建置後檢查未在 MSBuild 日誌中找到警告／錯誤關鍵字；未發現可安全移除且不影響執行、除錯或後續增量建置的新增產物，因此沒有為了清理而刪除必要檔案。
- 電腦只使用 Visual Studio 2026 Community／Build Tools；方案維持 Debug／Release、x64 建置。PRE／RE 透過 src/config/renewal.hpp 的 PRERE 巨集切換，不新增獨立方案組態。
- VS2026 Release x64 RE、Debug x64 RE、Release x64 PRE、Debug x64 PRE 四組完整建置均成功，每組產生五個 x64 執行檔；測試產物及日誌位於專案外歸檔。建置期間暫時切換 PRERE，最後已逐位元組還原 renewal.hpp。

## 2026-12-04｜VS2026 PRE／RE × Debug／Release x64 完整建置驗證

- 本專案唯一建置環境為 Visual Studio 2026 Community；VS2019／VS2022 不需要安裝，也不列入測試。
- PRE／RE 沿用既有 src/config/renewal.hpp：註解 #define PRERE 為 RE；暫時啟用 #define PRERE 為 PRE。未新增獨立方案組態，也未改變使用者原本設定。
- VS2026 Debug|x64 RE、Release|x64 PRE、Debug|x64 PRE 三組均以完整方案 Rebuild 成功，MSBuild 結束碼皆為 0；先前已完成的 Release|x64 RE 亦再次完整重建成功。
- 四種組態各自產生 login-server.exe、char-server.exe、map-server.exe、web-server.exe、mapcache.exe，共 20 個組態產物；使用 VS2026 x64 dumpbin /headers 逐一確認全部為 8664 machine (x64)。
- PRE／RE 模式差異抽查：Release 的 PRE 與 RE map-server.exe 雜湊不同；Debug 的 PRE 與 RE map-server.exe 雜湊不同，確認兩種模式確實分別編譯。
- 測試過程曾嘗試將整個方案的 OutDir 強制導向專案外資料夾；因專案連結器明確引用 $(SolutionDir).vs/build/*.lib，導致連結器誤取舊版靜態函式庫並出現 LNK2038。已修正測試方式：使用方案原本的輸出路徑建置，完成後再把執行檔與 PDB 複製至專案外歸檔；四組正式測試均無 MSBuild 編譯／連結錯誤。
- 最後再次重建 Release|x64 RE，讓 .vs/build 靜態函式庫與目前根目錄的 RE 執行檔組態一致。根目錄五個 RE 執行檔已由最後一次 Release|x64 RE 完整重建產生，並以 dumpbin 確認全部為 x64；建置前的舊 RE 執行檔與 PDB 另行保留於外部備份資料夾。
- renewal.hpp 已逐位元組還原，SHA256 為 842163AD31D26373BE69CD9563E60BD6C44A7610F9667AE2CF2A3F97143C13B5；沒有將 PRE 設定留在專案中。
- 各組態執行檔、PDB、建置日誌及原始 RE 備份均放在 HadePanda_專案殘留歸檔_20261204/VS2026_組態建置測試_20261204/，不新增到 Git 專案內容。失敗的外部輸出測試留下的 4 個 .idb 中介索引已清除。
- 補將伺服器事件分派器、同時連線上限、角色/地圖伺服器 IP 位址、名望排行清單提示及啟動標題改為繁體中文；select 與 epoll 等技術名稱保留。
- 另檢查 NPC 預翻譯工作：目前沒有鎖定檔及執行中的 Python 翻譯程序；進度停在 completed_units=6225、completed_segments=6237、failed_segments=191、Google HTTP 429 第 4 次等待 480 秒，last_run=2026-12-05T00:42:51+08:00；本次未擅自重啟。
- 本次未啟動任何伺服器，未執行 Git Commit／Push／Reset／Clean／Restore。尚未進行伺服器實際啟動、資料庫連線及遊戲流程測試。
## 2026-12-04｜PRE／RE Runtime 資料庫盤點與啟動安全檢查

- MySQL 5.5 服務正在執行，連接埠 3306 正常監聽；login-server、char-server、map-server、web-server 均未啟動，6900／6121／5121／8888 目前沒有監聽程序。
- 以唯讀方式確認 MySQL 中存在 hadepanda_pre_test、hadepanda_re_test、hadepanda_pre_runtime_test、hadepanda_re_runtime_test 四個測試資料庫。
- PRE／RE 完整 Runtime 測試庫各有 77 張資料表；PRE 約 1.75 MB、RE 約 4.71 MB。兩個基礎 PRE／RE 測試庫各有 6 張資料表。正式名稱 ragnarok 目前有 71 張資料表，資訊結構統計容量約 0.15 MB。
- conf/inter_athena.conf 目前共用 sql_db_db 仍指向 ragnarok；sql_db_mode 為 re，PRE／RE Map 資料庫分別指向 hadepanda_pre_runtime_test 與 hadepanda_re_runtime_test，use_sql_db 為 no。原始碼 src/map/map.cpp 會依編譯模式檢查 sql_db_mode，並將 Map Server 的主要資料庫連線切換到相應 Runtime 測試庫；Login／Character／Web 共用資料庫設定仍需另外切換，否則可能連到 ragnarok。
- 啟動前必須將共用資料庫設定暫時切換至對應的 Runtime 測試庫，確認各伺服器均只寫入測試庫，並於測試後還原原始設定；不可直接沿用目前指向 ragnarok 的設定啟動。
- tools/runserver.bat 與 mapserv.bat 會先呼叫 tools/npc_translation/prepare.bat，進而執行 Python NPC 預翻譯 --startup。本次未執行這些啟動腳本，避免未經確認便觸發大規模免費翻譯；也未啟動任何遊戲伺服器。
- VS2026 Release x64 RE 執行檔目前位於專案根目錄；PRE 執行檔保存在專案外建置測試歸檔中。Runtime 啟動測試需分別使用正確編譯模式的執行檔與對應 Runtime 測試庫。
- 本次僅執行唯讀盤點，未修改資料庫、未變更伺服器設定、未啟動伺服器，也未執行 Git Commit／Push／Reset／Clean／Restore。
## 2026-12-04｜PRE／RE Runtime 伺服器啟動測試

- 已先將 conf/inter_athena.conf 完整備份至專案外部歸檔，再開始 Runtime 測試；所有測試只允許使用 hadepanda_re_runtime_test 或 hadepanda_pre_runtime_test，不以 ragnarok 作為測試目標。
- RE 使用專案根目錄最後建置的 VS2026 Release x64 RE 執行檔，並暫時將共用 sql_db_db 指向 hadepanda_re_runtime_test，sql_db_mode 維持 re。login-server、char-server、map-server、web-server 四個程序均成功保持執行，連接埠 6900、6121、5121、8888 全部進入 LISTEN 狀態；四個 stderr 記錄均沒有錯誤內容。
- RE 測試結束後已停止四個伺服器，四個連接埠均恢復為未監聽狀態。
- PRE 使用外部建置歸檔中的 VS2026 Release x64 PRE 四個執行檔，暫時將 sql_db_db 指向 hadepanda_pre_runtime_test，sql_db_mode 設為 pre。四個程序均在啟動階段立即結束，stderr 顯示「無法讀取或辨識設定檔：conf/inter_athena.conf」；四個連接埠均未監聽。因此 PRE Runtime 啟動尚未通過，不能宣稱 PRE 伺服器已成功啟動，也不能據此判定 PRE 資料庫連線成功。
- PRE 啟動失敗後未繼續重試或變更資料庫；已停止／確認沒有殘留的四個伺服器程序，並將 conf/inter_athena.conf 從原始備份完整還原。還原後 SHA256 為 DE1331B78F200A685B0054960EDBCC728C31DBCBEA03FADB145510F7DEA08272，與測試前備份一致。
- PRE／RE 啟動測試的 stdout、stderr 記錄及設定備份均保存在專案外部歸檔 HadePanda_專案殘留歸檔_20261204\Runtime_啟動測試設定備份\，未新增到正式專案目錄。
- 本次未執行 tools/runserver.bat 或 mapserv.bat，沒有觸發 NPC 翻譯程序；未將任何測試伺服器連到 ragnarok；未執行 Git Commit／Push／Reset／Clean／Restore。

## 2026-12-04｜PRE 舊建置問題修正與 PRE／RE Runtime 啟動驗證完成

- PRE 首輪啟動失敗的原因已縮小並確認為測試執行檔版本落後：外部歸檔中的舊 PRE 執行檔建置時間早於 src/common/encoding.hpp 最近一次更新，舊版 PRE 因而在讀取 conf/inter_athena.conf 時失敗。使用目前最新原始碼重新建置 PRE Release x64 後，四個伺服器均可正常啟動。
- PRE 最新建置 Runtime 測試：Login、Character、Map、Web 四個程序均保持執行；6900、6121、5121、8888 四個連接埠全部進入 LISTEN。Map Server 日誌明確顯示連線目標為 hadepanda_pre_runtime_test，並成功載入 1218 張地圖；Character、Login、Web 的 SQL／資料庫連線訊息亦成功，四份 stderr 均為空。
- PRE 測試結束後已停止四個程序；測試設定檔已還原，SHA256 為 DE1331B78F200A685B0054960EDBCC728C31DBCBEA03FADB145510F7DEA08272。
- 隨後已將 src/config/renewal.hpp 還原為原始 RE 狀態，SHA256 確認為 842163AD31D26373BE69CD9563E60BD6C44A7610F9667AE2CF2A3F97143C13B5；並重新完整 Rebuild VS2026 Release x64 RE，MSBuild 結束碼 0。專案根目錄目前保留 RE 版本，不保留 PRE 執行檔。
- 最終稽核確認根目錄 login-server.exe、char-server.exe、map-server.exe、web-server.exe、mapcache.exe 五個執行檔均為 x64（8664 machine）；沒有伺服器程序殘留，6900、6121、5121、8888 均未監聽。
- PRE Runtime stdout／stderr、設定檔備份及正式 RE 執行檔備份保存在專案外部歸檔 HadePanda_專案殘留歸檔_20261204\PRE_最新原始碼重建_20261204\ 與 Runtime 測試歸檔資料夾；未將測試日誌或暫存程式新增至 HadePanda 專案目錄。
- git diff --check 結束碼 0；目前僅見既有 LF／CRLF 行尾轉換警告。未執行 Git Commit／Push／Reset／Clean／Restore，未啟動正式伺服器，未將測試連線指向 ragnarok，亦未觸發 NPC 翻譯批次程序。


## 2026-12-04｜NPC 繁體中文翻譯器實際請求驗證

- Python 3.12.10 單元測試 19 項全部通過；唯讀掃描 npc/ 共 1,173 個腳本檔、195,028 個不重複靜態對話／選單單位。
- 免費 Google gtx（不使用 API Key 或付費 API）限額測試成功：新增 8 筆快取，失敗 0 筆；完整 NPC 翻譯當時尚未啟動。
- 未啟動伺服器、未連接資料庫，未執行 Git Commit／Push／Reset／Clean／Restore。

## 2026-12-05｜NPC 名稱翻譯支援

- NPC 解析器新增 `script` 後方顯示名稱擷取，例如 `mosk_in,21,246,5 script Pinkamenia 71,{`；不翻譯內部標籤及程式識別符。
- 新增遊戲端 NPC 名稱 zh-TW 快取查詢；Python 單元測試 25 項通過，VS2026 Release x64 RE 重建成功，MSBuild 結束碼 0。
- 翻譯結果含 CP950 無法表示的字元時標記失敗，不以問號覆寫原文。

## 2026-12-05｜NPC 翻譯服務限流檢查

- 免費 Google gtx 回傳 HTTP 429；用戶端採指數退避，等待時間最高 900 秒，因此程序長時間沒有新進度輸出不等於死鎖。
- 翻譯程序持有 `db/translated/.npc_translation.lock`；進度檔只在批次完成或錯誤時更新。最近檢查點：完成單位 6,225、完成片段 6,237、失敗片段 191、批次 67。
- 不使用付費 API；不修改原始 NPC 腳本、不啟動伺服器、不連線正式資料庫。




## 2026-12-05｜NPC 名稱補翻與 Google gtx 限流修正

- 全量掃描 npc/ 共 1,173 個腳本檔、200,776 個不重複靜態單位；解析出 5,756 個 NPC 顯示名稱，其中 5,745 個需要翻譯。舊快取只有 207 個名稱，尚有 5,538 個待補翻；Pinkamenia 已成功擷取，但舊快取沒有譯文。
- 確認遊戲端 src/map/clif.cpp 的 BL_NPC 名稱封包會使用 map_get_translate(npc_name, "zh-TW") 查詢快取。另修正排序問題，保留 NPC 名稱優先的插入順序，避免被字母排序打散。
- Google gtx HTTP 429 支援 Retry-After 秒數及 HTTP 日期，單次等待上限 900 秒，每 15 秒輸出等待狀態；429 持續重試且不耗盡一般重試次數，等待／恢復狀態會寫入進度 JSON。
- 為降低限流機率，免費 Google gtx 請求間隔由 3 秒調整為 6 秒；不使用 API Key 或付費 API。
- 新增限流測試後，Python 單元測試 30 項全部通過，AST 檢查通過，未產生 __pycache__。
- 已恢復全量 NPC 翻譯：待翻譯 171,012 個單位、171,338 個片段，預計 2,192 個批次。啟動後遇到 HTTP 429，現依新機制等待重試，尚未宣稱完成。既有快取 6,225 筆及進度檢查點均保留。
- 本次未啟動伺服器、未連線資料庫，未執行 Git Commit／Push／Reset／Clean／Restore。

## 2026-12-05｜啟動文字亂碼與葡萄牙文修正

- 修復 src/common/strlib.cpp 中 sv_readdb 的讀取失敗、欄位錯誤、解析失敗及完成讀取訊息；格式參數統一使用 %zu 對應 size_t。
- 將 src/map/npc.cpp 的 NPC 載入統計從葡萄牙文改為繁體中文。
- 將 src/common/socket.cpp 的連線狀態提示改為繁體中文。
- 將 src/map/log.cpp 的日誌啟用提示改為繁體中文；日誌資料表設定值仍保留系統 ACP 供既有 SQL 查詢使用，僅在顯示時轉回 UTF-8，避免中文表名亂碼且不改動 SQL 識別字。
- VS2026 Debug x64 使用完整 Rebuild 建置成功，結束碼為 0；之前增量建置一度因共用 httplib.lib 殘留 Release 運行庫而發生不相容，完整 Rebuild 重建該靜態庫後已解決。
 - VS2026 Release x64 使用完整 Rebuild 建置成功，結束碼為 0；最後根目錄伺服器執行檔為 Release x64。
- 本次未啟動任何伺服器，未執行資料庫操作；需由使用者自行啟動後確認實際主控台顯示。
- 原始檔備份存放於桌面外部專案歸檔資料夾的 20261205_text_repair，未放入專案目錄。


## 2026-12-05｜SQL 統一 UTF-8 傳輸與系統編碼處理

- 修正 src/common/sql.cpp：MySQL 客戶端與連線字元集統一使用 utf8mb4，不再以 Windows ACP 直接選擇 MySQL 連線字元集，避免 CP950 字串與 utf8_general_ci 欄位發生字元集衝突。
- 一般 SQL 查詢與 Prepared Statement 查詢文字在送出前統一轉為 UTF-8；舊核心的文字參數會從系統 ACP 轉成 UTF-8，並由 MySQL 回傳時依系統字碼頁轉回對應編碼。
- SqlStmt 增加受管理的 UTF-8 參數緩衝區，處理字串與 ENUM 參數；避免轉換後參數指標失效。一般 SQL 字串跳脫也改為先轉 UTF-8 再執行跳脫。
- src/web/web.cpp 四個資料庫連線啟用 UTF-8 應用程式模式；網頁 HTTP／JSON 參數與查詢結果保留 UTF-8，不會被誤轉為 CP950。
- 網頁 SQL 設定檔中的資料表名稱會先從系統 ACP 轉成 UTF-8 再建立查詢；九個資料表名緩衝區由 32 擴充為 256 字元，避免中文表名轉換後截斷。
- 本機 MySQL 版本為 5.5.62，支援 utf8mb4。未修改資料庫定序、資料表、欄位或既有資料。
- VS2026 Debug x64 與 Release x64 均完整 Rebuild 成功，MSBuild 結束碼皆為 0；四個伺服器執行檔與 mapcache.exe 已重新產生，專案根目錄最後保留 Release x64。
- 尚未以新執行檔實際測試網頁 /userconfig/load 與 /charconfig/load；需由使用者自行啟動四個伺服器後測試。
- 最終建置前確認 6900／6121／5121／8888 均未監聽；本次未啟動任何伺服器。完整建置日誌保存於桌面 HadePanda_SQL_UTF8_Debug_x64_FinalRebuild_20261205.log 與 HadePanda_SQL_UTF8_Release_x64_FinalRebuild_20261205.log。
- 原始檔備份位於桌面 HadePanda_SQL_UTF8_backup_20261205；建置日誌存於桌面外部，未新增專案內的暫存檔。未執行 Git Commit／Push／Reset／Clean／Restore。
## 2026-12-05｜全域帳號資料表設定與啟動日誌修正

- 修正 conf/inter_athena.conf 兩個全域帳號變數資料表設定鍵，改用 login_server_global_acc_reg_num_table 與 login_server_global_acc_reg_str_table，使登入資料庫引擎正確取用繁體中文表名。
- 擴大 src/login/login.cpp 設定鍵讀取緩衝區 w1 為 128 字元，sscanf 最大讀取寬度改為 127；完整支援 37 字元的長設定鍵，不再被截斷。
- 已比對 sql-files/hadepanda_full_install.sql，兩個中文全域帳號變數表的 CREATE TABLE 定義均存在；不需要刪除、重建或修改 MySQL 資料。
- 修正角色伺服器 Storage／Cart／Inventory 表名日誌顯示：SQL 仍使用系統 ACP 字元串，僅在輸出日誌前轉成 UTF-8，不改變 SQL 查詢使用的表名。
- 翻譯登入人數、IP 封鎖連線、角色登入、角色資料載入／儲存摘要、氏族載入、公會城堡、信件、成就、倉庫資料接收等日誌為繁體中文；角色與氏族名稱只在顯示時從 ACP 轉為 UTF-8。
- 封包混淆狀態日誌中的葡萄牙文 Chaves 已改為「金鑰」。
- VS2026 Debug x64 完整 Rebuild 成功，MSBuild 結束碼 0；VS2026 Release x64 完整 Rebuild 成功，MSBuild 結束碼 0。根目錄執行檔最後保留 Release x64。
- 切換 Debug／Release 時不使用增量連結；已確認 .vs/build 共用靜態庫可沿用另一組態的 RuntimeLibrary，導致 LNK2038；本次用兩組態完整 Rebuild 避免此衝突。
- 已執行設定鍵長度、中文表名對應與 UTF-8 檔案檢查；git diff --check 通過。未執行伺服器，未修改 MySQL 資料，未執行 Git commit／push。
- 新執行檔尚待使用者啟動四個伺服器後驗證全域帳號變數表與角色載入日誌。
## 2026-12-05｜全專案文字資料編碼統一

- 建立共用文字檔案讀取與轉碼機制（src/common/encoding.hpp）：自動辨識 UTF-8 BOM／無 BOM、UTF-16 LE／BE BOM、UTF-32 LE／BE BOM；無 BOM 舊編碼預設依 Windows ACP 解譯。
- 本機 Windows 系統語言為 zh-TW，GetACP=950（Big5／CP950）；文字檔讀入後先轉為 UTF-8 內部文字，再回轉成系統初始編碼；無法無損轉碼的文字不會使用 best-fit 或問號字元靜默取代。
- 增加通用互轉 API hadepanda_convert_codepage 與可指定來源編碼的 sourceCodePage；支援 CP950、936、949、932、874、CP1250–CP1258 等常見編碼名稱。其他無 BOM 舊編碼不可靠猜測，需指定來源 code page；無法判定的舊檔在系統編碼讀取路徑會保留原始位元組，避免誤轉。
- 完成 27 個共用文字檔讀取呼叫點盤點（橫跨 20 個 C++ 檔案），涵蓋 conf、YAML 資料庫、CSV DB、msg_conf、mapindex、GRF 資源名稱、MOTD、角色設定、網站設定等讀取入口。NPC 腳本讀取保留 CP949 cutin 例外處理；NPC 翻譯快取檔改用共用 UTF-8 讀取函式。
- 更新 tools/npc_translation/scanner.py：增加 UTF-32 BOM 辨識，UTF-16／UTF-32 檔案標記為可供執行階段讀取的格式；擴充 Windows 系統 code page 別名。
- 修正 SQL 編碼邊界：連線後讀取 @@character_set_database，使用資料庫預設字元集作為 MySQL 連線字元集，不再強制連線使用 utf8mb4；一般查詢、字串轉置、Prepared Statement 與參數均在應用端與 DB 字元集之間轉碼。伺服器端查詢結果依 Windows ACP 回傳，Web 端依 UTF-8 回傳。
- 編碼單元測試通過：UTF-8 BOM／無 BOM、UTF-16 LE／BE、UTF-32 LE／BE、錯誤 UTF-8 BOM 拒絕、CP950 系統編碼、指定 CP936／CP949 轉碼、以及 CP950 來回轉碼。Python NPC scanner 實測上述 BOM 格式與 CP950 均正確讀取。
- VS2026 Debug x64 完整 Rebuild 結束碼 0；VS2026 Release x64 完整 Rebuild 結束碼 0；五個根目錄執行檔均確認為 x64；Python 翻譯工具全部 AST 解析通過；git diff --check 通過。
- 未啟動伺服器，未修改 MySQL 資料，未執行 Git commit／push；SQL 連線字元集自動協商已編譯，尚待實際連線與遊戲內資料顯示驗證。
