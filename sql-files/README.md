# SQL 匯入檔案

## SQL 匯入檔案說明

此目錄中的檔案是用來建立 SQL 資料表的基本指令碼，供初次安裝及後續更新時使用。

### 全新安裝

---

全新安裝時，先在 MySQL 建立目標資料庫（例如 ragnarok），再於 Navicat Premium 選取該資料庫，匯入 hadepanda_full_install.sql。

注意：資料庫名稱由 conf/inter_athena.conf 的 sql_db_db 設定。hadepanda_full_install.sql 包含 71 張核心／Web／日誌資料表及輪盤預設資料；此檔不會自行建立資料庫，也不會切換 USE 資料庫，因此匯入前務必在 Navicat Premium 選對目標資料庫。全新初始化只需匯入此整合檔，不要再重複匯入已移出專案的 main.sql、web.sql、logs.sql 或 roulette_default_data.sql。
若伺服器設定為讀取 SQL 資料庫，才需要匯入下列道具、怪物及怪物技能資料表。請先確認伺服器編譯模式，再選擇其中一套；PRE 與 RE 不可混合匯入。

注意：目前 conf/inter_athena.conf 的 use_sql_db 設為 no，伺服器使用 YAML 資料庫。此設定下不需要匯入以下 SQL 資料。若要啟用 SQL 模式，必須先備份資料庫，並確認 map-server 的 SQL 連線設定。

#### PRE（非 RENEWAL 編譯）

在 HeidiSQL 選取目標資料庫後，執行 `hadepanda_pre_all_in_one.sql`，即可建立 PRE 道具、怪物及怪物技能資料表並匯入資料。

#### RE（RENEWAL 編譯）

另選取 RE 目標資料庫後，執行 `hadepanda_re_all_in_one.sql`，即可建立 RE 道具、怪物及怪物技能資料表並匯入資料。

兩套資料不可匯入同一組 PRE／RE 專用表，也不可混用。整合檔不會建立或切換資料庫；請先在 HeidiSQL 選對目標。檔案包含 `DROP TABLE IF EXISTS`，重複執行會刪除並重建六張對應資料表，可能清除自訂資料。自 2026-12-02 起，原先逐一匯入的 18 個 PRE／RE 模組檔已移除，請改用上述整合檔。

目前 `hadepanda_full_install.sql` 是核心／Web／日誌資料表及輪盤資料的全新安裝檔；PRE／RE 道具與怪物資料屬於另一套 SQL 資料模式，僅在啟用 `use_sql_db` 時使用。
### 舊資料庫升級檔

---

原 `upgrades` 資料夾的 66 個歷史升級 SQL 已依使用者選擇移除。本目錄不再提供既有資料庫的遷移腳本；若需升級舊資料庫，請從既有備份或版本控制歷史取回相應檔案，並先確認來源版本與資料庫結構。

### 相容性檢視

---

原 `compatibility` 資料夾的 4 個選用檢視 SQL 已依使用者選擇移除。需要外部控制面板讀取舊格式道具欄位時，須從備份或版本控制歷史還原相應檢視檔。

### 手動資料庫工具

---

原 `tools` 資料夾的 7 個人工工具 SQL 已依使用者選擇移除，包括資料表引擎轉換、密碼格式轉換及道具資料匯出。這些功能不會由三個初始化整合檔取代；若日後需要，須從備份或版本控制歷史還原。

### 注意事項

---

Web 伺服器必須能夠讀取 Login 伺服器的 `login` 資料表，以及 Char 伺服器的 `guild` 資料表。


### SQL 檔案使用狀態與清理紀錄（2026-12-02）

---

已逐一盤點本目錄的 SQL 檔案，並對照伺服器原始碼、目前設定、CI 匯入腳本及安裝／升級說明。

- `hadepanda_full_install.sql`：目前新資料庫初始化與 CI 使用的整合入口，包含核心、Web、日誌資料表及輪盤預設資料；原 `main.sql`、`web.sql`、`logs.sql`、`roulette_default_data.sql` 已合併並移至專案外備份，不在本目錄。Web 服務仍需其使用的 Login／Char 資料表，相關結構已包含於整合檔。
- PRE／RE 道具、怪物及技能 SQL：CI 初始化改用 `hadepanda_pre_all_in_one.sql` 與 `hadepanda_re_all_in_one.sql`；原先 18 個分開匯入的模組檔已移除，使用 SQL 模式時依編譯模式選用對應整合檔。
- upgrades：66 個歷史遷移檔已依使用者選擇移除；`premium_storage.sql` 亦已移除。舊資料庫升級需從備份或版本控制歷史還原對應檔案。
- compatibility：4 個外部相容檢視檔已依使用者選擇移除；若外部控制面板需要此功能，須從備份或版本控制歷史還原。
- tools：7 個人工工具 SQL 已依使用者選擇移除，涵蓋儲存引擎轉換、密碼格式轉換及道具資料匯出；若日後需要，須從備份或版本控制歷史還原。

