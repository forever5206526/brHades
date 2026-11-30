# 地圖伺服器產生工具

此工具可自動產生不易手動建立的檔案，例如導航資料、聲望系統資料及道具移動資訊。

## Visual Studio 建置方式

本專案文件統一採用 Visual Studio 作為建置方式，不提供其他建置系統的操作步驟。

1. 使用 Visual Studio 2019、Visual Studio 2022 或 Visual Studio 2026 開啟專案。
2. 開啟 `src/map/map-server-generator.vcxproj`。
3. 選擇 `x64` 平台，以及需要的 `Debug` 或 `Release` 組態。
4. 執行「建置」或「重建」。
5. 建置完成後，執行產生的 `map-server-generator.exe`。

## 可用選項

| 選項 | 功能 |
| --- | --- |
| `/generate-navi` | 產生導航檔案。 |
| `/generate-reputation` | 產生聲望系統 BSON 檔案。 |
| `/generate-itemmoveinfo` | 產生 `itemmoveinfov5.txt`。 |

請依照工具的實際輸出與執行環境，確認產生檔案的目的地及內容；不要將範例選項名稱誤當成資料庫欄位或腳本指令。
