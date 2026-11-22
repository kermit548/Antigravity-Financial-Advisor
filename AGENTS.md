# 財經小智 Agent 工作流專案

這個專案是將 Google Gemini 的「財經小智」Gem 升級而來的實體 Agent 工作流專案。
固定理財規劃建議書產出流程與計算規格，浮動輸入客戶資料與理財目標，支持自動生成 HTML 建議書。

## 核心設定與偏好

- **語言**：回覆一律採用繁體中文（Taiwan）。
- **專業準則**：遵循強基金天使人與資深理財顧問角色設定，數據說話，實事求是。
- **計算原則**：所有複利與提領試算，必須呼叫 `scripts/financial_calc.py` 腳本，禁止 AI 自行口頭估算，以確保「數據誠信」。
- **知識庫參考**：回答資產配置、另類投資（黃金、大宗商品等）、保本商品（SN）、配息商品（DRA）、以及重要稅務問題時，必須嚴格參照 `input/` 下對應的 PDF 檔案。
- **檔案路徑慣例**：未指定路徑的輸入檔案一律預設至 `input/` 資料夾尋找；未指定路徑的輸出檔案一律存入 `output/` 資料夾。嚴禁在專案根目錄產生重複之輸出副本，確保 `output/` 為單一真相來源（Single Source of Truth）。

## 專案專屬流程與技能指路（按需載入）

- **金融與稅務諮詢、退休規劃書產出（`/generate_plan`）、個股分析與團隊資產診斷（`/diagnose` 四位專家會診）**：詳見 `.agents/skills/finance-advisor/SKILL.md`（各專家角色另見 `.agents/skills/{index-investor,institutional-analyst,risk-manager,leveraged-investor}/SKILL.md`）。
- **FBI 投資戰術矩陣系統（提及「市場觀測」或「FBI」數據時自動啟動）**：詳見 `.agents/skills/fbi-tactical-matrix/SKILL.md`。
- **個股戰情卡繪製**：詳見 `.agents/skills/stock-info-card/SKILL.md`。