截至 2026-12-02 使用者確認清理後，`sql-files` 目錄只保留 3 個 SQL 整合檔：核心初始化、PRE 資料模式、RE 資料模式。README 保留本次驗證與歷史清理紀錄；相容性檢視、人工工具及歷史升級 SQL 已移除。

### HadePanda 整合初始化 SQL（2026-12-02）

`hadepanda_full_install.sql` 將以下四份 SQL 依相依順序合併為單一匯入檔，方便全新資料庫一次初始化：
1. `main.sql`：核心遊戲資料表。
2. `web.sql`：Web 服務資料表。
3. `logs.sql`：伺服器日誌資料表。
4. `roulette_default_data.sql`：輪盤預設資料（依賴 `main.sql` 建立的 `db_roulette`）。

使用前請先在資料庫管理工具選取目標資料庫（例如 `ragnarok`），再匯入 `hadepanda_full_install.sql`。本檔不建立資料庫，也不使用固定的 `USE` 指令，因此匯入目標由使用者選取的資料庫決定。此檔供全新資料庫初始化使用；若四份原始 SQL 已經匯入，請勿再次執行，以免輪盤資料的主鍵重複。原始四份 SQL 已移至專案外備份資料夾；專案內新建資料庫統一使用整合檔。

### SQL 初始化檔案整合（2026-12-02）

目前新建資料庫統一使用 hadepanda_full_install.sql，內含原 main.sql、web.sql、logs.sql、
roulette_default_data.sql 四份內容。原四份獨立檔案已移至專案外備份資料夾，CI 初始化流程及程式錯誤提示已改用整合檔。PRE／RE 的 item、mob、mob_skill 資料模式各自整合為一份 all-in-one 檔，CI 與手動匯入皆使用這兩份整合檔。


注意：本文件前段的四份獨立初始化檔案說明為歷史內容；自 2026-12-02 起，新資料庫初始化統一使用 hadepanda_full_install.sql。原始檔案已移至專案外備份資料夾，不再作為專案內匯入入口。

### SQL 資料表中文化與相容性複核（2026-12-02）

