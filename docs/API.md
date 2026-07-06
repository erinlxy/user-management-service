# 用户管理服务 API 接口文档

服务基础地址：`http://7.249.157.152:7981`

## 接口文档（供执行机自动发现）

其他执行机可通过以下方式获取机器可读的接口文档，解析后自动调用对应 API：

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/docs` | GET | 返回 OpenAPI 3.0 JSON 文档，包含所有接口的路径、方法、参数和响应结构 |
| `/docs` | GET | 浏览器可视化查看接口文档（Swagger UI） |

**执行机调用流程：**

1. 请求 `GET http://7.249.157.152:7981/api/docs` 获取 OpenAPI 文档
2. 从文档的 `servers[0].url` 读取服务基础地址
3. 从 `paths` 中解析各接口的 URL、HTTP 方法、请求参数
4. 按文档定义发起 HTTP 请求获取数据

**Python 示例（查询所有用户）：**

```python
import requests

base = "http://7.249.157.152:7981"
spec = requests.get(f"{base}/api/docs").json()
server = spec["servers"][0]["url"]
list_op = spec["paths"]["/api/users"]["get"]

resp = requests.get(f"{server}/api/users")
users = resp.json()
print(users)
```

---

所有 API 响应均为 JSON 格式，通用字段说明：

| 字段 | 类型 | 说明 |
|------|------|------|
| success | boolean | 请求是否成功 |
| message | string | 提示信息（失败时返回） |
| data | object/array | 业务数据（成功时返回） |

---

## 1. 查询所有用户

获取数据库中所有用户列表。

- **URL**: `/api/users`
- **方法**: `GET`
- **请求参数**: 无

### 成功响应（200）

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

### 失败响应（500）

```json
{
  "success": false,
  "message": "查询用户列表失败"
}
```

---

## 2. 按 ID 查询单个用户

根据用户唯一标识查询单个用户信息。

- **URL**: `/api/users/<user_id>`
- **方法**: `GET`
- **路径参数**:

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 是 | 用户唯一标识 |

### 成功响应（200）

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

### 失败响应（404）

```json
{
  "success": false,
  "message": "用户 ID 'user001' 不存在"
}
```

---

## 3. 创建用户

新增一条用户记录。

- **URL**: `/api/users`
- **方法**: `POST`
- **Content-Type**: `application/json`

### 请求参数（Body）

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| id | string | 是 | 用户唯一标识，1-64 字符，仅允许字母、数字、下划线和连字符 |
| name | string | 是 | 姓名，1-100 字符 |
| age | integer | 是 | 年龄，范围 1-150 |
| work_unit | string | 是 | 工作单位，1-200 字符 |

### 请求示例

```json
{
  "id": "user001",
  "name": "张三",
  "age": 28,
  "work_unit": "华为技术有限公司"
}
```

### 成功响应（201）

```json
{
  "success": true,
  "message": "用户创建成功",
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

### 失败响应

**参数校验失败（400）**

```json
{
  "success": false,
  "message": "姓名不能为空; 年龄必须在 1 到 150 之间"
}
```

**ID 已存在（409）**

```json
{
  "success": false,
  "message": "用户 ID 'user001' 已存在"
}
```

---

## 4. 添加用户

通过专用接口添加用户，功能与「创建用户」相同。

- **URL**: `/api/users/add`
- **方法**: `POST`
- **Content-Type**: `application/json`

请求参数、响应格式与 [创建用户](#3-创建用户) 完全一致。

### curl 示例

```bash
curl -s -X POST http://124.71.69.102:7981/api/users/add \
  -H "Content-Type: application/json" \
  -d '{"id":"user003","name":"王五","age":25,"work_unit":"某某公司"}'
```

---

## 5. 更新用户

根据 ID 更新用户信息。

- **URL**: `/api/users/<user_id>`
- **方法**: `PUT`
- **Content-Type**: `application/json`

### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 是 | 要更新的用户唯一标识 |

### 请求参数（Body）

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 姓名，1-100 字符 |
| age | integer | 是 | 年龄，范围 1-150 |
| work_unit | string | 是 | 工作单位，1-200 字符 |

> 注意：更新时不需要传 `id` 字段，ID 通过 URL 路径指定且不可修改。

### 请求示例

```json
{
  "name": "张三（更新）",
  "age": 29,
  "work_unit": "华为技术有限公司"
}
```

### 成功响应（200）

```json
{
  "success": true,
  "message": "用户更新成功",
  "data": {
    "id": "user001",
    "name": "张三（更新）",
    "age": 29,
    "work_unit": "华为技术有限公司",
    "created_at": "2026-07-06 10:30:00",
    "updated_at": "2026-07-06 11:00:00"
  }
}
```

### 失败响应

**用户不存在（404）**

```json
{
  "success": false,
  "message": "用户 ID 'user999' 不存在"
}
```

**参数校验失败（400）**

```json
{
  "success": false,
  "message": "工作单位不能为空"
}
```

---

## 6. 删除用户

根据 ID 删除用户记录。

- **URL**: `/api/users/<user_id>`
- **方法**: `DELETE`

### 路径参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| user_id | string | 是 | 要删除的用户唯一标识 |

### 成功响应（200）

```json
{
  "success": true,
  "message": "用户删除成功"
}
```

### 失败响应（404）

```json
{
  "success": false,
  "message": "用户 ID 'user999' 不存在"
}
```

---

## 7. 获取接口文档（OpenAPI）

- **URL**: `/api/docs`
- **方法**: `GET`
- **说明**: 返回 OpenAPI 3.0 格式的 JSON 接口文档，供执行机自动发现与调用 API。

### 成功响应（200）

返回完整的 OpenAPI 规范 JSON，包含 `servers`、`paths`、`components.schemas` 等字段。

---

## 8. 接口文档页面

- **URL**: `/docs`
- **方法**: `GET`
- **说明**: 返回 Swagger UI 页面，可在浏览器中可视化查看和测试所有 API。

---

## 9. 用户管理页面

- **URL**: `/`
- **方法**: `GET`
- **说明**: 返回用户管理 Web 页面，包含信息录入表单和用户列表。

---

## HTTP 状态码汇总

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 201 | 创建成功 |
| 400 | 请求参数校验失败 |
| 404 | 资源不存在 |
| 405 | 请求方法不允许 |
| 409 | 资源冲突（如 ID 重复） |
| 500 | 服务器内部错误 |
