# 你的貼圖製造機

保留 Anny Lu 原版貼圖製造機的文字、風格選項、最多 8 張貼圖、文字與對話框編輯器、PNG 下載及設計者署名。名稱改為「你的貼圖製造機」，粉紅／紫色介面改為藍色系。

## Windows 使用方式

1. 到 [最新版本](https://github.com/idea168888/your-sticker-maker/releases/latest) 下載 `YourStickerMaker-Windows.zip`。
2. 解壓縮整個資料夾，雙擊 `YourStickerMaker.exe`。不需要開啟瀏覽器分頁。
3. 首次按「首次準備免費 AI」，保持網路連線並預留約 25 GB 磁碟空間。程式下載官方 Python、PyTorch、SDXL 與去背模型。設定記錄位於 `%LOCALAPPDATA%/YourStickerMaker/setup.log`，失敗可重試。
4. 準備完成後，上傳照片、選擇風格、生成預覽、確認主角、生成貼圖，再進編輯器加入文字並下載 PNG。

程式及本機生成不收服務費，不使用 Gemini API 金鑰。需要支援 CUDA 的 NVIDIA 顯示卡；8 GB 顯示記憶體採 CPU offload 節省用量，實際速度、驅動相容性與人物相似度需在目標電腦確認。照片只在本機暫存，生成結束後移除工作暫存照片。模型下載與套件安裝會連線至官方下載來源，不會上傳照片。

## 網頁入口與 QR 碼

GitHub Pages 顯示原版藍色介面，可預覽頁面與下載 Windows 桌面版。網頁本身沒有雲端 AI 算力；手機掃碼可開啟入口，但不能在手機上執行 Windows 程式。

彩色 QR 碼中央包含「你的貼圖製造機」，連到最新發行版頁面，避免版本更新後失效。PNG 與 SVG 隨發行版提供。

## 模型與結果限制

生成使用 `stabilityai/stable-diffusion-xl-base-1.0`（CreativeML Open RAIL++-M），真正透明背景由 rembg 去背產生。AI 重繪不能保證每張與本人完全相同，動作及複雜人物圖也可能失準。文字由原版 Canvas 編輯器加入，避免依賴 AI 畫字。請依模型授權及原作者權利使用。

首次安裝需網路；完成下載後，本機 AI 不需金鑰。執行介面所需 CSS 已內嵌，藍色覆寫樣式另存於 `blue.css`。

## 開發與驗證

`python -m unittest discover -s tests -v`

`python -m pip install -r requirements-desktop.txt`

`python app.py`

GitHub Actions 會執行本機介面／原始內容檢查、打包 Windows 版並發布最新版本。雲端打包成功不代表已在使用者的 NVIDIA 電腦完成實際生成測試。

原始頁面：https://gemini.google.com/share/7c797d45852d

設計者：Anny Lu。請尊重創作者的智慧創作。
