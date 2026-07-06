# 用户管理 API — Skill 参考

## Skill 内固定接口

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/docs` | GET | 获取 OpenAPI 3.0 JSON |

## 文档解析字段

| 字段 | 用途 |
|------|------|
| `servers[0].url` | 业务请求基础地址 |
| `paths[<path>].get.operationId` | `listUsers` / `getUser` |
| `paths` 的键 | 实际请求 path（含 `{user_id}` 时需替换） |
| `components.schemas` | 响应结构参考 |

## 调用链

```
curl {BASE}/api/docs     → 解析 OpenAPI
curl {SERVER}{path}      → path 来自文档，非 skill 写死
```

## 环境变量

| 变量 | 默认 |
|------|------|
| `USER_MGMT_HOST` | `124.71.69.102` |
| `USER_MGMT_PORT` | `7981` |

默认 `{BASE}` = `http://124.71.69.102:7981`