- `hadepanda_full_install.sql` 維持全新資料庫初始化入口；本次沒有修改此檔，也沒有匯入或變更任何現有資料庫。
- 清理前的中文化複核曾涵蓋 95 個非整合 SQL 檔案，將反引號包住的資料表／檢視表識別名稱改為繁體中文，共替換 44,662 次。後續移除了 18 個 PRE／RE 模組檔，因此這項次數是清理前的歷史統計，不代表目前目錄檔案數。欄位名稱、索引名稱、字串內容、資料列內容及檔名均未作中文化替換，以免破壞 SQL 欄位及程式識別碼。
- 全目錄掃描共找到 84 種資料表名稱具有 `CREATE TABLE` 定義；其中包括獨立的 `item_db*`、`mob_db*`、`mob_skill_db*` SQL 模式資料表。這些資料表不屬於 71 張核心初始化資料表，只有在 `conf/inter_athena.conf` 使用 SQL 資料庫模式時，才依 PRE／RE 及實際用途選擇對應檔案匯入，不應全部無條件匯入。
- 66 份歷史升級腳本中，有 4 份腳本提及本目錄找不到任何建表定義的舊表：`upgrade_20190815.sql` 的 `伺服器資訊資料`、`upgrade_20191222.sql` 的 `伺服器狀態資料`、`upgrade_20200327.sql` 的 `內部變數資料`，以及 `upgrade_20200808.sql` 的 `現金道具資料`、`現金道具資料_自訂`。前三者是歷史刪除項目；後兩者沒有在目前 SQL 檔案中找到建表定義，且目前伺服器原始碼沒有找到以這兩個表名進行 SQL 存取的程式碼。這些升級檔只能依原始資料庫版本及遷移路徑個別判斷，不可對全新資料庫批次執行。
- 特別注意：`upgrade_20200808.sql` 除了修改多張現存表，也會修改上述兩張找不到建表定義的現金道具表；若直接整份執行，可能在執行到不存在的表時中斷，且前面已成功的 DDL 不會自動回復。未確認來源資料庫結構前，不可執行整份腳本。
- `upgrade_20221218.sql` 使用 7 處 `ROW_NUMBER() OVER (...)` 視窗函式；唯讀語法探測在目前 MySQL 5.5.62 回報錯誤 1305（`ROW_NUMBER` 函式不存在），確認此伺服器不能執行該語法。該檔另有 `cancel;` 安全停用指令，原始註解要求使用者確認後才移除／註解該行。整份升級檔未執行；即使解除安全停用，也須先升級 MySQL 或重新設計遷移 SQL。
- 本次已完成唯讀靜態檢查及 `git diff --check -- sql-files`，檢查結束代碼為 0。尚未在隔離測試資料庫執行全部 SQL，因此不宣稱所有 SQL 已通過 MySQL 實際匯入測試。
- SQL 道具／怪物資料表設定已於 2026-12-02 完成同步：12 個 PRE／RE 設定值均與中文 SQL DDL 一致；程式會依 RENEWAL 編譯旗標選用 renewal- 前綴設定，PRE 編譯則忽略該前綴。use_sql_db 目前仍為 no，因此現行伺服器繼續使用 YAML。
- 2026-12-02 已同步 `conf/inter_athena.conf` 中 12 個 SQL 道具／怪物／怪物技能資料表設定值，與對應 12 份 SQL DDL 的中文表名逐一一致。最長名稱 `怪物技能資料_重力自訂` 為 UTF-8 31 bytes，可放入 `map.cpp` 既有 32-byte 資料表名稱緩衝區（保留結尾 NUL）；其餘名稱亦通過長度檢查。`use_sql_db` 維持 `no`，本次沒有啟用 SQL 道具／怪物資料庫模式，也沒有啟動或重啟伺服器。若日後啟用 SQL 模式，仍須在隔離測試環境驗證 PRE／RE 組態載入及資料讀取。修改前設定檔備份位於 `%TEMP%\HadePanda_inter_athena_before_sql_table_names_20261202_123729.conf`。
- 本次沒有匯入或修改 `ragnarok`，沒有執行任何升級腳本，沒有 Commit／Push。

### PRE／RE SQL 資料內容與欄位稽核（2026-12-02）

- PRE 道具主表 DDL 為 101 欄；裝備、其他、可使用道具資料檔分別有 2,018、2,247、1,905 筆 REPLACE，合計 6,170 筆。PRE 自訂道具檔建立 101 欄資料表並附 64 筆資料。
- RE 道具主表 DDL 為 111 欄；裝備、其他、可使用道具資料檔分別有 7,744、5,287、3,642 筆 REPLACE，合計 16,673 條寫入；其中 ID 22814 會由後續可使用道具定義覆寫，最終為 16,672 個唯一 ID。RE 自訂道具檔建立 111 欄資料表並附 66 筆資料。
- PRE 怪物資料表為 160 欄、含 1,008 筆資料；RE 怪物資料表為 162 欄、含 2,066 筆資料。兩套自訂怪物資料表只建立空表，等待管理員加入自訂資料。
- PRE 怪物技能資料表為 19 欄、含 5,512 筆資料；RE 怪物技能資料表為 19 欄、含 11,634 筆資料。技能資料使用無欄位清單的位置式寫入，逐筆檢查均為 19 個值。兩套自訂怪物技能資料表只建立空表。
- 道具資料檔中所有明確指定的寫入欄位均存在於相應 DDL，未知欄位 0；怪物及怪物技能資料表的明確欄位亦無未知欄位。此為靜態欄位／語句檢查，尚未等同於 MySQL 實際匯入測試。
- map.cpp 會檢查 RENEWAL 編譯旗標：RENEWAL 編譯時移除設定鍵 renewal- 前綴並採用 RE 表名；PRE 編譯時忽略 renewal- 設定行。因此只應匯入與伺服器編譯模式相符的一套資料表。
- 建表檔中的 DROP TABLE IF EXISTS 會刪除既有資料表後重建；若表內已存放自訂資料，重新匯入會造成資料遺失。匯入前必須備份，並且只在全新或確認可重建的 SQL 模式資料庫執行。
- 目前 use_sql_db=no，這些 PRE／RE SQL 資料檔不需要匯入目前的 ragnarok；該次紀錄為匯入前的靜態稽核狀態；後續實際匯入及驗證結果見下方紀錄。

### PRE／RE 一鍵匯入整合檔（2026-12-02）

為減少 Navicat Premium 逐一選取多個 SQL 檔案的操作，新增兩份獨立整合檔；每份均依照原有九個來源檔案的相依順序串接，並在每個區段前保留來源檔名標記：

