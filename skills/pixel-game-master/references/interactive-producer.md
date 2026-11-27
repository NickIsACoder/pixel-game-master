# V8.6 互動式遊戲製作人工作流

這是 full-game 任務的主流程，優先於直接生成代碼或素材的舊流程。保留 V8.5 的引擎路由、全部工具與限制。使用者只要求修 Bug、切圖、調整 UI 時，沿用既有規格直接完成局部任務，不強制重開問卷。

## 0. 啟動／恢復
先查當前工作目錄及已有工程、GDD、美術規範、`.pgm/workflow.json`。若已有狀態，執行 status，讀取已確認內容、當前任務和素材狀態，繼續最近阻塞點。沒有工程時，先以對話收集需求；使用者指定或同意工作目錄後才建立狀態文件。不因使用者只說「繼續」就重新初始化、重做素材或重問引擎。不得猜測未提供的項目路徑。

## 1. 需求訪談（不寫正式代碼）
先復述已知需求，提出 2–4 個最有影響力的問題，允許自由描述、選擇或「你決定」。先解決玩法、風格、引擎；接著按類型問必要細節。已回答的內容不用再問。一次不要堆出十幾個問題。引擎需明確 Maker 或 Cocos；不要把 TapTap 發佈平台等同 Maker 引擎。已有工程先驗證實際引擎。默認外部素材，不使用 Maker 生成服務。

必要欄位（可由用戶授權 AI 建議，但需確認）：name 暫名、concept 角色/目標、core_loop 核心操作與獎勵、progression 成長/勝負、style 美術與視角、engine 引擎、platform 平台與屏幕操作、scope 首個可玩版本範圍、asset_mode 素材模式。未確定先記錄，不宣稱已批准。

類型追問示例：
- 足球：經理或操控球員？比分模擬或即時比賽？管理、青訓、聯賽優先順序？
- 消除：點擊連通色塊、交換三消或其他？棋盤規則、通關條件、道具？
- 商店：顧客到店／外賣？操作製作還是自動經營？從攤位到加盟的進程？
- RPG：即時或回合制？地圖探索、武器、死亡及復活？
- 農場：生長時間、種植/養殖、季節？
- 城市：道路、建築、人口、資源，核心約束是什麼？

## 2. 設計確認（第一道門）
輸出簡潔 GDD 摘要：核心循環、玩法規則、長期目標、畫面/操作、引擎、平台、MVP、暫不做的事、美術規範及已知限制。給明確下一步：「確認這個方案，或告訴我哪裡要改。」用戶已明確批准或委託按方案開始才標記 approve brief。不是從沉默推定同意。若用戶直接提供完整方案並明確要求執行，可一次確認，不反覆詢問。

## 3. 開發計劃（第二道門）
列里程碑、每個階段可玩的結果、任務依賴、所需素材、驗收條件。先做最小可玩循環、再做成長和美術整合、最後測試與打包。定義 art_direction 及 profile（參考 maker-external-assets.md；Cocos 同樣可採用中立素材合約）。依遊戲實際需要列 assets/tasks，不能將所有例子直接套用。計劃向用戶展示，獲確認後 approve plan。明確授權開始亦可作為確認。不得假設發佈/付費權限。

## 4. 開發及素材請求（循環）
每次 status 後做 ready 任務，記錄真實測試/源碼證據。缺少外部素材，只在相應依賴需要時請求一批；角色主視覺先批准再擴展其他動作，避免一開始生成全套錯誤畫風。可使用清楚標示的臨時原型素材（不冒充正式素材），不自行消耗 Maker 積分。可先做無美術依賴的經濟、存檔、關卡算法等，沒有 ready 任務則停止等待用戶回覆；不承諾背景工作。

每次素材請求以「第 N 批、用途、必要／可延後、目前阻塞任務、檔名」展示。逐件給可複製提示詞，寫出用途、完整畫風與參考圖、視角/光源/色板、原生尺寸、背景透明、像素規格；角色列 action、方向行序、每幀尺寸、行列數、總圖尺寸、margin/spacing、pivot、FPS、loop；地形給格子索引及拼接驗收；建築給佔地、入口、碰撞、遮擋；UI 給狀態及九宮格；音頻給格式及循環。未能精確生成尺寸時請提供原稿，後續加工而非拉伸。

`requests` 生成 prompts.md 和待填 external-manifest.json。只向用戶要求當前所需的一批；已交付的不再要求。用戶可上傳部分 PNG/WAV、ZIP（先安全解壓，拒絕路徑穿越/過量文件）、或在項目指定路徑放置文件。附件不可存取時請求重新上傳/路徑，不虛構讀取。請提供檔案來源及授權聲明。不能僅憑文字或示意圖認定素材交付。

## 5. 收到素材及繼續
依原請求 ID 匹配；檔名錯誤先確認，保留原稿。V2/V5 工具清理與轉換，輸出獨立目錄。結構檢查＋視覺看圖/動畫/拼接；請用戶確認視覺和授權，manifest review 僅在真實批准後填 approved。source/license 必須真實。若待批准，先告知必要決策，不將素材視為正式完成。
`receive` 對照已批准合約並逐項 audit，接受合格項，失敗項列明尺寸/透明/格子等問題和修正提示詞。允許部分交付，不要求整批重做。收到合格文件後恢復依賴任務；重新執行 status，確認檔案哈希未變。依引擎實際官方流程導入，Maker 使用 V8.5 stage 及 Dev Kit；Cocos 由 Creator 生成 meta。導入前驗證路徑及衝突，不覆蓋原圖，不偽造引擎資源。

## 6. 每階段驗收及後續迭代
每完成一項驗收，記錄 evidence（實際測試日誌、源碼、預覽報告等），不得將一句「完成」當成測試證據。工具只檢查文件存在及哈希，不證明內容正確。每輪回覆：已完成／當前可做／阻塞原因／用戶下一步（如有）／實際未測內容。最後做邏輯、素材、引擎及真機測試；未測明示。所有任務完成只代表批准範圍完成，不代表上架。禁止未授權構建、提交、發佈或付費操作。連續兩次修復失敗無新證據即停止該任務。

## 持久化命令（在 Skill 目錄執行）
```
python scripts/workflow.py <project> init
python scripts/workflow.py <project> brief answers.json
python scripts/workflow.py <project> status
python scripts/workflow.py <project> approve brief
python scripts/workflow.py <project> plan plan.json
python scripts/workflow.py <project> approve plan
python scripts/workflow.py <project> requests batch01
python scripts/workflow.py <project> receive processed-art batch01/external-manifest.json
python scripts/workflow.py <project> complete task_id real-test-log.txt
python scripts/workflow.py <project> status
```
`requests --all` 是經用戶要求才提前列全量素材。`receive` 可以使用只包含部分交付資產的 manifest（profile 不變，規格不得變）。`complete` 只能對當前 ready 任務執行。批准後需求改動使用 `revise`（保存舊 revision，清除工作流的舊計劃、收據及完成標記，不刪源碼或素材），重新確認後重審/復用已存在的成果。並行 agent 不應同時寫入同一 workflow.json；本工具設計為單一製作人操作。

`status` phases: requirements → confirm_brief → plan → confirm_plan → development / waiting_assets / blocked → scope_complete. 這是 agent 引導的流程，不是自行啟動對話、無人值守 AI 或外部生成器。使用者可在不同對話繼續，只要同一工作目錄及相關文件仍可存取。
