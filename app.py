"""
Flask demo.
"""

from flask import Flask, jsonify, redirect, render_template, request
from db_helper import delete_staff, get_all_staff, get_staff_by_id, insert_staff, update_staff



app = Flask(__name__)

@app.route("/")
def hello():
    return """
    <h1>Hello Flask!</h1>
    <h2> Hi Bambi </h2>
    first row<br>
    second row
    <img src="/static/img/hi.jpg">
    """

@app.route("/greet/<user_name>")
def greet(user_name):
    return f"Hello {user_name}!"

@app.route("/greet_tmpl/<user_name>")
def greet_tmpl(user_name):
    return render_template(
        "greet.html",
        username=user_name,
    )

# GET /api/emp_info/6609/Bambi
@app.route("/api/emp_info/<int:dep_id>/<string:name>")
def get_emp(dep_id, name):
    sql = f"""
    select
        emp_name,
        emp_id,
        dep_id,
        gender
    from emp
    where dep_id = '{dep_id}'
    and name = '{name}'
    """
    # result = query(sql)
    return {
        "emp_name": name,
        "emp_id": 123321,
        "dep_id": dep_id,
        "gender": "M",
    }

# GET /hello_get?name=Bambi&age=28
@app.route("/hello_get")
def hello_get():
    name = request.args.get("name")
    age = request.args.get("age")
    if not name:
        return "Who are you?"
    if not age:
        return f"Hello {name}. How old are you?"
    return f"Hello {name}, you are {age} years old."

@app.route("/hello_post", methods=["GET", "POST"])
def hello_post():
    html = """
    <form method="POST">
        <label for="name">Name:</label><br>
        <input type="text" id="name" name="name" required><br><br>

        <label for="password">Password:</label><br>
        <input type="password" id="password" name="password" required><br><br>

        <button type="submit">Submit</button>
    </form>
    """
    if request.method == "POST":
        name = request.form.get("name")
        password = request.form.get("password")
        html += f"""
        Hello {name}. Your password is {password}
        """
    return html

@app.route("/hello_post_tmpl", methods=["GET", "POST"])
def hello_post_tmpl():
    name = request.form.get("name")
    password = request.form.get("password")

    return render_template(
        "hello_post.html",
        request_method = request.method,
        name=name,
        password=password,
    )

