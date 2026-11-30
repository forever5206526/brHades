# 地圖伺服器產生工具

此工具可自動產生難以手動建立的檔案。

## 執行方式

### Linux

執行 `make tools`，系統會產生名為 `map-server-generator` 的執行檔。

執行方式：`./map-server-generator`

### Windows

可執行 `./map-server-generator.exe`，或使用專案提供的 `.bat` 批次檔。

## 可用選項

Linux 請在選項前加上 `--`；Windows 請在選項前加上 `/`。

| 選項 | 功能 |
| --- | --- |
| `generate-navi` | 產生導航檔案 |
| `generate-reputation` | 產生聲望系統 BSON 檔案 |
| `generate-itemmoveinfo` | 產生 `itemmoveinfov5.txt` |