- `hadepanda_pre_all_in_one.sql`：PRE（非 RENEWAL）模式，整合 `item_db.sql`、`item_db_equip.sql`、`item_db_etc.sql`、`item_db_usable.sql`、`item_db2.sql`、`mob_db.sql`、`mob_db2.sql`、`mob_skill_db.sql`、`mob_skill_db2.sql`。
- `hadepanda_re_all_in_one.sql`：RE（RENEWAL）模式，整合對應的九個 `*_re.sql`／RE 道具資料檔。

兩份整合檔只合併原始 SQL 內容，未修改原始資料列或 SQL 語句；使用 UTF-8 無 BOM 儲存。檢查結果：兩份檔案各有 9 個來源區段，均未包含 `USE`、`CREATE DATABASE`、`DROP DATABASE`、`SOURCE` 或 `DELIMITER` 指令。PRE 整合檔含 6 個建表語句及 12,754 個 `REPLACE INTO` 語句；RE 整合檔含 6 個建表語句及 30,439 個 `REPLACE INTO` 語句。

使用方式：先在 Navicat Premium 選取 `hadepanda_pre_test`，再執行 PRE 整合檔；另選取 `hadepanda_re_test`，再執行 RE 整合檔。兩份檔案不會自行建立或切換資料庫。PRE 與 RE 不可混合匯入；整合檔保留原始 `DROP TABLE IF EXISTS`，重新執行可能清除既有資料。整合檔建立時先完成靜態檢查；後續已在隔離測試資料庫完成實際匯入及資料筆數驗證，結果見下方紀錄。正式 `ragnarok` 未受操作。

### PRE／RE 測試資料庫匯入驗證（2026-12-02）

使用者已在 Navicat Premium 分別將兩份整合檔匯入隔離測試資料庫 `hadepanda_pre_test` 與 `hadepanda_re_test`。2026-12-02 使用者再以 `COUNT(*)` 查詢 12 張資料表，並回傳完整結果集；實際筆數與來源 SQL 靜態統計的預期筆數 12／12 全部相符。下表記錄的是使用者從測試資料庫查得的實際筆數：

| 模式 | 資料表 | 實際筆數（COUNT(*)） | 核對結果 |
|---|---|---:|---|
| PRE | `道具資料` | 6,170 | 符合來源預期筆數 |
| PRE | `道具資料_自訂` | 64 | 符合來源預期筆數 |
| PRE | `怪物資料` | 1,008 | 符合來源預期筆數 |
| PRE | `怪物資料_自訂` | 0 | 符合預期（空表） |
| PRE | `怪物技能資料` | 5,512 | 符合來源預期筆數 |
| PRE | `怪物技能資料_自訂` | 0 | 符合預期（空表） |
| RE | `道具資料_重力` | 16,672 | 符合來源 SQL 最終唯一 ID 數 |
| RE | `道具資料_重力自訂` | 66 | 符合來源預期筆數 |
| RE | `怪物資料_重力` | 2,066 | 符合來源預期筆數 |
| RE | `怪物資料_重力自訂` | 0 | 符合預期（空表） |
| RE | `怪物技能資料_重力` | 11,634 | 符合來源預期筆數 |
| RE | `怪物技能資料_重力自訂` | 0 | 符合預期（空表） |

RE 道具主表的原始 SQL 有 16,673 條 `REPLACE INTO` 寫入，但只有 16,672 個不同的道具 ID。已直接掃描整合檔並以雜湊集合核對，唯一重複的 ID 為 `22814`，出現兩次：較早的 `item_db_re_etc.sql` 寫入 `Cat_Hand_Ticket`（Etc），後續 `item_db_re_usable.sql` 再寫入 `CatPaw_Ticket`（Usable）。`REPLACE INTO` 會依主鍵以後寫入的資料取代先前資料，因此匯入後保留一筆 ID `22814`。Navicat Premium 實際 `COUNT(*)` 查得 16,672 筆，與來源 SQL 最終唯一 ID 數相符，不是匯入漏資料。

此 ID 的後寫入資料屬於可使用道具，且原始來源明確以 `REPLACE INTO` 表達覆寫；因此保留兩筆來源 SQL，不刪除其中一筆、不改 ID，也不手動補資料。若未來要變更道具定義，應先確認上游資料庫的設計意圖，再同步修改來源與整合檔。

