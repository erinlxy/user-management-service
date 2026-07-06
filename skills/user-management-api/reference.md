# 用户管理 API — Skill 参考

## Skill 内固定接口

Skill 中**唯一写死的接口**：

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/docs` | GET | 获取 OpenAPI 3.0 JSON 文档 |

## 从文档解析业务接口

获取 `/api/docs` 后，按以下字段解析，**不要在 skill 中预设业务 path**：

1. `servers[0].url` — 服务基础地址
2. `paths` — 遍历各 path 下的 HTTP 方法
3. `operationId` — 匹配 `listUsers`（查全部）、`getUser`（按 ID 查）
4. `components.schemas` — 响应字段结构

## 调用逻辑

```
GET {base}/api/docs          → 解析 OpenAPI
GET {server}{paths中的path}  → 按文档调用（path 来自文档，非 skill 写死）
```

## 环境变量

| 变量 | 说明 | 默认 |
|------|------|------|
| `USER_MGMT_HOST` | 远程服务器 IP 或域名 | `124.71.69.102` |
| `USER_MGMT_PORT` | 服务端口 | `7981` |

默认服务地址：`http://124.71.69.102:7981`
