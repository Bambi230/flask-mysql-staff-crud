# 專案開發交接摘要：Flask + MySQL 員工資料管理系統（網頁表單擴充）

> **給新討論串 AI 助手的協作規範**：
> 1. 我目前處於新手學習階段，請在正式撰寫完整程式碼前，**先列出接下來要開發的新功能流程架構**。
> 2. 請將整個實作過程**拆分成小部分、小階段**逐步討論與推進，每次只專注解決 1 個小步驟，以確保內容清晰好吸收，並避免超過輸出長度限制（Output Token Limit）。

---

## 一、目前專案進度與架構理解
已完成 `flask-demo` 既有程式碼的完整解析，並理解「瀏覽器 ↔ Flask (`app.py`) ↔ 資料庫工具 (`db_helper.py`) ↔ MySQL (`TESTDB.Staff`)」的運作邏輯：

### 1. 已完成與既有的檔案功能
* **`app.py`（核心後端與路由）**：
  * 基礎與樣板練習路由：`/`、`/greet/<user_name>`、`/greet_tmpl/<user_name>`（`greet.html` 存在變數名稱 `username` vs `user_name` 不一致的小問題）、`/hello_get`、`/hello_post`、`/hello_post_tmpl`（搭配 `hello_post.html` 示範 `GET`/`POST` 切換）。
  * 資料庫 API 路由（純 JSON 溝通）：
    * `GET /api/get_staff`：呼叫 `get_all_staff()` 撈取所有員工資料並回傳 JSON（狀態碼 `200`/`500`）。
    * `POST /api/add_staff`：接收 JSON 格式資料（`request.get_json()`），驗證必填欄位（`ID`、`Name`、`DeptId`），呼叫 `insert_staff(data)` 寫入 MySQL，並處理錯誤狀態碼（`400` 缺欄位、`409` ID 重複、`500` 伺服器錯誤）。
* **`db_helper.py`（MySQL 資料庫連線模組）**：
  * 已實作 `get_all_staff()` 與 `insert_staff(staff_data)`，使用 `pymysql` 連線至本機 `TESTDB` 資料庫（Port `3306`），並已處理參數化查詢（防 SQL Injection）、`commit()`、`rollback()` 與 `IntegrityError` 攔截。
* **`test_insert_staff.py`（API 測試腳本）**：
  * 使用 `requests` 套件模擬發送 `POST` JSON 新增員工與 `GET` 查詢結果。

---

## 二、接下來要開發的新功能目標
目前新增員工只能透過程式發送 JSON 給 `/api/add_staff`，接下來希望擴充為**使用者可直接在瀏覽器操作的網頁表單介面**，包含以下兩項核心需求：
1. **透過「網頁表單」將員工資料傳給 MySQL**：建立視覺化輸入表單（包含 `ID`、`Name`、`DeptId`、`Age`、`Gender`、`Salary`），讓使用者在瀏覽器填寫送出後，能順利寫入 MySQL 的 `Staff` 資料表。
2. **缺少必填欄位（或寫入失敗）時，於瀏覽器頁面即時修正**：當使用者漏填必填欄位（或遇到 ID 重複等錯誤）時，網頁不應只顯示冷冰冰的 JSON 錯誤碼，而要在原表單頁面上顯示明確的錯誤提示，並保留使用者已填寫的資料，方便直接在頁面上修正後重新送出。

---

## 三、待解決的問題架構與技術關鍵點
在接下來的分階段討論中，我們需要依序規劃並解決以下四個環節：
1. **架構路線選擇**：決定採用「**傳統表單送出（Flask `render_template` + `request.form` 接收並重繪頁面）**」或是「**前後端分離（HTML 搭配 JavaScript `fetch` 呼叫現有的 `POST /api/add_staff` JSON 接口）**」。
2. **前端 HTML 表單設計（`templates/`）**：建立新增員工的 HTML 樣板檔案，規劃各欄位輸入框（區分必填與選填）、錯誤訊息顯示區塊，以及「保留已填寫欄位值（Sticky Form）」的機制。
3. **後端路由與資料處理（`app.py`）**：
   * 處理資料型別轉換（例如網頁表單傳來的 `Age`、`Salary` 預設為字串，若留空需轉為 `None` 以符合 `db_helper.py` 寫入 `NULL` 的邏輯）。
   * 串接 `insert_staff()` 並捕捉 `ValueError`（ID 重複）或欄位缺失錯誤，將錯誤訊息與原輸入資料傳回頁面。
4. **整合測試與驗證**：啟動 Flask 與 MySQL，實際在瀏覽器測試「正常新增」、「漏填必填欄位修正」、「員工 ID 重複提示」三種情境，並透過 `/api/get_staff` 確認資料正確入庫。

---

## 四、開啟新討論串時附上的參考檔案資訊
*(為保持精簡，僅附上 `app.py` 核心片段與相關檔案作為參考)*
* [ ] **`app.py` 核心參考片段**：
  1. 開頭 `import` 載入套件與 `app = Flask(__name__)` 初始化
  2. `@app.route("/hello_post_tmpl", ...)`（HTML 樣板表單互動參考）
  3. `@app.route("/api/add_staff", ...)`（欄位驗證與 `insert_staff` 呼叫邏輯參考）
  4. 結尾 `if __name__ == "__main__":` 啟動設定
* [ ] **`db_helper.py`**：沿用既有 `insert_staff(staff_data)` 函式規格（必要時附上完整程式碼）
* [ ] **`templates/hello_post.html`**：作為新表單樣板的排版參考