RE 道具 ID 22814 的最終資料已由使用者在 Navicat Premium 查詢確認為 `CatPaw_Ticket`（Usable）；12 張表的實際 `COUNT(*)` 結果亦已由使用者回傳，全部與來源 SQL 預期筆數相符。此驗證由使用者在 Navicat Premium 執行，並非本機程式直接連線 MySQL。正式資料庫 `ragnarok` 未修改，`use_sql_db` 仍維持 `no`，沒有啟用 SQL 道具／怪物模式，也沒有 Commit／Push。
### PRE／RE 測試資料庫實際欄位結構查核（2026-12-02）

使用者在 Navicat Premium 查詢 `information_schema.COLUMNS` 與 `information_schema.TABLES`，回傳 `hadepanda_pre_test`、`hadepanda_re_test` 共 12 張資料表的實際欄位數、允許 NULL 欄位數及儲存引擎。結果如下：

| 模式 | 資料表 | 實際欄位數 | 允許 NULL 欄位數 | 儲存引擎 |
|---|---|---:|---:|---|
| PRE | `道具資料` | 101 | 98 | MyISAM |
| PRE | `道具資料_自訂` | 101 | 100 | MyISAM |
| PRE | `怪物資料` | 160 | 157 | MyISAM |
| PRE | `怪物資料_自訂` | 160 | 159 | MyISAM |
| PRE | `怪物技能資料` | 19 | 8 | MyISAM |
| PRE | `怪物技能資料_自訂` | 19 | 8 | MyISAM |
| RE | `道具資料_重力` | 111 | 108 | MyISAM |
| RE | `道具資料_重力自訂` | 111 | 110 | MyISAM |
| RE | `怪物資料_重力` | 162 | 159 | MyISAM |
| RE | `怪物資料_重力自訂` | 162 | 161 | MyISAM |
| RE | `怪物技能資料_重力` | 19 | 8 | MyISAM |
| RE | `怪物技能資料_重力自訂` | 19 | 8 | MyISAM |

核對結果：12 張資料表的實際欄位數全部與整合 SQL DDL 的靜態統計相符。道具及怪物自訂表的允許 NULL 欄位數均比主表多 2，與 `name_aegis`、`name_english` 在自訂表允許 NULL 的 DDL 差異一致；怪物技能主表與自訂表的允許 NULL 欄位數相同。12 張表的實際儲存引擎全部為 MyISAM，與本次匯入後資料庫回報一致；本次只記錄現況，不轉換為 InnoDB。

此結果是使用者從兩個隔離測試資料庫回傳的實際 `information_schema` 查詢結果，足以確認欄位數、允許 NULL 欄位數及儲存引擎；並未逐欄比對所有欄位名稱、型別、預設值及索引，也不代表遊戲伺服器已完成 PRE／RE SQL 模式讀取測試。正式資料庫 `ragnarok` 未受影響。
### PRE／RE SQL 欄位結構靜態複核（2026-12-02）

已直接讀取兩份整合 SQL 的六張資料表 DDL，逐欄統計欄位數、欄位名稱順序、欄位型別／NULL 屬性及索引；並逐一核對 `conf/inter_athena.conf` 的 12 個 PRE／RE 資料表設定值。

| 模式 | 資料表 | 欄位數 | 主鍵／索引 |
|---|---|---:|---|
| PRE | `道具資料` | 101 | `PRIMARY KEY (id)`、`UNIQUE INDEX (name_aegis)` |
| PRE | `道具資料_自訂` | 101 | `PRIMARY KEY (id)`、`UNIQUE INDEX (name_aegis)` |
| PRE | `怪物資料` | 160 | `PRIMARY KEY (id)` |
| PRE | `怪物資料_自訂` | 160 | `PRIMARY KEY (id)` |
| PRE | `怪物技能資料` | 19 | DDL 未定義主鍵／索引 |
| PRE | `怪物技能資料_自訂` | 19 | DDL 未定義主鍵／索引 |
| RE | `道具資料_重力` | 111 | `PRIMARY KEY (id)`、`UNIQUE INDEX (name_aegis)` |
| RE | `道具資料_重力自訂` | 111 | `PRIMARY KEY (id)`、`UNIQUE INDEX (name_aegis)` |
| RE | `怪物資料_重力` | 162 | `PRIMARY KEY (id)` |
| RE | `怪物資料_重力自訂` | 162 | `PRIMARY KEY (id)` |
| RE | `怪物技能資料_重力` | 19 | DDL 未定義主鍵／索引 |
| RE | `怪物技能資料_重力自訂` | 19 | DDL 未定義主鍵／索引 |

