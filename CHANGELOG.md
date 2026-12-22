# 版本紀錄

## v1.0.2

### 套件更新

- PyMuPDF 2.1 → 2.3，內含的 MuPDF 1.28.6 → 1.28.7。連帶安裝的 pymupdf4llm 與 pymupdf_layout 同步為 2.3，兩者不會封裝進 EXE。
- 建置與內嵌的 Python 3.13.17 → 3.14.11，隨附的 Tcl/Tk 8.6 → 9.0.5。
- 其他直接相依套件已是最新穩定版，維持不變：Pillow 13.0.0、CustomTkinter 6.0.0、PyInstaller 6.22.3、pefile 2024.8.26。

### 修正

- MuPDF 1.28.7 已納入 CVE-2026-112036 的簽章驗證修補，以及多項記憶體越界讀取與無限遞迴修正。 [Artifex 修補提交](https://github.com/ArtifexSoftware/mupdf/commit/3984925b660afb8a781ddf504021e91be1bc671e)
- 更新第三方授權資料，新增隨 Tcl 9 附帶的 LibTomMath 授權。
- 轉換功能與介面沒有變更。

### 已知限制

- 單頁輸出上限為 8,000 萬像素。取消會在目前的原生呼叫或 JPG 寫入返回後生效。內嵌 CID 字型仍可能使轉換卡住或耗用大量記憶體。 [FreeType CVE-2026-95512](https://access.redhat.com/security/cve/cve-2026-95512)
- Pillow 13.0.0 的 ImageMath 有整數除法當機漏洞 CVE-2026-137940，發布時尚無修正版。本程式沒有使用 ImageMath，也不會用 Pillow 開啟使用者提供的圖片。

## v1.0.1

### 安全性

- 升級至 PyMuPDF 2.1，內含 MuPDF 1.28.6 與 Brotli 1.2.1，修復 CVE-2026-111497。
- 建置紀錄新增 Git commit 與 EXE SHA-256。封裝時核對兩者，再從對應 commit 建立原始碼 ZIP。

### 修正

- 批次轉換遇到個別路徑解析或讀取錯誤時，回報該檔案並繼續處理其餘 PDF。
- 移除渲染轉交 JPG 編碼時的一份 RGB 資料複本，降低大頁面的峰值記憶體用量。
- 更新套件鎖定、第三方元件聲明，以及 Windows 發行檔內附的授權資料。

### 已知限制

- 單頁輸出上限為 8,000 萬像素。取消會在目前的原生呼叫或 JPG 寫入返回後生效。內嵌 CID 字型仍可能使轉換卡住或耗用大量記憶體。 [FreeType CVE-2026-95512](https://access.redhat.com/security/cve/cve-2026-95512)
- MuPDF 1.28.6 仍待納入 CVE-2026-112036 的簽章驗證修補。PDF-to-JPG 的開檔與逐頁渲染流程透過靜態檢查未找到通往受影響函式的呼叫路徑。 [Artifex 修補提交](https://github.com/ArtifexSoftware/mupdf/commit/3984925b660afb8a781ddf504021e91be1bc671e)

## v1.0.0

- 首次發布 Windows x64 可攜版，提供單檔與批次 PDF 逐頁轉 JPG、DPI 與品質設定、密碼輸入及取消功能。 [v1.0.0 發行紀錄](https://github.com/Kaido-MSVC/PDF-to-JPG-Python/releases/tag/v1.0.0)
