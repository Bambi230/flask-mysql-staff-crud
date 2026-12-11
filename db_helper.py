
from datetime import datetime

import pymysql
from pymysql.cursors import DictCursor

# 資料庫連線設定
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "12345",
    "database": "TESTDB",
    "charset": "utf8mb4",
    "cursorclass": DictCursor,  # 讓查詢結果直接以 dict 形式回傳
}

def get_all_staff():
    """撈取 Staff 資料表的所有資料"""
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            sql = """
                SELECT 
                    ID, Name, DeptId, Age, Gender, Salary, 
                    DATE_FORMAT(recordDt, '%Y-%m-%d %H:%i:%s') AS recordDt 
                FROM Staff
            """
            cursor.execute(sql)
            result = cursor.fetchall()
            return result
    except Exception as e:
        print(f"Database query error: {e}")
        raise e
    finally:
        if connection:
            connection.close()

def insert_staff(staff_data):
    """新增一筆員工資料至 Staff 資料表"""
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            sql = """
                INSERT INTO Staff (ID, Name, DeptId, Age, Gender, Salary, recordDt)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            # 若前端未傳入 recordDt，則自動帶入系統當前時間
            record_dt = staff_data.get("recordDt") or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            values = (
                staff_data["ID"],
                staff_data["Name"],
                staff_data["DeptId"],
                staff_data.get("Age"),      # 允許為 None (對應資料庫 NULL)
                staff_data.get("Gender"),   # 允許為 None
                staff_data.get("Salary"),   # 允許為 None
                record_dt
            )
            cursor.execute(sql, values)
        
        # 寫入操作必須執行 commit 才會真正存入資料庫
        connection.commit()
        return True
    except pymysql.err.IntegrityError as e:
        # 攔截主鍵重複 (Duplicate entry) 等完整性錯誤
        if connection:
            connection.rollback()
        raise ValueError(f"員工 ID '{staff_data.get('ID')}' 已存在或資料格式違反限制") from e
    except Exception as e:
        if connection:
            connection.rollback()
        raise e
    finally:
        if connection:
            connection.close()

#_________________________________________________________________________________________________
# 以下為新增功能
#_________________________________________________________________________________________________

# 點選某位員工的「編輯」時，先用他的 ID 撈出單筆舊資料，才能把原本的姓名、部門、年齡等數值預先填進修改表單
def get_staff_by_id(staff_id):
    """根據員工 ID 查詢單筆員工資料"""
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            sql = """
                SELECT ID, Name, DeptId, Age, Gender, Salary
                FROM Staff
                WHERE ID = %s
            """
            cursor.execute(sql, (staff_id,))
            return cursor.fetchone()  # 找不到時會回傳 None
    except Exception as e:
        print(f"Database query single error: {e}")
        raise e
    finally:
        if connection:
            connection.close()

# 接收修改後的表單資料，透過 UPDATE ... WHERE ID = %s 更新該筆紀錄
def update_staff(staff_id, staff_data):
    """根據員工 ID 更新員工資料"""
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            sql = """
                UPDATE Staff
                SET Name = %s, DeptId = %s, Age = %s, Gender = %s, Salary = %s
                WHERE ID = %s
            """
            values = (
                staff_data["Name"],
                staff_data["DeptId"],
                staff_data.get("Age"),
                staff_data.get("Gender"),
                staff_data.get("Salary"),
                staff_id,
            )
            cursor.execute(sql, values)
        connection.commit()
        return True
    except Exception as e:
        if connection:
            connection.rollback()
        raise e
    finally:
        if connection:
            connection.close()

# 接收要刪除的員工 ID，透過 DELETE FROM Staff WHERE ID = %s 移除資料
def delete_staff(staff_id):
    """根據員工 ID 刪除單筆員工資料"""
    connection = None
    try:
        connection = pymysql.connect(**DB_CONFIG)
        with connection.cursor() as cursor:
            sql = "DELETE FROM Staff WHERE ID = %s"
            cursor.execute(sql, (staff_id,))
        connection.commit()
        return True
    except Exception as e:
        if connection:
            connection.rollback()
        raise e
    finally:
        if connection:
            connection.close()
