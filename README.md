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

正式建置環境以 Visual Studio 為準。支援版本及組態矩陣以專案正式建置規範為準；未實際執行並取得建置紀錄的項目，不得標示為通過。

## 文件語言規範

專案自行維護的說明文件、操作指引、設定說明及使用者介面文字，以**繁體中文（臺灣用語）**為唯一自然語言。程式碼、指令、設定鍵、資料庫欄位、封包欄位、API 符號、第三方授權原文及必要上游識別名稱維持原樣，不得翻譯或刪除而造成相容性問題。

## 授權

本專案保留上游授權及著作權聲明。請參閱儲存庫中的 `LICENSE` 與 [brHades 上游專案](https://github.com/AoShinRO/brHades)。


## 文件中文化進度

- `doc/script_commands.txt`：本輪再翻譯事件時間欄位、標籤、字串、X／Y 範圍、模式、標題、內文、權限、庫存、區域、副本、成就、角色／帳號／物品／隊伍／公會 ID，以及郵件與隨機選項陣列等參數欄位；保留指令名稱、函式名稱、常數與可執行範例，仍需全檔複核。
- `doc/atcommands.txt`：本輪再補翻字型類型、外觀 ID、HP／SP 數值及增加／減少時間等佔位名稱；管理指令參數佔位翻譯批次已完成，仍需全檔語言與語法複核。
- 中文化完成標準：逐段確認自然語言說明無未翻譯英文／葡萄牙文，並檢查指令語法、識別碼、設定鍵及範例未遭誤譯；完成核對前不標示整份文件已完成。

## Git 提交訊息語言規範

所有後續 Git 提交訊息（Commit message）一律使用繁體中文（臺灣用語），包含標題與內文；不得再使用英文提交標題或英文描述。提交標題應簡潔說明實際變更，例如「翻譯管理指令文件前段」或「更新繁體中文化進度」。必要的程式識別碼、檔名、API 名稱可保留原文，但提交訊息的敘述文字必須是繁體中文。此規範適用於核心 Fork 與正式進度紀錄庫的所有後續提交。
