"""用户管理服务 - Flask 应用入口"""

import os
import re
from flask import Flask, render_template, request, jsonify

import database as db
from openapi_spec import build_openapi_spec

app = Flask(__name__)

# 年龄合理范围
AGE_MIN = 1
AGE_MAX = 150


def validate_user_data(data, require_id=True):
    """
    校验用户数据，返回 (is_valid, error_message, cleaned_data)
    """
    errors = []
    cleaned = {}

    # ID 校验
    user_id = (data.get("id") or "").strip()
    if require_id:
        if not user_id:
            errors.append("ID 不能为空")
        elif len(user_id) > 64:
            errors.append("ID 长度不能超过 64 个字符")
        elif not re.match(r"^[a-zA-Z0-9_-]+$", user_id):
            errors.append("ID 只能包含字母、数字、下划线和连字符")
    cleaned["id"] = user_id

    # 姓名校验
    name = (data.get("name") or "").strip()
    if not name:
        errors.append("姓名不能为空")
    elif len(name) > 100:
        errors.append("姓名长度不能超过 100 个字符")
    cleaned["name"] = name

    # 年龄校验
    age_raw = data.get("age")
    try:
        age = int(age_raw)
        if age < AGE_MIN or age > AGE_MAX:
            errors.append(f"年龄必须在 {AGE_MIN} 到 {AGE_MAX} 之间")
        cleaned["age"] = age
    except (TypeError, ValueError):
        errors.append("年龄必须是有效的整数")
        cleaned["age"] = None

    # 工作单位校验
    work_unit = (data.get("work_unit") or "").strip()
    if not work_unit:
        errors.append("工作单位不能为空")
    elif len(work_unit) > 200:
        errors.append("工作单位长度不能超过 200 个字符")
    cleaned["work_unit"] = work_unit

    if errors:
        return False, "; ".join(errors), cleaned
    return True, None, cleaned


@app.errorhandler(404)
def not_found(error):
    return jsonify({"success": False, "message": "资源不存在"}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({"success": False, "message": "请求方法不允许"}), 405


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"success": False, "message": "服务器内部错误"}), 500


@app.route("/")
def index():
    """用户管理页面"""
    return render_template("index.html")


@app.route("/docs")
def api_docs_page():
    """API 接口文档页面（Swagger UI）"""
    return render_template("docs.html")


@app.route("/api/docs")
def api_docs():
    """OpenAPI 接口文档（JSON，供执行机自动发现与调用）"""
    server_url = request.host_url.rstrip("/")
    return jsonify(build_openapi_spec(server_url))


@app.route("/api/users", methods=["GET"])
def list_users():
    """查询所有用户"""
    try:
        users = db.get_all_users()
        return jsonify({"success": True, "data": users, "total": len(users)})
    except Exception as e:
        app.logger.error("查询用户列表失败: %s", e)
        return jsonify({"success": False, "message": "查询用户列表失败"}), 500


@app.route("/api/users/<user_id>", methods=["GET"])
def get_user(user_id):
    """按 ID 查询单个用户"""
    try:
        user = db.get_user_by_id(user_id)
        if user is None:
            return jsonify({"success": False, "message": f"用户 ID '{user_id}' 不存在"}), 404
        return jsonify({"success": True, "data": user})
    except Exception as e:
        app.logger.error("查询用户失败: %s", e)
        return jsonify({"success": False, "message": "查询用户失败"}), 500


@app.route("/api/users", methods=["POST"])
def create_user():
    """创建用户"""
    return _handle_create_user()


@app.route("/api/users/add", methods=["POST"])
def add_user():
    """添加用户（与 POST /api/users 等价，便于外部系统调用）"""
    return _handle_create_user()


def _handle_create_user():
    """创建/添加用户的公共逻辑"""
    try:
        data = request.get_json(silent=True) or request.form.to_dict()
        is_valid, error_msg, cleaned = validate_user_data(data)
        if not is_valid:
            return jsonify({"success": False, "message": error_msg}), 400

        if db.get_user_by_id(cleaned["id"]):
            return jsonify({"success": False, "message": f"用户 ID '{cleaned['id']}' 已存在"}), 409

        db.create_user(cleaned["id"], cleaned["name"], cleaned["age"], cleaned["work_unit"])
        user = db.get_user_by_id(cleaned["id"])
        return jsonify({"success": True, "message": "用户创建成功", "data": user}), 201
    except Exception as e:
        app.logger.error("创建用户失败: %s", e)
        return jsonify({"success": False, "message": "创建用户失败"}), 500


@app.route("/api/users/<user_id>", methods=["PUT"])
def update_user(user_id):
    """更新用户"""
    try:
        if not db.get_user_by_id(user_id):
            return jsonify({"success": False, "message": f"用户 ID '{user_id}' 不存在"}), 404

        data = request.get_json(silent=True) or request.form.to_dict()
        is_valid, error_msg, cleaned = validate_user_data(data, require_id=False)
        if not is_valid:
            return jsonify({"success": False, "message": error_msg}), 400

        db.update_user(user_id, cleaned["name"], cleaned["age"], cleaned["work_unit"])
        user = db.get_user_by_id(user_id)
        return jsonify({"success": True, "message": "用户更新成功", "data": user})
    except Exception as e:
        app.logger.error("更新用户失败: %s", e)
        return jsonify({"success": False, "message": "更新用户失败"}), 500


@app.route("/api/users/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    """删除用户"""
    try:
        if not db.get_user_by_id(user_id):
            return jsonify({"success": False, "message": f"用户 ID '{user_id}' 不存在"}), 404

        db.delete_user(user_id)
        return jsonify({"success": True, "message": "用户删除成功"})
    except Exception as e:
        app.logger.error("删除用户失败: %s", e)
        return jsonify({"success": False, "message": "删除用户失败"}), 500


if __name__ == "__main__":
    db.init_db()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "7981"))
    app.run(host=host, port=port, debug=False)