六組主表／自訂表的欄位名稱與順序均相同；三組怪物技能表的欄位定義亦完全一致。道具及怪物主表與自訂表各有兩個欄位的 NULL 屬性不同：`name_aegis`、`name_english` 在自訂表允許 NULL，主表則為 NOT NULL（道具表另有空字串預設值）。這是目前來源 DDL 的既有差異，本次不擅自統一，以免改變自訂資料表的既定寫入行為。上述靜態複核完成後，使用者已在 Navicat Premium 實際查詢兩個隔離測試資料庫的 `information_schema`；12 張表的實際欄位數、允許 NULL 欄位數及儲存引擎結果見上方「PRE／RE 測試資料庫實際欄位結構查核」章節。

`conf/inter_athena.conf` 中 12 個設定鍵及中文資料表名稱均逐一找到且各只有一筆完全相符設定；`map.cpp` 依 `RENEWAL` 編譯旗標選擇 PRE／RE 設定。所有名稱均符合既有 32-byte 資料表名稱緩衝區限制。本段記錄的是 SQL DDL、設定檔及程式碼的靜態核對；其後使用者已透過 Navicat Premium 查詢 `information_schema`，實際欄位結構結果見上方查核章節。

### PRE／RE SQL 模式伺服器載入測試前置檢查（2026-12-02）

- 已檢查 `map.cpp`：`use_sql_db` 會控制地圖伺服器是否從 SQL 載入道具、怪物及怪物技能資料；SQL 載入函式分別讀取主表與自訂表。
- PRE／RE 資料表名稱由 `RENEWAL` 編譯旗標決定。RE 編譯時會讀取 `renewal-` 前綴設定；PRE 編譯時忽略該前綴設定。因此 PRE、RE 必須分開使用相符的執行檔與測試資料庫。
- 地圖伺服器的 `mmysql_handle` 與 `qsmysql_handle` 都連線到 `map_server_db`。`sql_db_db` 會設定其預設資料庫名稱，而 `map_server_db` 可另外覆寫；目前設定檔沒有獨立指定 `map_server_db`。
- 現有 `hadepanda_pre_test`、`hadepanda_re_test` 只有各自六張道具／怪物／技能資料表，並非完整地圖伺服器資料庫。為避免其他地圖伺服器 SQL 功能因缺少資料表而失敗，正式啟動測試前應建立兩份隔離的完整測試資料庫（以完整 `ragnarok` 測試副本為基礎，再分別放入 PRE 或 RE 六張資料表），並在獨立測試設定中將 `map_server_db` 指向對應測試庫。
- 目前 `conf/inter_athena.conf` 的 `use_sql_db` 仍為 `no`；尚未執行 PRE／RE SQL 模式伺服器載入測試。未修改目前共用設定、未啟動或重啟任何伺服器，正式資料庫 `ragnarok` 未受影響。下一階段須先完成隔離測試資料庫副本及獨立設定，再分別以 PRE／RE 相符執行檔測試。

### 完整 runtime 測試資料庫複製與驗證（2026-12-02）

- 來源 `ragnarok` 保持唯讀；傳輸前有確認來源 71 張資料表，兩個目標各有 6 張 PRE／RE 專用表，與來源表名沒有衝突。
- 首次 Navicat 傳輸因連線類型設定錯誤回報 `80050010: Invalid Connection Type`。失敗後檢查目標仍各為 6 張表，沒有部分寫入；改由下拉選單選取實際連線與目標資料庫後重試。
- `ragnarok` → `hadepanda_pre_runtime_test` 與 `ragnarok` → `hadepanda_re_runtime_test` 兩次 Navicat 資料傳輸皆顯示成功，傳輸 71 個來源物件，0 個錯誤。傳輸選項未勾選建立前刪除目標物件。
- 完成後來源仍為 71 張表；PRE 與 RE 目標各為 77 張表。每個目標皆有 71 張同名來源表、缺少來源表 0 張，並保留各自原有的 6 張專用表。
- PRE 專用表：`怪物技能資料`、`怪物技能資料_自訂`、`怪物資料`、`怪物資料_自訂`、`道具資料`、`道具資料_自訂`。
- RE 專用表：`怪物技能資料_重力`、`怪物技能資料_重力自訂`、`怪物資料_重力`、`怪物資料_重力自訂`、`道具資料_重力`、`道具資料_重力自訂`。
- 對 71 張同名來源表核對結果：每表列數差異 0、引擎差異 0、欄位數差異 0、索引項目數差異 0。完整欄位定義（名稱、型別、可空、預設值、額外屬性、字元集與定序）差異為 0；索引項目缺漏與索引屬性（欄位、唯一性、排序、子部份、可空及類型）差異也皆為 0。
- 引擎分布：來源為 70 張 MyISAM、1 張 InnoDB；每個目標為 76 張 MyISAM、1 張 InnoDB。
- `information_schema.TABLES.TABLE_ROWS` 列數總和：來源 56、PRE 12,810、RE 30,494。PRE 與 RE 的 6 張專用表分別合計 12,754 與 30,438 列。來源唯一的 InnoDB 表 `效果腳本資料` 以實際 `COUNT(*)` 核對，來源及兩個目標皆為 0 列。
- 列數驗證以逐表列數與資訊結構核對完成，沒有執行逐列內容雜湊比對；MyISAM 的 `TABLE_ROWS` 為資訊結構統計值。上述檢查沒有修改來源資料。
- 本次未啟動或重新啟動服務、未變更共用設定、未提交或推送版本控制變更；未記錄或揭露資料庫憑證。


