# FR-20261206：公開版去敏感化（travel-alert-bot）

## 1. 這次改了什麼
- `README.md`：移除原主機商名稱、原容器管理平台的 stack 編號、主機上的掛載路徑與雲端備份路徑；改寫為英文為主並附繁體中文，
  加上用途、架構、安裝、環境變數表、執行方式、授權。
- `docker-compose.yml`：主機掛載路徑原本寫死在主機的使用者資料夾 → 改為 `${APP_DIR:-.}`（預設目前資料夾）；
  新增 `env_file: .env`，讓 `TELEGRAM_CHAT_ID` 等變數能傳進容器。
- `.env.example`：Bot token 與 chat id 改成空值／`YOUR_TELEGRAM_CHAT_ID_HERE` 佔位字，並補上每個變數的說明與 `TELEGRAM_BOT_TOKEN_FILE`、`APP_DIR`。
- `main.py`：User-Agent 字串改用 `CHROME_MAJOR` 常數組出來（實際送出的字串與原本逐字相同），避免掃描器把版本號誤判成 IP。
- `.gitignore`：補上 `.env.*`（保留 `.env.example`）、狀態暫存檔、資料庫、日誌、快取、虛擬環境、備份檔。
- 新增 `LICENSE`（MIT）與本 FR 文件。

## 2. 為什麼要改
準備把這個 repo 以全新歷史公開。原本的 README 與 compose 檔透露了主機商、主機路徑、維運平台與備份位置。

## 3. 修改前的行為
- compose 會把主機上固定的資料夾掛進容器；沒有 `env_file`，容器內需要另外提供 `TELEGRAM_CHAT_ID`，否則程式啟動時會因缺少變數而停止。
- 程式行為：每 `CHECK_INTERVAL` 秒檢查美國、加拿大對台灣的旅遊警示，等級改變就推播；`/status` 查詢即時狀態。

## 4. 修改後的行為
- 程式邏輯完全不變（User-Agent 實際內容相同，已用程式比對確認）。
- compose 改掛 `APP_DIR`（預設目前資料夾），並自動讀取 `.env`。

## 5. 影響的檔案
- `README.md`、`docker-compose.yml`、`.env.example`、`main.py`、`.gitignore`
- `LICENSE`（新增）、`Docs/FR/FR-20261206-public-sanitize.md`（新增）

## 6. 有沒有影響交易、下單、風控或資料判斷
- 沒有。本專案不涉及交易、下單或風控。
- 旅遊警示等級的判斷方式（正規表示式與關鍵字比對）沒有改變。
