# Pixel Game Master V8.6

[English](README_EN.md)

面向 Codex、WorkBuddy 等 Agent 的互動式像素遊戲製作 Skill。支援 Cocos Creator 與 TapTap Maker 的開發工作流；預設由用戶提供外部美術，禁止自行消耗 Maker 素材生成積分。

## 安裝

將下方 `OWNER` 替換成實際 GitHub 用戶名或組織名。

### Codex / Claude Code / Cursor

```sh
npx skills add OWNER/pixel-game-master --skill pixel-game-master -a codex -g
```

其他 Agent 將 `codex` 改為 `claude-code` 或 `cursor`。需安裝 Node.js；私人倉庫需有 GitHub 存取權。

### WorkBuddy

在對話中提供倉庫內的 `skills/pixel-game-master` GitHub 地址，要求安裝完整 Skill（包含 scripts、references、runtime 等），或使用技能管理界面的本地導入功能（以實際版本為準）。如需手動安裝，將完整 `skills/pixel-game-master` 資料夾複製到本機 WorkBuddy 的 Skill 目錄，常見為 `~/.workbuddy/skills/`，並確認技能列表已載入。不要只複製 SKILL.md。

### 手動安裝 / Codex

將 `skills/pixel-game-master` 資料夾複製到 `~/.agents/skills/`（全局）或遊戲工程的 `.agents/skills/`（項目級），避免重複安裝。Windows 使用 `$HOME` 對應用戶主目錄。

### 依賴與驗證

在實際安裝的 `pixel-game-master` Skill 資料夾執行：

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
cd runtime
npm install
npm test
node check-cocos-syntax.cjs
```

Lua 基礎玩法測試（需 Lua 5.4；從 Skill 根目錄執行）：`cd templates/maker`，然後 `lua test_pgm.lua`。

## 使用

在 Codex 新對話輸入：

```text
$pixel-game-master 我想做一款像素足球經營遊戲，素材由外部生成。
```

在 WorkBuddy 選擇已安裝的 `pixel-game-master` 技能後輸入同類需求。Skill 會收集關鍵需求、確認策劃及計劃、按開發進度請求素材、驗證交付並恢復任務。開發進度保存在遊戲工程的 `.pgm/workflow.json`。

TapTap Maker MCP、官方 Dev Kit 與官方 Skills 需要另外安裝；Cocos Creator 也需另外安裝。此 Skill 不包含圖片生成模型，也不代替實際引擎測試。WorkBuddy 的完整開發能力取決於客戶端是否具備文件、終端與 MCP 能力；尚未完成該客戶端及真實引擎端到端測試。

- [Skill 入口](skills/pixel-game-master/SKILL.md)
- [互動式開發流程](skills/pixel-game-master/references/interactive-producer.md)
- [外部素材規範](skills/pixel-game-master/references/maker-external-assets.md)
- [詳細工具文檔](skills/pixel-game-master/README.md)
- [更新記錄](CHANGELOG.md)

## 更新

在安裝端使用 `npx skills update` 更新由 Skills CLI 管理的技能，或下載指定 Release 的 Skill ZIP 並替換舊文件夾。替換前備份自訂修改，遊戲工程的 `.pgm` 開發記錄保持不變。

## 授權

本發佈準備包尚未指定開源授權。倉庫擁有者應在公開發佈前確認源碼及素材授權，並選擇合適的 LICENSE。
