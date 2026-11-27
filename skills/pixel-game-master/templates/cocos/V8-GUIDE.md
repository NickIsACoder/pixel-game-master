# V8 Cocos Creator 3.8.x Starter 接入
此為可複用源碼及配置，並非已建立的 Creator 工程。尚未在 Creator 編輯器或真機編譯。先在 Creator 建立 2D 專案，關閉編輯器或備份，將 Starter 的 assets/scripts/pgm 和 assets/resources/pgm/profiles 複製到新工程。保留現有 meta，讓 Creator 自動匯入。需要 TypeScript 裝飾器支持，勿在普通網頁直接執行 cc 模組。

## 10 分鐘商店經營接入（範例）
1. 建立 Canvas，添加 Session 節點，掛載 `PGMGenreSession`。將 resources/pgm/profiles/shop.json 拖到 Profile，Save Key 填 `mygame.shop.v1`。可另建 Label 拖入 Status。使用其他五類配置時改用對應 UI（不掛商店 HUD）。
2. Canvas 下建立獨立 HUD 節點（UITransform，居中，尺寸至少 420×500），掛載 `PGMShopHUD`，拖入 Session。可選 Button Frame（在 SpriteFrame inspector 設置 inset）。Demo 白字，請設深色背景，正式 UI 用自己設計的素材及自適應佈局。
3. Preview：進貨→開店→服務首位顧客→結束營業；存檔、操作、讀檔，確認數字回復。V8 沒有生成實際場景或 prefab 文件。此流程尚待 Creator 實測。
4. 其他類型由自定義 UI 調用 `session.dispatch(name,args)`；每次操作後用 `session.snapshot()` 刷新，禁止直接改快照。傳入未授權指令或參數會失敗。配置參考 assets/resources/pgm/profiles。命令表見下。

| 類型 | 命令（括號內為 args 順序） |
|---|---|
| football | select([playerIds],DF,MF,FW), train(id), rest(), sign(marketId), sell(id), youth(id), play() |
| puzzle | tap(x,y), undo() |
| shop | restock(ingredient,qty), research(id), hire(), expand(), franchise(), open(), serve(orderId), close() |
| rpg | equip(weaponId), encounter(enemyId), turn(attack/skill/guard/potion), recover() |
| farm | plant(index,cropId), water(index), harvest(index), sell(cropId,qty), buyChicken(), buyFeed(qty), sellEggs(qty), nextDay() |
| city | place(kind,x,y), demolish(id), nextDay() |

## 可拖動世界
- Canvas 下建 Viewport（UITransform anchor 0.5,0.5，設尺寸，按需 Mask 裁切），子節點 World（UITransform anchor 0,0）。兩者不要設旋轉或非均勻縮放。掛 `PGMViewport`，指定 world、mapWidth、mapHeight、tile。地圖用 y-down 格子，World 用 y-up 局部座標。HUD/Joystick 應置於 Viewport 之外避免事件互相干擾。Viewport 是 Canvas 的世界容器變換，不是 3D Camera 或真實 Camera 組件。UI 觸點轉換依標準 Canvas UI 坐標；非標準相機/Canvas 需實測調整。可調 focus/zoom；使用 cellFromUI 將 UI 座標換為格子，拖動與點擊要在項目中消歧。
- 把角色放到 World 的直屬節點；腳底 pivot 設好。`PGMActor` 綁 Animation，clip 名稱如 `idle_down`, `walk_left`, `run_up`, `attack_right`, `hit_down`, `death_left`。idle/walk/run 循環，attack/hit/death 非循環。動作結束回 idle，death 保持末狀態（Clip wrap mode 須配置）。V4 `PGMGridDriver` 綁舊版 PixelGameSession、Actor、Viewport 和可選 Joystick（UITransform、knob 直屬節點），需先 configureWorld，地圖尺寸與 Scene collision 相同。格子移動是離散的，尚未接入完整的 tween/物理/即時戰鬥。切換場景須自行重綁 viewport 與碰撞配置。
- `PGMChunks` 掛於獨立節點，綁 Viewport，chunkSize（格）和 margin；每個可見 chunk 按 `resources/pgm/chunks/0_0.prefab` 命名。Prefab 根節點原點為其區域左下，V3 `chunks.json` 可用來手工或項目工具建 prefab；本包不會把 JSON 自動變成 Creator prefab。邊界不滿格 chunk 按實際高定位。加載調用 resources.load；成功後 addRef，移除時 destroy + decRef。快速拖動/離開時過期結果不加入可見場景；失敗約每 .15 秒重試（正式項目建議退避及錯誤 UI）。不要在 streaming 中途更改同一組件的 world 或尺寸，先 disable 再 configure。實際 AssetManager 引用生命週期仍需 Creator 驗證。
- `PGMUI` 提供 modal stack、Button listener 綁定（onDisable 解綁；重啟時重新綁）；模態遮罩、焦點和阻擋底層輸入需自行設計。`panel()` 和 `prefab()` 建立運行時節點，不寫入 Creator scene 序列化。
- `PGMSceneRouter` allowed 配置已註冊的 scene 名稱，go(name) 使用 director.loadScene；跨場景保存由調用者安排，不自動持久化 session 或發佈。

## 保存與測試
Replay 格式 v1：profile 指紋、actions、state。讀檔先重播及核對，錯誤不替換當前模型。變更配置須新 revision，使用 `migrateSave` 編寫專用轉換並保留原檔；不能直接遷移 V7 snapshot 或 V4 save。上限 10,000 條動作、4M JSON 字符，不等於平台實際存儲配額。沒有伺服器防作弊、加密或雲端同步。操作重放只能重現這些玩法的權威邏輯，沒有錄製原始觸控或渲染。超長遊戲需真正 checkpoint 設計。

真機驗收：Editor Console 無錯、場景和 Prefab UUID 及動畫 Clip 正常、觸控取消、兩指縮放、Chunk 快速切換與引用釋放、重啟讀檔、存儲滿額、各平台構建、FPS/內存及安全區。靜態掃描僅為輔助，不能代表上述均已通過。

官方 API 參考（3.8）：https://docs.cocos.com/creator/3.8/manual/en/engine/event/event-node.html 、https://docs.cocos.com/creator/3.8/manual/en/scripting/create-destroy.html 、https://docs.cocos.com/creator/3.8/manual/en/ui-system/components/editor/sprite.html
