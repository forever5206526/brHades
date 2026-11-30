# 資料庫匯入目錄

## 匯入目錄的用途

`import/` 目錄可讓您新增或覆寫資料庫設定，而不必直接修改主要的 `/conf/` 與 `/db/` 檔案。

將自訂資料放入對應的 `import/` 目錄後，未來更新伺服器時，核心資料檔就不必反覆處理自訂修改造成的衝突。您只需保留自己的變更，其餘內容即可隨上游版本更新。

## 運作方式

請將 `import` 理解為「覆寫」。只需把新增或希望覆寫的資料項目放入匯入檔案。

以下示範如何正確使用 `/db/import/` 目錄。（設定檔的範例請參閱 [/conf/readme.md](/conf/readme.md)。）

### 成就

需求：新增自訂成就，一項可由 NPC 腳本給予玩家，另一項可提供給管理員。

#### /db/import/achievement_db.yml

```yaml
- Id: 280000
  Group: None
  Name: Emperio
  Reward:
    TitleId: 1035
  Score: 50
- Id: 280001
  Group: None
  Name: Staff
  Reward:
    TitleId: 1036
  Score: 50
```

### 副本

需求：新增自訂家園副本。

#### /db/import/instance_db.yml

```yaml
- Id: 35
  Name: Home
  IdleTimeOut: 900
  Enter:
    Map: 1@home
    X: 24
    Y: 6
  AdditionalMaps:
    - Map: 2@home
    - Map: 3@home
```

### 怪物別名

需求：讓波利使用巴風特的外觀。

#### /db/import/mob_avail.yml

```yaml
- Mob: PORING
  Sprite: BAPHOMET
```

### 自訂地圖

需求：新增自訂地圖。必須先將地圖名稱加入 `import/map_index.txt`，再將地圖資料加入 `import/map_cache.dat`，地圖伺服器才能載入。

#### /db/import/map_index.txt

```
1@home	1250
2@home
3@home
ev_has
shops
prt_pvp
```

### 物品交易限制

需求：限制指定物品不可交易、販售、丟棄、存入倉庫等。

#### /db/import/item_db.yml

```yaml
- Id: 34000 # 舊綠色箱子
  Trade:
    NoDrop: true
    NoTrade: true
    TradePartner: true
    NoSell: true
    NoCart: true
    NoStorage: true
    NoGuildStorage: true
    NoMail: true
    NoAuction: true
- Id: 34001 # 房屋鑰匙
  Trade:
    NoDrop: true
    NoTrade: true
    TradePartner: true
    NoSell: true
    NoCart: true
    NoStorage: true
    NoGuildStorage: true
    NoMail: true
    NoAuction: true
- Id: 34002 # 聲望日誌
  Trade:
    NoDrop: true
    NoTrade: true
    TradePartner: true
    NoSell: true
    NoCart: true
    NoStorage: true
    NoGuildStorage: true
    NoMail: true
    NoAuction: true
```

### 自訂任務

需求：在 quest_db 中新增自訂任務。

#### /db/import/quest_db.yml

```yaml
- Id: 89001
  Title: "聲望任務"
- Id: 89002
  Title: "聲望任務"
```

強烈建議所有人善用此系統。只要使用 `import/` 目錄，大部分 Git 更新衝突都能避免。
