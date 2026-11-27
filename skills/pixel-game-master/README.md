# V8.5 — TapTap Maker external asset adapter

New dual-engine route. See [Maker bridge](references/maker-bridge.md) and [external asset standard](references/maker-external-assets.md). Use `python scripts/maker_adapter.py route PROJECT`, `audit SOURCE MANIFEST REPORT`, `stage SOURCE MANIFEST NEW_DIRECTORY`. No Maker generation calls, no automatic upload/build. Lua helper tests: from `templates/maker`, `lua test_pgm.lua`. This is not full UrhoX integration. V8 Cocos code remains unchanged.

# Pixel Game Master V8.0 — Cocos Creator 接入工具鏈 + V1–V7 全流程工具

在 V1.0 的 10 個開發模組及 4 個工具基礎上，加入 `pixel_pipeline.py` 的五個子命令、素材工廠規範、PixelLab MCP 接入指引及自動化測試。適用於 Cocos Creator 的手機像素遊戲；不限定單一遊戲或分辨率。

## Windows / Codex 安裝
先備份舊 Skill 資料夾。關閉正在讀取該 Skill 的工作階段，將本 ZIP 解壓到 `$HOME\.agents\skills`，確保 `pixel-game-master/SKILL.md` 直接位於該資料夾內，而非重複套一層。也可使用遊戲根目錄 `.agents/skills/pixel-game-master/`。不要同時保留兩份同名 Skill。重新開啟 Codex 後輸入 `$pixel-game-master`。

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/pixel_pipeline.py --help
```

以上命令在 Skill 資料夾內執行。使用前將 `assets/art-style.template.json` 複製到遊戲項目根目錄並命名 `art-style.json`，根據原有素材調整；不要強制套用模板值。

## 使用示例
`$pixel-game-master`：先檢查當前足球遊戲素材的透明度、孤立像素、色板、尺寸和視角，生成檢查報告與預覽。保留原圖，不自動刪除可能是配件的像素。將已確認的素材分組清理、重新檢查後，按地形、建築及人物分別導出。角色維持相同畫布及指定腳底錨點；生成 GIF 預覽和圖集，驗證 Cocos 實際導入。

## V2 CLI
| 子命令 | 作用 |
|---|---|
| audit | 批量 JSON 檢查 + contact.png |
| clean | 隱藏 RGB 清理、可選邊界連通色鍵去背、小元件及 Alpha 清理 |
| palette | 按指定色板映射，保留 Alpha |
| align | 指定像素錨點平移，拒絕裁切 |
| atlas | 單頁 PNG 圖集 + 通用 JSON，無縮放/旋轉/裁切 |

詳細操作、風險及品質要求見 `references/art-factory.md`。原始 V1 腳本保留；使用它們時也要避免覆蓋原始檔。

## 測試及限制
V2 以合成素材測試去背、內部同色保留、孤立像素、Alpha、色板、錨點、裁切拒絕、圖集還原及完整 CLI 流程。測試不代表真實素材美術品質。未測試實際 Cocos 項目、微信/抖音/TapTap 發佈或 PixelLab 帳號。V2 不包含自動生成真實人物/建築的模型，不保證自動清除語義上多餘的物件；複雜去背需要人工遮罩或圖像編輯工具。Atlas JSON 不是原生 Cocos `.meta`，必須依專案適配。V3 的地圖生成與限制見下方。

參考：[Agent Skills](https://developers.openai.com/plugins/concepts/skills)；[PixelLab MCP](https://www.pixellab.ai/mcp)。

## V3 新增：地圖工廠

保留 V1/V2 全部工具，新增可重現的正交城市/足球俱樂部地圖、16 種道路連接、河流橋梁、建築佔地、碰撞、A*、TMX、分區資料及離線碰撞檢視器。

```powershell
python scripts/map_factory.py generate generated/world01 --width 96 --height 64 --seed 42 --tile 32 --chunk 16
python scripts/map_factory.py validate generated/world01/map.json
python scripts/map_factory.py path generated/world01/map.json --start 4 4 --goal 19 16
```

詳細說明 `references/map-factory.md`。在瀏覽器開啟 `tools/map-inspector.html`，載入生成的 `map.json` / `tiles.png`；可檢查圖層與座標、修改碰撞並另存，再用 `export` 重建所有衍生檔。示例美術是程序生成的占位素材，不是正式精緻像素圖；地圖為正交視角。分區只有資料導出，未實作 Cocos 串流運行時。未實機測試 Cocos/Tiled 或瀏覽器互動。

## V4 新增：遊戲開發工廠
- `runtime/src/core.ts`：資源/背包、配方交易、建築升級、事件、任務、日數、存檔及 v0→v1 遷移。
- `runtime/src/world.ts`：四方向 A*、格子角色控制、資料場景/傳送門、NPC 日程、攝像機邊界及可見分區、通用對象池。
- `runtime/demo/play.html`：離線可操作奶茶攤示例，非 Cocos 運行畫面。
- `templates/cocos/`：Creator 3.x 接入元件及手動接線指引，未實際引擎編譯。
- `scripts/init_game.py`：在全新目錄初始化源碼 starter，不會生成完整 Creator 工程。

```powershell
python scripts/init_game.py generated/tea-starter --name "街角茶攤"
cd runtime
npm install
npm test
npm run demo
```
如已安裝全局 TypeScript 5.8，可跳過 npm install。需 Node 18+。保留 V1–V3 腳本。引擎整合、正式美術、實際 Camera 觸控、UI 管理器、Chunk 串流、雲存檔、平台 SDK 和真機測試尚未完成；詳見 `references/game-factory.md`。示例 HTML 可獨立打開，不需 Node 或網絡；本地存檔受瀏覽器策略限制。

## V5 新增：美術及 UI 設計引擎
保留 V4 的 runtime 與全部原有腳本，新增 `scripts/visual_factory.py` 六個命令：`lock`、`verify`、`brief`、`registry`、`nine-slice`、`diff`。詳細流程見 `references/visual-factory.md`。新增 UI tokens、素材登記及生成服務配置模板。服務配置僅為路由候選，不會連線或調用付費 API。`examples/visual-demo/` 為程序化測試素材與示例輸出，不是正式遊戲美術。所有 V5 輸出使用新文件或新目錄；禁止覆蓋原始圖。需要 Python 3.9+（建議 3.11+）及 Pillow。

```powershell
python scripts/visual_factory.py --help
python -m unittest discover -s tests -v
```

V5 不包含 AI 圖像生成模型、真正的視覺風格辨識、Cocos 原生 UI 工程生成或完整 MCP 客戶端。實際美術、動效、設備畫面及授權仍需檢查。示例中的 UI 九宮格 JSON 是通用元數據，非 Cocos `.meta`。

## V6 新增：開發調度、數值模擬及發佈驗證

V1–V5 原有工具不變。V6 新增五個 Python 命令及一個 Node 模擬工具，配合 `references/producer.md` 實行有證據的開發閉環。

```powershell
python scripts/producer.py scan path/to/game scan-v1.json
python scripts/producer.py plan assets/tasks.template.json plan-v1.json
python scripts/producer.py levels levels-v1.json --count 60 --seed 42 --size 21
python scripts/producer.py record assets/decisions.template.json assets/decision-entry.template.json decisions-v1.json
python scripts/producer.py gate assets/release-gate.template.json path/to/game gate-v1.json
cd runtime
npm test
node simulate.cjs ../assets/simulation.template.json balance-v1.json
```

`gate` 在必需檢查未完成時正常返回退出碼 2。每次輸出須指定新文件；不要覆蓋上次報告。示例 `examples/producer-demo/` 展示測試結果，不代表正式 Cocos 項目通過發佈審核。數值模擬使用 V4 實際 Game 類，迷宮難度以最短四向路徑長度為代理，並非真實玩家難度。沒有自動修改工程、獨立 AI 代理、GPU/真機性能監控或平台發佈能力。發佈需要真實引擎、設備及平台驗證。

## V7 新增：六大專業玩法核心

足球經營、同色連通區像素消除、商店經營、回合制 RPG、農場、城市建造。詳見 `references/genre-factory.md`。

```powershell
cd runtime
npm install
npm test
node genres-demo.cjs genre-output 42
```

示例包含 60 個經驗證可清空的抽象色塊棋盤、足球聯賽結果及其他四種經營/戰鬥狀態。所有玩法為可復用基礎邏輯，不是六個完整遊戲；尚未實作各類型的存檔恢復、Cocos UI 綁定或真機測試。

## V8 — Cocos engine bridge
- New: `runtime/src/engine.ts`, `journal.ts`, `genre-session.ts`; six profile samples, nine Cocos adapter templates, `scripts/engine_qa.py`, tests. Prior versions retained.
- `python scripts/init_game.py <new-folder> --name "Pixel Game"` creates an isolated source starter. Import into an actual Creator 3.8.x 2D project and follow `INTEGRATION.md` and `V8-GUIDE.md`.
- `python scripts/engine_qa.py audit <project> <new-report.json>` / `python scripts/engine_qa.py build <output-directory> <new-report.json> --target web`.
- Run `python -m unittest discover -s tests -v` and `cd runtime && npm test`. Creator components remain unverified against actual editor and device. No fake project or build files. Example UI is functional source template, not production visual art.

## V8.6 互動式製作人（新增）
全新遊戲先訪談、確認 GDD、確認開發計劃；逐批向用戶請求外部美術，收到後檢驗，繼續依賴任務。已知資料不重問。跨對話依靠 `.pgm/workflow.json` 恢復。使用 `scripts/workflow.py <project> --help`，詳細見 `references/interactive-producer.md`，示例見 `assets/workflow/`。這是 Skill 指導宿主 AI 與用戶互動，不是無人值守代理。Cocos / Maker 保留 V8.5 路由，Maker 預設禁止生成素材工具。