### PRE／RE 模組 SQL 合併清理（2026-12-02）

原先依序匯入的 18 個 PRE／RE 模組 SQL 已合併至 `hadepanda_pre_all_in_one.sql` 與 `hadepanda_re_all_in_one.sql`，並已從 `sql-files` 移除。CI 初始化腳本 `tools/ci/sql.sh`、`tools/ci/sql.bat` 已改為各執行一次 PRE 與 RE 整合檔，保持原先建立兩套 SQL 資料表的流程。

移除清單：`item_db.sql`、`item_db_equip.sql`、`item_db_etc.sql`、`item_db_usable.sql`、`item_db2.sql`、`mob_db.sql`、`mob_db2.sql`、`mob_skill_db.sql`、`mob_skill_db2.sql`、`item_db_re.sql`、`item_db_re_equip.sql`、`item_db_re_etc.sql`、`item_db_re_usable.sql`、`item_db2_re.sql`、`mob_db_re.sql`、`mob_db2_re.sql`、`mob_skill_db_re.sql`、`mob_skill_db2_re.sql`。

本段記錄的是首次整合清理；其後依使用者選擇，`compatibility`、`tools` 與 `upgrades` 亦已移除，最終目錄狀態見文件末尾。

### PRE／RE SQL 清理後測試結果（2026-12-02）

- `tools/ci/sql.sh` 已用 Bash 語法檢查（`bash -n`），結果通過。
- 靜態檢查確認 `tools/ci/sql.sh`、`tools/ci/sql.bat` 先匯入 `hadepanda_full_install.sql`，再各匯入 PRE 與 RE 一鍵整合檔；兩支腳本均無已移除的 18 個模組檔引用。
- `git diff --check -- sql-files/README.md tools/ci/sql.sh tools/ci/sql.bat` 通過。
- PRE／RE 一鍵整合 SQL 先前已在隔離的 `hadepanda_pre_test`、`hadepanda_re_test` 實際匯入，資料筆數及欄位結構核對結果見前述測試紀錄；此次刪除只移除來源模組檔，未修改整合 SQL。
- 未執行完整 CI 初始化，因為該腳本會建立並寫入 `ragnarok`，與來源資料庫唯讀限制衝突；也未啟動或重啟服務。

- 補充唯讀掃描：全專案執行腳本與程式碼中未發現 18 個已移除模組檔名的引用。後續清理已依使用者選擇移除 `compatibility`、`tools`、`upgrades` 三個資料夾。

### 最終清理前的相容性與工具測試紀錄（2026-12-02，歷史）

