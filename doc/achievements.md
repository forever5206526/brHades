# 成就資料庫結構

## 目錄

1. [ID](#id)
2. [群組](#group)
   1. [有效群組](#valid-groups)
3. [名稱](#name)
4. [目標](#targets)
5. [條件](#condition)
6. [地圖](#map)
7. [相依成就](#dependents)
8. [獎勵](#rewards)
9. [成就點數](#score)
10. [範例](#example)

### ID <a name="id"></a>

成就的唯一識別碼。

### 群組 <a name="group"></a>

成就群組類型。每種類型都會呼叫特定的目標條件檢查。

#### 有效群組 <a name="valid-groups"></a>

<ul>
  <li><code>None</code> - 可用於透過腳本授予、且沒有觸發事件的自訂成就。</li>
  <li><code>Add_Friend</code> - 玩家新增好友時觸發。</li>
  <li><code>Adventure</code> - 不會自動觸發，必須透過腳本指令 achievementcomplete 觸發。</li>
  <li><code>Baby</code> - 玩家轉職為養子職業時觸發。</li>
  <li><code>Battle</code> - 玩家擊殺怪物時觸發。</li>
  <li><code>Chatting</code> - Aegis 在玩家與 NPC 對話時使用；透過腳本指令 achievementupdate 觸發。</li>
  <li><code>Chatting_Count</code> - 玩家開啟聊天室且有其他玩家加入時觸發。</li>
  <li><code>Chatting_Create</code> - 玩家建立聊天室時觸發。</li>
  <li><code>Chatting_Dying</code> - 玩家開啟聊天室期間死亡時觸發。</li>
  <li><code>Eat</code> - 未知。</li>
  <li><code>Get_Item</code> - 玩家取得指定販售價值的道具時觸發。</li>
  <li><code>Get_Zeny</code> - 玩家一次取得指定數量的 Zeny 時觸發。</li>
  <li><code>Goal_Achieve</code> - 玩家的成就等級提升時觸發。</li>
  <li><code>Goal_Level</code> - 玩家的 Base 等級或 Job 等級變更時觸發。</li>
  <li><code>Goal_Status</code> - 玩家的基本能力值變更時觸發。</li>
  <li><code>Job_Change</code> - 玩家的職業變更時觸發。</li>
  <li><code>Marry</code> - 兩名玩家結婚時觸發。</li>
  <li><code>Party</code> - 玩家建立隊伍時觸發。</li>
  <li><code>Enchant_Fail</code> - 玩家精煉裝備失敗時觸發。</li>
  <li><code>Enchant_Success</code> - 玩家成功精煉裝備時觸發。</li>
  <li><code>Spend_Zeny</code> - 玩家在商店消費任意數量的 Zeny 時觸發。</li>
  <li><code>Taming</code> - 玩家成功捕捉怪物時觸發。</li>
</ul>

### 名稱 <a name="name"></a>

成就名稱。透過 RODEX 傳送獎勵時會使用此名稱。

### 目標 <a name="targets"></a>

成就要求的怪物名稱及目標數量清單。目標數量也可用於非怪物擊殺類成就，作為持續累計的計數器。
數量上限為 `MAX_ACHIEVEMENT_OBJECTIVES`。請參閱以下範例：

玩家必須擊殺 5 隻蠍子及 10 隻波利。

```yml
Targets:
  - Id: 0
    Mob: SCORPION
    Count: 5
  - Id: 1
    Mob: PORING
    Count: 10
```

玩家必須累計達到 100 或以上的 ARG0 數值。對於逐次增加、而非以總量判定的成就，使用 Count 目標數值會很有用（UI_Type = 1）。
例如 achievement_list.lub 中，UI_Type 0 會顯示為非累進式；UI_Type 1 則會顯示成就完成進度條。

```yml
Condition: " ARG0 >= 100 "
Targets:
  - Id: 0 // 陣列索引值
    Count: 100
```

### 條件 <a name="condition"></a>

成就完成前必須成立的條件式。可使用腳本常數、玩家變數及 ARGX（X 代表參數陣列索引）。
ARGX 數值會在特殊事件發生時，由伺服器傳送至成就腳本引擎。請參閱以下範例：

新增好友時，此函式會傳送 1 個參數（ARG0），其數值為 i + 1。

```yml
achievement_update_objective(f_sd, AG_ADD_FRIEND, 1, i + 1);
```

裝備成功精煉時，此函式會傳送 2 個參數（ARG0 與 ARG1），分別代表武器等級及精煉等級。

```yml
achievement_update_objective(sd, AG_REFINE_SUCCESS, 2, sd->inventory_data[i]->wlv, sd->inventory.u.items_inventory[i].refine);
```

### 地圖 <a name="map"></a>

供 Chatting 群組使用的地圖名稱；玩家位於該地圖時，計數器會增加。

> 注意：此選項目前停用，直到官方行為獲得確認為止。

### 相依成就 <a name="dependents"></a>

必須先完成的成就 ID 清單；完成清單中的成就後，才能完成目前成就。請參閱以下範例：

玩家必須先完成成就 10001 與 10002。

```yml
Dependents:
  10001: true
  10002: true
```

使用 import 設定時，可以停用相依成就；此時玩家只需要完成成就 10001。

```
Dependents:
  10002: false
```

### 獎勵 <a name="rewards"></a>

完成成就時發放的獎勵清單。所有欄位皆為選填。

```yml
Item: 道具名稱
Amount: 1 # 道具數量（預設值：1）
Script: 加成腳本
TitleId: 稱號 ID
```

### 成就點數 <a name="score"></a>

完成成就時獲得的成就點數。

### 範例 <a name="example"></a>

```yml
 - Id: 99
   Group: Baby
   Name: 範例成就
   Targets:
     - Id: 0
       Mob: XM_CELINE_KIMI
       Count: 1
   Condition: " BaseLevel >= 99 "
   Map: prontera
   Dependents:
     - Id: 100
   Rewards:
     Item: Shabby_Purse
     Amount: 10
     Script: " specialeffect2 EF_BLESSING; sc_start SC_BLESSING,30000,10; "
     TitleId: 1000
   Score: 10
```
