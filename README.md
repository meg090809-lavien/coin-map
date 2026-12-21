# 壓幣地圖

台灣與世界各地的壓幣機地圖，可標記「已收集」「想去」並寫備註（紀錄存在瀏覽器裡，換裝置請用「備份／還原」）。

## 資料來源
- 台灣：「壓紀念幣 in 臺灣」社團整理的 Google 我的地圖（只讀取，不會修改原地圖）
- 其他國家：PennyCollector.com 公開資料；美國依郵遞區號、其他國家依城市標示大概位置
- 底圖：OpenStreetMap

## 自動更新
`.github/workflows/update.yml` 會在每月第二個週三、以及每月最後一天的台灣時間早上 9 點重新下載資料並更新網站。
GitHub 的排程可能延遲數分鐘到一小時。想立即更新：Actions → Update map data and deploy → Run workflow。

## 本機重建資料
```
npm install
./scripts/update.sh
```
