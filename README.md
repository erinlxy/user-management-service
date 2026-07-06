# 用户管理服务

基于 Python Flask + SQLite 的轻量级用户管理 Web 服务，支持用户信息的增删改查。

## 目录结构

```
user-management-service/
├── app.py                  # Flask 应用入口，定义路由和 API
├── database.py             # 数据库操作模块（增删改查）
├── schema.sql              # 数据库建表 SQL 脚本
├── requirements.txt        # Python 依赖包列表
├── start.sh                # Linux 一键启动脚本
├── data/                   # 数据库文件目录（首次启动自动创建）
│   └── users.db            # SQLite 数据库文件
├── static/                 # 静态资源
│   └── style.css           # 页面样式
├── templates/              # HTML 模板
│   └── index.html          # 用户管理页面
└── docs/                   # 文档
    ├── API.md              # API 接口文档
    └── DEPLOYMENT.md       # 服务启动说明
```

## 快速开始

### Linux 一键启动

```bash
cd user-management-service
chmod +x start.sh
./start.sh
```

后台运行：`./start.sh -d`  
停止服务：`./start.sh --stop`

### 手动启动

```bash
cd user-management-service
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

浏览器访问 `http://localhost:7981` 即可使用。

详细部署说明请参阅 [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)，API 文档请参阅 [docs/API.md](docs/API.md)。

## OpenClaw Skill

本项目提供 OpenClaw skill，供 OpenClaw 执行机自动读取远程接口文档并查询用户信息：

```bash
# 安装到 OpenClaw workspace
openclaw skills install ./skills/user-management-api

# 或直接运行脚本（默认连接 http://7.249.157.152:7981）
python skills/user-management-api/scripts/fetch_users.py
python check_api_docs.py
```

详见 [skills/user-management-api/SKILL.md](skills/user-management-api/SKILL.md)。

## 技术选型

| 组件 | 选择 | 说明 |
|------|------|------|
| 语言 | Python 3.8+ | 部署简单，生态成熟 |
| Web 框架 | Flask 3.x | 轻量灵活，适合小型服务 |
| 数据库 | SQLite | 零配置，无需独立数据库服务 |
| 前端 | HTML + CSS + JavaScript | 简洁可用，无额外构建步骤 |

## 功能特性

- 用户信息录入（姓名、年龄、ID、工作单位）
- 用户列表展示
- 按 ID 查询、编辑、删除用户
- RESTful API 接口
- 输入参数校验与异常处理
