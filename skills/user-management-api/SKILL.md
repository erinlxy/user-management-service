---
name: user-management-api
description: 通过远程用户管理系统的 OpenAPI 接口文档发现并调用查询用户接口。Use when fetching user info from a remote user-management-service, reading /api/docs, listUsers, or getUser.
metadata: {"openclaw":{"requires":{"anyBins":["curl"]},"primaryEnv":"USER_MGMT_HOST","emoji":"👤"}}
---

# 用户管理 API 查询

从远程用户管理系统获取用户信息。**不要运行 skill 目录下的任何脚本**（本 skill 不提供脚本）。使用 `exec` + `curl` 按下列步骤操作。

Skill 内**只固定文档接口** `/api/docs`，业务接口 path 一律从文档解析。

## 服务地址

- 默认：`http://124.71.69.102:7981`
- 优先使用用户指定的 IP/域名，或环境变量 `USER_MGMT_HOST`、`USER_MGMT_PORT`（默认 7981）

记为 `{BASE}`，例如 `http://124.71.69.102:7981`。

## 步骤 1：获取接口文档

```bash
curl -s "{BASE}/api/docs"
```

解析返回的 JSON（OpenAPI 3.0）。

## 步骤 2：从文档解析调用信息

1. `servers[0].url` → 记为 `{SERVER}`
2. 在 `paths` 中找到 `operationId == "listUsers"` 的 **GET** 项 → 得到 `{LIST_PATH}`（如文档中的 path 键）
3. 若需按 ID 查询，找 `operationId == "getUser"` 的 **GET** 项 → 得到 `{GET_PATH}`（含 `{user_id}` 占位）

**不得猜测 path**，必须以文档为准。

## 步骤 3：调用查询接口

查询全部用户：

```bash
curl -s "{SERVER}{LIST_PATH}"
```

按 ID 查询（将 `{user_id}` 替换为实际 ID）：

```bash
curl -s "{SERVER}{GET_PATH}"
```

示例：若文档中 `LIST_PATH` 为 `/api/all_users`，则请求 `{SERVER}/api/all_users`。

## 步骤 4：解读并回复用户

- 成功时 JSON 含 `success: true`，用户列表在 `data`，总数在 `total`
- 失败时说明 HTTP 状态码与 `message` 字段
- 用自然语言汇总，不要只贴原始 JSON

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

- **禁止**修改或创建 skill 目录下的脚本文件
- Skill 内**不得写死**除 `/api/docs` 以外的业务 path
- 只调用文档中的**读取**接口（`listUsers` / `getUser`），勿擅自增删改用户
- 文档 path 与真实服务不一致时，按文档请求可能 404，如实告知用户

## 详细参考

见 [reference.md](reference.md)
