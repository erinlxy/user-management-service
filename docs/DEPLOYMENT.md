# 用户管理服务启动说明

## 一、环境依赖

| 依赖项 | 版本要求 |
|--------|----------|
| 操作系统 | Linux（Ubuntu 20.04+、CentOS 7+、Debian 10+ 等） |
| Python | 3.8 及以上 |
| pip | 随 Python 安装，建议 pip 20.0+ |

> 本项目使用 SQLite 作为数据库，无需额外安装数据库服务。

---

## 二、依赖包安装

### 1. 进入项目目录

```bash
cd user-management-service
```

### 2. 创建虚拟环境（推荐）

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

安装完成后可通过以下命令验证：

```bash
python -c "import flask; print(flask.__version__)"
```

---

## 三、数据库初始化

服务首次启动时会自动初始化数据库，无需手动操作。如需手动初始化，可执行：

```bash
python -c "import database; database.init_db(); print('数据库初始化完成')"
```

初始化后会自动完成以下操作：

1. 创建 `data/` 目录
2. 创建 SQLite 数据库文件 `data/users.db`
3. 执行 `schema.sql` 中的建表语句

### 手动查看数据库（可选）

```bash
sqlite3 data/users.db ".schema users"
```

---

## 四、服务启动

### 方式一：一键启动（推荐）

```bash
chmod +x start.sh
./start.sh
```

脚本会自动完成：检查 Python 版本、创建虚拟环境、安装依赖、启动服务。

**后台运行：**

```bash
./start.sh -d
```

**停止后台服务：**

```bash
./start.sh --stop
```

**查看后台日志：**

```bash
tail -f server.log
```

### 方式二：直接启动（开发/测试）

```bash
python app.py
```

启动成功后终端会显示类似输出：

```
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:7981
 * Running on http://<服务器IP>:7981
```

### 方式三：使用 gunicorn 启动（生产环境推荐）

```bash
pip install gunicorn
gunicorn -w 2 -b 0.0.0.0:7981 app:app
```

### 方式四：后台运行

```bash
nohup python app.py > server.log 2>&1 &
```

查看日志：

```bash
tail -f server.log
```

---

## 五、验证服务是否启动成功

### 1. 检查端口监听

```bash
ss -tlnp | grep 7981
# 或
netstat -tlnp | grep 7981
```

预期输出应包含 `0.0.0.0:7981` 或 `*:7981`。

### 2. 浏览器访问

在浏览器中打开：

```
http://<服务器IP>:7981
```

应能看到用户管理页面，包含录入表单和用户列表。

### 3. curl 接口测试

**查询所有用户：**

```bash
curl -s http://localhost:7981/api/users | python3 -m json.tool
```

**创建用户：**

```bash
curl -s -X POST http://localhost:7981/api/users \
  -H "Content-Type: application/json" \
  -d '{"id":"user001","name":"张三","age":28,"work_unit":"华为技术有限公司"}' \
  | python3 -m json.tool
```

**按 ID 查询用户：**

```bash
curl -s http://localhost:7981/api/users/user001 | python3 -m json.tool
```

**更新用户：**

```bash
curl -s -X PUT http://localhost:7981/api/users/user001 \
  -H "Content-Type: application/json" \
  -d '{"name":"张三（更新）","age":29,"work_unit":"华为技术有限公司"}' \
  | python3 -m json.tool
```

**删除用户：**

```bash
curl -s -X DELETE http://localhost:7981/api/users/user001 | python3 -m json.tool
```

---

## 六、常见问题排查

### 1. 端口 7981 被占用

**现象**：启动时报错 `Address already in use` 或 `OSError: [Errno 98]`。

**排查**：

```bash
ss -tlnp | grep 7981
```

**解决**：

- 停止占用端口的进程：`kill <PID>`
- 或修改 `app.py` 最后一行的端口号

### 2. Python 版本过低

**现象**：启动时报语法错误或模块不兼容。

**排查**：

```bash
python3 --version
```

**解决**：安装 Python 3.8+，或使用 `python3.8`、`python3.10` 等明确版本启动。

### 3. 依赖包安装失败

**现象**：`pip install` 报错。

**解决**：

```bash
pip install --upgrade pip
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 4. 数据库文件权限问题

**现象**：启动时报 `Permission denied` 或无法写入数据库。

**排查**：

```bash
ls -la data/
```

**解决**：

```bash
mkdir -p data
chmod 755 data
```

### 5. 防火墙阻止访问

**现象**：本机 curl 正常，但远程浏览器无法访问。

**解决（以 firewalld 为例）**：

```bash
sudo firewall-cmd --permanent --add-port=7981/tcp
sudo firewall-cmd --reload
```

**解决（以 ufw 为例）**：

```bash
sudo ufw allow 7981/tcp
```

### 6. 服务启动后无响应

**排查步骤**：

1. 查看进程是否在运行：`ps aux | grep app.py`
2. 查看日志：`cat server.log`
3. 确认绑定地址为 `0.0.0.0`（而非 `127.0.0.1`），否则外部无法访问

---

## 七、停止服务

**前台运行**：按 `Ctrl + C`

**后台运行**：

```bash
ps aux | grep app.py
kill <PID>
```

**gunicorn 方式**：

```bash
pkill -f "gunicorn.*app:app"
```
