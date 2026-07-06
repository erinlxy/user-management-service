# 用户管理服务 API 参考

## 文档端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/docs` | GET | OpenAPI 3.0 JSON，供执行机自动发现接口 |
| `/docs` | GET | Swagger UI 可视化文档 |

## 查询用户接口

### listUsers — 查询全部用户

- **operationId**: `listUsers`
- **方法**: `GET /api/users`
- **响应**:

```json
{
  "success": true,
  "data": [
    {
      "id": "user001",
      "name": "张三",
      "age": 28,
      "work_unit": "华为技术有限公司",
      "created_at": "2026-07-06 10:30:00",
      "updated_at": "2026-07-06 10:30:00"
    }
  ],
  "total": 1
}
```

### getUser — 按 ID 查询

- **operationId**: `getUser`
- **方法**: `GET /api/users/{user_id}`
- **路径参数**: `user_id` — 用户唯一标识
- **响应**:

```json
{
  "success": true,
  "data": {
    "id": "user001",
    "name": "张三",
    "age": 28,
    "work_unit": "华为技术有限公司",
    "created_at": "2026-07-06 10:30:00",
    "updated_at": "2026-07-06 10:30:00"
  }
}
```

## OpenAPI 解析要点

1. `servers[0].url` — 服务基础地址
2. `paths["/api/users"].get.operationId` — `listUsers`
3. `paths["/api/users/{user_id}"].get.operationId` — `getUser`

## 环境变量

| 变量 | 说明 | 默认 |
|------|------|------|
| `USER_MGMT_HOST` | 远程服务器 IP 或域名 | `124.71.69.102` |
| `USER_MGMT_PORT` | 服务端口 | `7981` |

默认服务地址：`http://124.71.69.102:7981`