@app.route("/api/get_staff", methods=["GET"])
def api_get_staff():
    try:
        staff_list = get_all_staff()
        return jsonify({
            "status": "success",
            "count": len(staff_list),
            "data": staff_list
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

@app.route("/api/add_staff", methods=["POST"])
def api_add_staff():
    # 1. 取得前端傳來的 JSON 資料
    data = request.get_json(silent=True)
    if not data:
        return jsonify({
            "status": "error",
            "message": "請提供有效的 JSON 格式資料 (Content-Type: application/json)"
        }), 400

    # 2. 驗證資料表中的 NOT NULL 必填欄位
    required_fields = ["ID", "Name", "DeptId"]
    missing_fields = [field for field in required_fields if not data.get(field)]
    if missing_fields:
        return jsonify({
            "status": "error",
            "message": f"缺少必填欄位: {', '.join(missing_fields)}"
        }), 400

    # 3. 寫入資料庫
    try:
        insert_staff(data)
        return jsonify({
            "status": "success",
            "message": "員工資料新增成功",
            "data": data
        }), 201
    except ValueError as ve:
        return jsonify({
            "status": "error",
            "message": str(ve)
        }), 409  # 409 Conflict 代表資料衝突 (如 ID 重複)
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500

#__________________________________________________________________________________________
# 以下為新增功能
#__________________________________________________________________________________________

# 透過瀏覽器表單新增資料  # 網頁表單格式在 templates/add_new_data.html
@app.route("/api/add_new_data", methods=["GET", "POST"])
def add_new_data():
    if request.method == "GET":
        return render_template("add_new_data.html", form_data={})

    # 1. 取得表單原始資料（用來在發生錯誤時保留使用者輸入）
    form_data = request.form.to_dict()

    # 2. 驗證必填欄位（先去除前後空白再檢查）
    required_fields = ["ID", "Name", "DeptId"]
    missing_fields = [
        field for field in required_fields 
        if not form_data.get(field, "").strip()
    ]
    if missing_fields:
        return render_template(
            "add_new_data.html",
            form_data=form_data,
            error=f"缺少必填欄位：{', '.join(missing_fields)}"
        )

    # 3. 整理與清洗要寫入資料庫的資料（選填留空轉為 None）
    age_str = form_data.get("Age", "").strip()
    gender_str = form_data.get("Gender", "").strip()
    salary_str = form_data.get("Salary", "").strip()

    try:
        staff_data = {
            "ID": form_data["ID"].strip(),
            "Name": form_data["Name"].strip(),
            "DeptId": form_data["DeptId"].strip(),
            "Age": int(age_str) if age_str else None,
            "Gender": gender_str if gender_str else None,
            "Salary": int(salary_str) if salary_str else None,
        }
    except ValueError:
        return render_template(
            "add_new_data.html",
            form_data=form_data,
            error="年齡與薪資必須為有效的整數"
        )

    # 4. 正式寫入 MySQL 資料庫（包含 PK 主鍵重複攔截）
    try:
        insert_staff(staff_data)
        # 新增成功後，傳入空的 form_data={} 清空表單，方便繼續新增下一筆
        return render_template(
            "add_new_data.html",
            form_data={},
            success=f"員工 {staff_data['Name']}（ID: {staff_data['ID']}）資料新增成功！"
        )
    except ValueError as ve:
        # 捕捉 db_helper 拋出的「ID 已存在」錯誤，並保留原輸入資料讓使用者直接改 ID
        return render_template(
            "add_new_data.html",
            form_data=form_data,
            error=str(ve)
        )
    except Exception as e:
        return render_template(
            "add_new_data.html",
            form_data=form_data,
            error=f"系統發生未預期錯誤：{str(e)}"
        )


# 建立「員工資料列表網頁」(Read)  # 瀏覽器上顯示的表格格式 templates/staff_list.html
@app.route("/staff", methods=["GET"])
def staff_list_page():
    try:
        staff_list = get_all_staff()
        return render_template("staff_list.html", staff_list=staff_list)
    except Exception as e:
        return render_template("staff_list.html", staff_list=[], error=f"讀取資料失敗：{str(e)}")

# 新增「刪除員工」路由
@app.route("/staff/delete/<string:staff_id>", methods=["POST"])
def delete_staff_route(staff_id):
    try:
        delete_staff(staff_id)
        return redirect("/staff")
    except Exception as e:
        # 若刪除發生異常，重新載入列表並顯示錯誤訊息
        staff_list = get_all_staff()
        return render_template(
            "staff_list.html",
            staff_list=staff_list,
            error=f"刪除員工 {staff_id} 失敗：{str(e)}"
        )


# 撰寫「修改員工」路由（Update） #「編輯員工」HTML 表單樣板 templates/edit_staff.html
@app.route("/staff/edit/<string:staff_id>", methods=["GET", "POST"])
def edit_staff_route(staff_id):
    # 情況 1：打開編輯頁面，先從資料庫載入該位員工的舊資料 (GET)
    if request.method == "GET":
        staff = get_staff_by_id(staff_id)
        if not staff:
            return redirect("/staff")
        return render_template("edit_staff.html", form_data=staff)

    # 情況 2：送出修改表單 (POST)
    form_data = request.form.to_dict()
    form_data["ID"] = staff_id  # 確保 ID 始終維持網址指定的員工編號

    # 1. 驗證必填欄位（ID 為主鍵不可改，故檢查 Name 與 DeptId）
    required_fields = ["Name", "DeptId"]
    missing_fields = [
        field for field in required_fields
        if not form_data.get(field, "").strip()
    ]
    if missing_fields:
        return render_template(
            "edit_staff.html",
            form_data=form_data,
            error=f"缺少必填欄位：{', '.join(missing_fields)}"
        )

    # 2. 整理與清洗資料（選填留空轉為 None）
    age_str = form_data.get("Age", "").strip()
    gender_str = form_data.get("Gender", "").strip()
    salary_str = form_data.get("Salary", "").strip()

    try:
        staff_data = {
            "Name": form_data["Name"].strip(),
            "DeptId": form_data["DeptId"].strip(),
            "Age": int(age_str) if age_str else None,
            "Gender": gender_str if gender_str else None,
            "Salary": int(salary_str) if salary_str else None,
        }
    except ValueError:
        return render_template(
            "edit_staff.html",
            form_data=form_data,
            error="年齡與薪資必須為有效的整數"
        )

    # 3. 寫入資料庫更新並跳轉回列表頁
    try:
        update_staff(staff_id, staff_data)
        return redirect("/staff")
    except Exception as e:
        return render_template(
            "edit_staff.html",
            form_data=form_data,
            error=f"更新員工資料失敗：{str(e)}"
        )

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)