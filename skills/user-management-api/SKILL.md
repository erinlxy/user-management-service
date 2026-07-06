---
name: user-management-api
description: 通过远程用户管理系统的 OpenAPI 接口文档发现并调用查询用户接口。Use when fetching user info from a remote user-management-service, reading /api/docs, listUsers, or getUser.
metadata: {"openclaw":{"requires":{"anyBins":["python3","python"]},"primaryEnv":"USER_MGMT_HOST","emoji":"👤"}}
---

# 用户管理 API 查询

从远程执行机上的**用户管理系统**获取用户信息。流程：先读 OpenAPI 文档，再按文档调用查询接口。

## 前置条件

- 远程服务已启动（默认端口 `7981`）
- 网络可达：`http://<远程IP>:7981/api/docs`
- 本机有 `python3` 或 `python`

## 快速执行

用 `exec` 运行 skill 自带脚本（推荐，默认连接 `http://124.71.69.102:7981`）：

```bash
python3 {baseDir}/scripts/fetch_users.py
```

指定其他服务器：

```bash
python3 {baseDir}/scripts/fetch_users.py --host <远程IP>
```

查询单个用户：

```bash
python3 {baseDir}/scripts/fetch_users.py --user-id user001
```

指定完整地址：

```bash
python3 {baseDir}/scripts/fetch_users.py --base-url http://124.71.69.102:7981
```

仅查看接口文档摘要（不调用业务接口）：

```bash
python3 {baseDir}/scripts/fetch_users.py --docs-only
```

## 工作流程

1. **确定远程地址**
   - 默认连接 `http://124.71.69.102:7981`
   - 用户指定其他地址时，使用 `--host` 或 `--base-url`
   - 也可通过环境变量 `USER_MGMT_HOST` 覆盖（端口 `USER_MGMT_PORT`，默认 `7981`）

2. **获取接口文档**
   - 请求 `GET http://<host>:7981/api/docs`
   - 文档为 OpenAPI 3.0 JSON

3. **定位查询用户接口**
   - `listUsers` → `GET /api/users`（查询全部用户）
   - `getUser` → `GET /api/users/{user_id}`（按 ID 查询）

4. **调用接口并返回结果**
   - 脚本输出 JSON，字段 `response` 为业务数据
   - 成功时 `response.success == true`，用户列表在 `response.data`

## 响应格式

查询全部用户成功示例：

```json
{
  "success": true,
  "operation": "listUsers",
  "response": {
    "success": true,
    "data": [{"id": "user001", "name": "张三", "age": 28, "work_unit": "..."}],
    "total": 1
  }
}
```

## 配置示例（openclaw.json）

```json5
{
  skills: {
    entries: {
      "user-management-api": {
        enabled: true,
        env: {
          USER_MGMT_HOST: "124.71.69.102",
          USER_MGMT_PORT: "7981",
        },
      },
    },
  },
}
```

## 故障排查

| 现象 | 处理 |
|------|------|
| 连接失败 | 确认远程 `./start.sh` 已启动，防火墙/安全组放行 7981 |
| 文档获取失败 | 访问 `http://<IP>:7981/api/docs` 验证 |
| 用户不存在 | 检查 `--user-id` 是否正确 |
| 脚本找不到 | 使用 `{baseDir}/scripts/fetch_users.py` 绝对路径 |

## 规则

- 只调用**读取**类接口（`listUsers` / `getUser`），不要擅自创建、修改或删除用户，除非用户明确要求
- 不要将远程地址硬编码到 skill 中，始终从用户输入或环境变量读取
- 将脚本输出的 JSON 解析后，用自然语言向用户汇报结果

## 详细参考

- 接口字段说明见 [reference.md](reference.md)
