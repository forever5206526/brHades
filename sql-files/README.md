# SQL 匯入檔案

## SQL 匯入檔案說明

此目錄中的檔案是用來建立 SQL 資料表的基本指令碼，供初次安裝及後續更新時使用。

### 全新安裝

---

初次安裝時，請將以下檔案匯入主要資料庫：

注意：資料庫名稱定義於 `conf/inter_athena.conf::map_server_db`。

* `main.sql`－包含伺服器一般運作所需的資料表。
* `web.sql`－包含 Web 服務所需的資料表。
* `roulette_default_data.sql`－包含客戶端輪盤遊戲所需的資料。

初次安裝時，以下檔案也可以匯入主要資料庫，但強烈建議另外建立日誌專用資料庫並匯入其中：

注意：資料庫名稱定義於 `conf/inter_athena.conf::log_db_db`。

* `logs.sql`－包含伺服器事件記錄所需的資料表。

若伺服器設定為讀取 SQL 資料庫，請將以下檔案匯入主要資料庫：

注意：若 `conf/inter_athena.conf::use_sql_db` 設為 `yes`，請繼續匯入以下檔案；若設為其他值，則可略過。無須匯入所有檔案，只需匯入符合伺服器運作模式的檔案。

* `item_db.sql`－預先更新版（Pre-Renewal）道具資料表結構。
* `item_db_equip.sql`－預先更新版裝備道具資料。
* `item_db_etc.sql`－預先更新版其他類型道具資料。
* `item_db2.sql`－預先更新版道具資料（匯入資料）。
* `item_db_re.sql`－更新版（Renewal）道具資料表結構。
* `item_db_re_equip.sql`－更新版裝備道具資料。
* `item_db_re_etc.sql`－更新版其他類型道具資料。
* `item_db_re_usable.sql`－更新版可使用道具資料。
* `item_db_usable.sql`－預先更新版可使用道具資料。
* `item_db2_re.sql`－更新版道具資料（匯入資料）。
* `mob_db.sql`－預先更新版怪物資料。
* `mob_db2.sql`－預先更新版怪物資料（匯入資料）。
* `mob_db_re.sql`－更新版怪物資料。
* `mob_db2_re.sql`－更新版怪物資料（匯入資料）。
* `mob_skill_db.sql`－預先更新版怪物技能資料。
* `mob_skill_db2.sql`－預先更新版怪物技能資料（匯入資料）。
* `mob_skill_db_re.sql`－更新版怪物技能資料。
* `mob_skill_db2_re.sql`－更新版怪物技能資料（匯入資料）。

### 更新

---

隨著時間推移，專案會加入新功能並進行效能最佳化，因此可能需要同步變更 SQL 結構。`upgrades` 目錄內存放附有日期的 SQL 更新檔。

若初次安裝後曾套用需要資料庫更新的版本，這些更新檔通常只需執行一次。當資料庫結構與伺服器要求不符時，伺服器主控台會顯示 SQL 錯誤，可據此判斷是否需要套用更新。

### 相容性

---

`compatibility` 目錄包含 SQL 檢視表（View），供控制面板或網站讀取曾經變更結構的資料表。

這些檔案屬於選用匯入項目；但若網站需要讀取採用新版 YAML 格式的道具資料庫，未建立以下檢視表時，相關網站功能可能無法正常運作：

* `item_db_compat.sql`－為 `item_db` 建立檢視表。
* `item_db2_compat.sql`－為 `item_db2`（匯入資料）建立檢視表。
* `item_db_re_compat.sql`－為 `item_db_re` 建立檢視表。
* `item_db2_re_compat.sql`－為 `item_db2_re`（匯入資料）建立檢視表。

### 工具

---

`tools` 目錄包含一些簡單的資料庫調整工具，可依管理員需求選擇使用。

* `convert_engine_innodb.sql`－將 SQL 資料表引擎轉換為 InnoDB。
* `convert_engine_myiasm.sql`－將 SQL 資料表引擎轉換為 MyISAM。
* `convert_passwords.sql`－將登入資料表中的密碼值轉換為 MD5。

以下工具可將自訂 SQL 道具資料轉換為 TXT，再轉換為 YAML。請依需求修改查詢中的 `INTO OUTFILE`，指定輸出檔案的目的路徑。

執行這些查詢時，使用者必須具備 `FILE` 權限。此外，也必須設定或停用 MySQL 的 `secure-file-priv` 限制。

* `item_db_re_to_txt.sql`－將更新版道具資料表匯出為 TXT。
* `item_db_to_txt.sql`－將預先更新版道具資料表匯出為 TXT。
* `item_db2_re_to_txt.sql`－將更新版道具資料表（匯入資料）匯出為 TXT。
* `item_db2_to_txt.sql`－將預先更新版道具資料表（匯入資料）匯出為 TXT。

### 注意事項

---

Web 伺服器必須能夠讀取 Login 伺服器的 `login` 資料表，以及 Char 伺服器的 `guild` 資料表。
