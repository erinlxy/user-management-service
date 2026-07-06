---
name: user-management-api
description: 通过远程用户管理系统的 OpenAPI 接口文档发现并调用查询用户接口。Use when fetching user info from a remote user-management-service, reading /api/docs, listUsers, or getUser.
metadata: {"openclaw":{"requires":{"anyBins":["python3","python"]},"primaryEnv":"USER_MGMT_HOST","emoji":"👤"}}
---

# 用户管理 API 查询

从远程用户管理系统获取用户信息。**Skill 内只固定文档接口 `/api/docs`，其余业务接口路径一律从文档解析。**

## 前置条件

- 远程服务已启动（默认端口 `7981`）
- 网络可达：`http://<远程IP>:7981/api/docs`
- 本机有 `python3` 或 `python`

## 快速执行

```bash
python3 {baseDir}/scripts/fetch_users.py
python3 {baseDir}/scripts/fetch_users.py --host <远程IP>
python3 {baseDir}/scripts/fetch_users.py --user-id user001
python3 {baseDir}/scripts/fetch_users.py --docs-only
```

## 工作流程

1. **确定远程地址**（默认 `http://124.71.69.102:7981`，可通过 `--host` / `USER_MGMT_HOST` 覆盖）

2. **获取接口文档**（Skill 内唯一固定接口）
   - `GET http://<host>:7981/api/docs`

3. **从文档解析业务接口**
   - 读取 `servers[0].url` 作为服务基础地址
   - 在 `paths` 中查找 `operationId` 为 `listUsers`、`getUser` 的 GET 接口
   - **不要猜测或硬编码业务 path**，以文档返回为准

4. **按文档调用并返回结果**
   - 脚本输出 JSON，`response` 为业务数据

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

## 规则

- Skill 内**不得写死**除 `/api/docs` 以外的任何业务接口路径
- 只调用文档中的**读取**类接口（`listUsers` / `getUser`）
- 将脚本输出的 JSON 解析后，用自然语言向用户汇报结果

## 详细参考

- 文档解析说明见 [reference.md](reference.md)
