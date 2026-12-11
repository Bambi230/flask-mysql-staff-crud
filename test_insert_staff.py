import requests

BASE_URL = "http://127.0.0.1:5001"


def test_add_staff():
    """測試 POST /api/add_staff 新增員工資料"""
    url = f"{BASE_URL}/api/add_staff"
    payload = {
        "ID": "E001",
        "Name": "王小明",
        "DeptId": "D01",
        "Age": 28,
        "Gender": "M",
        "Salary": 55000,
    }

    try:
        # 使用 json=payload 會自動設定 Content-Type: application/json
        response = requests.post(url, json=payload, timeout=5)
        print(f"[POST] 狀態碼: {response.status_code}")
        print("[POST] 回傳內容:", response.json())
    except requests.exceptions.RequestException as e:
        print(f"請求發生錯誤: {e}")


def test_get_staff():
    """測試 GET /api/get_staff 撈取所有員工資料"""
    url = f"{BASE_URL}/api/get_staff"

    try:
        response = requests.get(url, timeout=5)
        print(f"\n[GET] 狀態碼: {response.status_code}")
        print("[GET] 回傳內容:", response.json())
    except requests.exceptions.RequestException as e:
        print(f"請求發生錯誤: {e}")


if __name__ == "__main__":
    test_add_staff()
    test_get_staff()