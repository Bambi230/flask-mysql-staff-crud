# Flask + MySQL 員工資料管理系統 (Staff CRUD System)

這是一個基於 **Python Flask** 與 **MySQL** 開發的輕量級員工資料管理系統，支援網頁表單視覺化操作（CRUD：新增、查詢、修改、刪除）以及 RESTful JSON API 接口。
//專案筆記 : https://notebook.google.com/notebook/268241ef-dc34-4bf8-9fbf-919c8b40d8f4

## ✨ 功能特色

* **員工資料列表 (`GET /staff`)**：以表格呈現所有員工資訊，自動處理空值 (`NULL`) 顯示，並提供快速導覽與操作按鈕。
* **新增員工表單 (`GET/POST /api/add_new_data`)**：
  * 支援必填欄位驗證（`ID`、`Name`、`DeptId`）與數字型別清洗（選填留空自動轉為資料庫 `NULL`）。
  * 攔截主鍵 (`PK`) 重複錯誤並顯示友善提示，同時保留已填寫的表單內容（Sticky Form）方便即時修正。
* **編輯員工資料 (`GET/POST /staff/edit/<staff_id>`)**：員工編號 (`ID`) 鎖定唯讀不可修改，預先載入既有資料並支援表單驗證與更新。
* **刪除員工資料 (`POST /staff/delete/<staff_id>`)**：附帶前端確認視窗防呆機制，刪除後自動跳轉回列表頁。
* **RESTful JSON API**：保留純 JSON 溝通接口（`GET /api/get_staff`、`POST /api/add_staff`）與自動化測試腳本。

## 📁 專案目錄結構

```text
flask-demo/
├── app.py                  # Flask 主程式與所有網頁/API 路由定義
├── db_helper.py            # MySQL 資料庫連線與 CRUD 操作模組 (PyMySQL)
├── test_insert_staff.py    # API 自動化測試腳本 (requests)
├── .gitignore              # Git 忽略設定檔
├── README.md               # 專案說明文件
└── templates/              # Jinja2 HTML 網頁樣板
    ├── staff_list.html     # 員工資料管理列表頁
    ├── add_new_data.html   # 新增員工表單頁
    └── edit_staff.html     # 編輯員工表單頁
```

## 🛠️ 環境需求與安裝步驟

### 1. 環境需求
* Python 3.8+
* MySQL 8.0+

### 2. 安裝 Python 套件
建議先建立並啟動虛擬環境（`.venv`），再安裝所需套件：

```bash
pip install flask pymysql requests
```

### 3. 建立 MySQL 資料庫與資料表
請先在本地 MySQL 建立 `TESTDB` 資料庫與 `Staff` 資料表：

```sql
CREATE DATABASE IF NOT EXISTS TESTDB CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE TESTDB;

CREATE TABLE IF NOT EXISTS Staff (
    ID VARCHAR(10) NOT NULL PRIMARY KEY,
    Name VARCHAR(45) NOT NULL,
    DeptId VARCHAR(10) NOT NULL,
    Age INT NULL,
    Gender VARCHAR(10) NULL,
    Salary INT NULL,
    recordDt DATETIME NOT NULL
);
```

### 4. 設定資料庫連線
開啟 `db_helper.py`，確認 `DB_CONFIG` 中的連線資訊（如 `port`、`user`、`password`）與你的本地 MySQL 設定一致：

```python
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "your_mysql_password",
    "database": "TESTDB",
    "charset": "utf8mb4",
    "cursorclass": DictCursor,
}
```

## 🚀 啟動與使用方式

1. 啟動 Flask 伺服器：
   ```bash
   python app.py
   ```
2. 打開瀏覽器前往以下網址開始操作：
   * **員工資料列表（首頁推薦）**：`http://127.0.0.1:5001/staff`
   * **新增員工網頁表單**：`http://127.0.0.1:5001/api/add_new_data`

## 📌 路由一覽表

| 方法 | 路徑 | 類型 | 功能說明 |
| :--- | :--- | :--- | :--- |
| `GET` | `/staff` | 網頁 | 顯示所有員工資料列表 |
| `GET` / `POST` | `/api/add_new_data` | 網頁 | 顯示新增員工表單 / 處理新增提交 |
| `GET` / `POST` | `/staff/edit/<staff_id>` | 網頁 | 顯示編輯員工表單 / 處理修改提交 |
| `POST` | `/staff/delete/<staff_id>` | 網頁 | 刪除指定員工並導回列表頁 |
| `GET` | `/api/get_staff` | JSON API | 取得所有員工資料 (JSON) |
| `POST` | `/api/add_staff` | JSON API | 透過 JSON 格式新增單筆員工資料 |