- 在 Navicat Premium 對四份 `compatibility` 檢視定義各取出 `SELECT` 查詢本體，限定對應隔離 runtime 測試庫並加上 `LIMIT 1` 執行；未執行 `DROP VIEW`／`CREATE VIEW`，未變更資料庫結構。
- `item_db_compat.sql`（PRE 主道具，`hadepanda_pre_runtime_test`）、`item_db2_compat.sql`（PRE 自訂道具，同庫）、`item_db_re_compat.sql`（RE 主道具，`hadepanda_re_runtime_test`）、`item_db2_re_compat.sql`（RE 自訂道具，同庫）均成功回傳資料列，4／4 通過基本欄位／運算式查詢測試；修正 `equip_level` CASE 後，四份完整 `SELECT` 查詢本體再次以唯讀方式執行，仍全部成功，4／4 通過。
- 此測試只驗證至少一筆資料可通過檢視查詢，不代表全表每筆資料、所有分支結果或外部控制面板整合均已驗證。四份定義的 `equip_level` CASE 原先重複判斷 `equip_level_min`；已在四份檔案加入正確的 `equip_level_max > 0` 分支：`item_db_compat.sql`、`item_db2_compat.sql`、`item_db_re_compat.sql`、`item_db2_re_compat.sql`。
- 修正前的唯讀 COUNT 統計：`COALESCE(equip_level_min,0)=0 AND COALESCE(equip_level_max,0)>0` 在 PRE 主表 0 筆、PRE 自訂表 0 筆、RE 主表 5 筆、RE 自訂表 0 筆。受影響 RE 道具 ID／名稱為 2885 `Mother_Heart`、2940 `Ninja_Manual`、2941 `Gunslinger_Manual`、2942 `Taekwon_Manual`、19256 `Mobile_BeginnerMark`。修正後以檔案中的 CASE 對 RE 主表這 5 筆重新執行唯讀 SELECT，五筆均成功回傳非空的最高裝備等級（依 ID 順序為 120、12、12、12、99）；未建立或修改資料庫檢視表。
- 工具 SQL 冒煙測試：四個道具匯出查詢原本直接讀新版資料表，4／4 均因缺少 `name_japanese` 欄位失敗；已改為讀取對應 compatibility 檢視。其 SELECT 欄位組合再以相容檢視定義作為唯讀來源測試，PRE／RE 主表與自訂表 4／4 成功回傳。未執行 `INTO OUTFILE`，因此沒有建立輸出檔，也未驗證 MySQL `FILE`／`secure-file-priv` 實際設定。
- `convert_passwords.sql` 僅以不含帳號資料的測試字串確認 MySQL `MD5()` 函式可用；未執行帳號密碼 `UPDATE`。兩個引擎轉換工具共指定 51 張表，唯讀查核確認在 PRE runtime 測試庫 51 張均存在、缺漏 0 張；未執行任何 `ALTER TABLE`。
- `upgrades` 的 66 份歷史遷移 SQL 未在資料庫執行：缺少各版本遷移前的對應資料庫快照，直接套用到目前 runtime 測試庫可能造成部分結構變更後中斷。另完成唯讀結構掃描：66 檔共 262 個分號結尾語句，未發現未閉合字串、註解或不平衡括號；這只能排除部分檔案結構問題，不等同於 MySQL 版本語法或遷移效果測試。


### 最終目錄狀態（2026-12-02）

依使用者確認，`sql-files` 目前僅保留以下三個 SQL 整合檔與本 README：

- `hadepanda_full_install.sql`
- `hadepanda_pre_all_in_one.sql`
- `hadepanda_re_all_in_one.sql`
- `README.md`

`compatibility`、`tools`、`upgrades` 及原先分開匯入的 PRE／RE 模組 SQL 均已移除。本文較早章節中提到這些檔案的用途、測試或筆數，皆為清理前的歷史紀錄，不代表檔案目前仍在目錄內。

### 三個整合 SQL 的唯讀結構盤點（2026-12-02）

- `hadepanda_full_install.sql`：靜態掃描找到 71 個不重複的 `CREATE TABLE IF NOT EXISTS` 定義、55 個 `INSERT`／`REPLACE` 寫入語句，沒有 `DROP TABLE`，也沒有 `USE`、`CREATE DATABASE`、`DROP DATABASE`、`SOURCE` 或 `DELIMITER` 指令。
- `hadepanda_pre_all_in_one.sql`：6 個不重複建表定義、6 個 `DROP TABLE IF EXISTS`、12,754 個 `INSERT`／`REPLACE` 寫入語句；沒有資料庫切換、建／刪資料庫、`SOURCE` 或 `DELIMITER` 指令。
- `hadepanda_re_all_in_one.sql`：6 個不重複建表定義、6 個 `DROP TABLE IF EXISTS`、30,439 個 `INSERT`／`REPLACE` 寫入語句；沒有資料庫切換、建／刪資料庫、`SOURCE` 或 `DELIMITER` 指令。
- 全新安裝檔的 71 個資料表名稱與 PRE、RE 各自六張專用表名稱的交集皆為 0；因此這三份檔案的資料表名稱互不重疊。
- 本次為唯讀靜態檢查；沒有重新匯入 SQL，也沒有修改任何資料庫。PRE／RE 整合檔先前的隔離匯入結果見上方實際驗證紀錄。全新安裝檔含 55 個資料寫入語句，且目前 runtime 目標已含同名資料表；本次未對既有資料庫重跑，以免改動現有資料。靜態盤點不等於在空白 MySQL 資料庫完成實際匯入測試。
