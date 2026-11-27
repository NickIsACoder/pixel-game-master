# V4 遊戲開發工廠
## 任務路由
- 新遊戲：先定義核心循環、勝負或成長目標、首 5 分鐘體驗及美術契約；初始化隔離 starter，用最低可玩流程驗證。現有項目先檢查引擎與已有架構，不盲目覆蓋。
- 經營：用 `runtime/src/core.ts` 的 Game、Config、Events、Saves。資源統一使用安全整數（金額採最小貨幣單位），配方原子扣款加貨，建築等級成本表，任務事件可按 id 過濾，獎勵只能領一次。Game.trade 只給可信離線遊戲邏輯；不是服務端防作弊或網絡經濟接口。
- 地圖：`runtime/src/world.ts` 提供四鄰 A*、World 格子移動及門、NPC 邏輯時間日程、camera clamp、visibleChunks 與通用 Pool。讀取 V3 layers.collision，使用 top-left 格子座標。NPC 每次 tick 重新尋路是簡易範例，大量 NPC 應快取/分批；無動態避碰或 NPC 持久化。場景切換僅資料層，並非 Creator Director 場景自動生成。
- 保存：StoragePort 注入儲存實現，Saves.write/read 單鍵 JSON，schema v1，示例 v0 遷移；壞檔/未知版本報錯不靜默覆蓋。沒有雲同步或跨設備合併。自訂命名空間，依遊戲設計加入備份、存檔版本及配置遷移。
- UI：用既有 UI 架構綁定 snapshot 及 events；讀檔替換 Game 後重綁。頁面棧、彈窗、HUD、觸控及安全區由具體引擎專案實作，不宣稱模板已實現完整 UI manager。
- Cocos：`templates/cocos/INTEGRATION.md`，`scripts/init_game.py` 只生成源碼及配置 starter（不建立 Creator 專案、不生成 meta、不覆蓋）。需要真實引擎及 SDK 驗證。
## 驗證
`cd runtime; npm install; npm test; npm run demo`；如已全局安裝 tsc 可直接執行 npm test。開啟 `runtime/demo/play.html` 可離線體驗奶茶攤：製作、賣出、補貨、升級、任務、格子移動、NPC、傳送及本地存檔。瀏覽器 file:// localStorage 行為因瀏覽器不同；失敗應提示，可改由本地 HTTP 伺服器開啟。程序占位美術不是交付正式素材。所有自訂系統需加入回歸、存檔破損、資源不足、重複領獎、地圖不可達與真機測試。不要宣稱未執行的測試通過。
