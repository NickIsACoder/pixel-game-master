# Cocos Creator 3.x 接入（模板，非完整 Creator 工程）
1. 在實際 Creator 版本的 Dashboard 建立 2D 專案，備份已有工程。將 `assets/scripts/pgm/` 複製到目標工程同名路徑，確認無衝突，讓編輯器生成 `.meta`；不要手工生成 UUID。設定獨立存檔 key（範例 pgm.example.v4）。
2. 建立 Canvas、Session 節點，掛載 PixelGameSession。把 Button click events 綁定 brew / sell / restock / upgradeShop / claimSales / nextDay / saveGame / loadGame。UI 從 game.snapshot() 更新；訂閱 game.events 時在 onDisable/onDestroy 解除，讀檔替換 Game 後重新訂閱。錯誤及操作失敗需顯示在 UI（範例按鈕方法未包含提示）。
3. 讀入 V3 map.json，把 `layers.collision` 作為 Scene.collision；場景名預設 town。初次啟動使用 `game.enter('town',{x:spawnX,y:spawnY})` 對應 landmarks.spawn，再 configureWorld；讀檔後不要重設位置，重新 configureWorld，校驗存檔所在場景/座標。門需明確指定來源格和目的場景及可行走目標格。跨場景先用一張 Canvas 切換地圖資料，真正 Creator Director 場景切換需由專案自行接線。
4. 將 tile 座標轉換為實際 TileMap 本地座標。若以左下為地圖原點，格中心為 `(x+0.5)*tile, (height-y-0.5)*tile`；再處理節點 anchor、scale、world transform。不要直接把 top-left 座標用作 Cocos y-up 世界座標。移動每 tick 一格；視覺插值、四向動畫及腳底錨點由渲染組件接入，不能修改權威格子狀態。點擊地圖先做座標逆變換，再呼叫 go(x,y)。
5. 攝像機使用 clampCamera 和 visibleChunks 計算中心與所需 chunk ID；真正的 Camera、觸控拖動/縮放、Asset Bundle 非同步載入、引用計數、卸載、競態取消須按專案實作。Pool 是通用容器，不是 cc.NodePool 的替代品；reset 需清除事件/動畫/狀態。
6. Creator Console / TypeScript / 預覽 / 真機分別驗證；不以 Node 測試代替引擎測試。微信/抖音平台使用實際 SDK 和儲存 adapter，先確認 SDK 及發佈配置。TapTap 依目標平台及 SDK 版本驗證登入、成就及存檔。不要將本模板宣稱為已可發佈工程。

## V7 genre modules
The starter also copies `genres.ts` and its six genre kernels. Import only your selected module, use its snapshot for UI and call its methods on input. PixelGameSession remains the V4 adapter; it does not restore genre snapshots or bind genre scenes. See the Skill reference `genre-factory.md` for limits and tests.

## V8 接入
V8 另提供 `v8/` 的 Canvas viewport、Joystick、Actor、GridDriver、Chunk、UI、SceneRouter、GenreSession 與 ShopHUD 組件，以及六個 JSON profile。詳細按同一目錄的 `V8-GUIDE.md`。原 V4 說明仍適用於 PixelGameSession。V8 新功能未經真實 Creator 編譯或真機驗證，不可把 Node 單元測試視為已成功發佈。
