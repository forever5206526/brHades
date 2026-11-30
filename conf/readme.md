# 設定檔匯入目錄

## 匯入目錄的用途

`import/` 目錄可讓您調整伺服器設定，而不必直接修改主要的 `/conf/` 與 `/db/` 檔案。

將自訂設定放入這兩個位置各自的 `import/` 目錄後，未來更新伺服器時，核心檔案就不必反覆處理自訂修改造成的衝突。您只需保留自己的變更，其餘內容即可隨上游版本更新。

## 運作方式

請將 `import` 理解為「覆寫」。只需把已修改或希望覆寫的設定項目放入匯入檔案。

例如，架設伺服器時，通常會調整部分設定以符合自己的需求。以下示範如何正確使用 `/conf/import/` 目錄。（`/db/import/` 的範例請參閱 [/db/readme.md](/db/readme.md)。）

### 登入伺服器

需求：使用 MD5 密碼，並停用以 `_m/f` 建立帳號的方式。

#### /conf/import/login_conf.txt

```
new_account: no
use_MD5_passwords: yes
```

### 角色伺服器

需求：將伺服器名稱改為「Odin」。

#### /conf/import/char_conf.txt

```
server_name: Odin
```

### 地圖伺服器

需求：隱藏所有錯誤訊息，並新增自訂地圖。

#### /conf/import/map_conf.txt

```
// 透過省略特定類型訊息，讓伺服器輸出更精簡：
// 16：隱藏一般錯誤與 SQL 錯誤訊息。
console_silent: 16
map: 1@toy
map: 1@valley
map: shops
```

### 伺服器間通訊

需求：使用 MySQL 資料表，而不是文字檔。

#### /conf/import/inter_conf.txt

```
use_sql_db: yes
```

### 紀錄設定

需求：記錄所有物品及所有聊天訊息。

#### /conf/import/log_conf.txt

```
log_filter: 1
// 記錄聊天（全域、密語、隊伍、公會、主頻道、氏族）（註 3）
// log_chat: 63 代表記錄所有聊天內容
log_chat: 63
```

### 戰鬥設定

需求：調整各種遊戲機制。凡是原本應設定於 `/conf/battle/` 目錄的項目，都可以放入 `import/battle_conf.txt`。為了方便確認設定來源，建議在每組設定前註明原始設定檔名稱。

#### /conf/import/battle_conf.txt

```
// guild.conf
guild_exp_limit: 90

// items.conf
vending_over_max: no
vending_tax: 100
weapon_produce_rate: 200
potion_produce_rate: 200
produce_item_name_input: 0x03

// misc.conf
duel_time_interval: 2
at_mapflag: yes
at_monsterignore: yes
cashshop_show_points: yes
hide_fav_sell: yes
// 登入時是否顯示信箱狀態。
// 預設值：0
// 0 = 否
// 1 = 是
// 2 = 僅在有未讀郵件時顯示
mail_show_status: 2

// monster.conf
show_mob_info: 3

// party.conf
party_hp_mode: 1
display_party_name: yes

// pet.conf
pet_rename: yes

// player.conf
max_aspd: 196
max_third_aspd: 196
max_extended_aspd: 196
vip_disp_rate: no

// status.conf
debuff_on_logout: 3
```

強烈建議所有人善用此系統。只要使用 `import/` 目錄，大部分 Git 更新衝突都能避免。
