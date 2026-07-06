"""OpenAPI 3.0 接口文档定义，供执行机自动发现与调用 API"""


def build_openapi_spec(server_url):
    """根据服务地址生成 OpenAPI 规范文档"""
    return {
        "openapi": "3.0.3",
        "info": {
            "title": "用户管理服务 API",
            "description": (
                "基于 Flask + SQLite 的用户管理 RESTful API。"
                "执行机可通过 GET /api/docs 获取本文档，解析 paths 中的接口定义后调用对应接口。"
            ),
            "version": "1.0.0",
        },
        "servers": [{"url": server_url, "description": "当前服务实例"}],
        "paths": {
            "/api/all_users": {
                "get": {
                    "operationId": "listUsers",
                    "summary": "查询所有用户",
                    "description": "获取数据库中所有用户列表",
                    "tags": ["用户"],
                    "responses": {
                        "200": {
                            "description": "查询成功",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/UserListResponse"}
                                }
                            },
                        },
                        "500": {
                            "description": "服务器内部错误",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                    },
                },
                "post": {
                    "operationId": "createUser",
                    "summary": "创建用户",
                    "description": "新增一条用户记录",
                    "tags": ["用户"],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/UserCreateRequest"},
                                "example": {
                                    "id": "user001",
                                    "name": "张三",
                                    "age": 28,
                                    "work_unit": "华为技术有限公司",
                                },
                            }
                        },
                    },
                    "responses": {
                        "201": {
                            "description": "创建成功",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/UserMutationResponse"}
                                }
                            },
                        },
                        "400": {
                            "description": "参数校验失败",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                        "409": {
                            "description": "用户 ID 已存在",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                        "500": {
                            "description": "服务器内部错误",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                    },
                },
            },
            "/api/all_users/{user_id}": {
                "get": {
                    "operationId": "getUser",
                    "summary": "按 ID 查询单个用户",
                    "tags": ["用户"],
                    "parameters": [
                        {
                            "name": "user_id",
                            "in": "path",
                            "required": True,
                            "description": "用户唯一标识",
                            "schema": {"type": "string", "pattern": "^[a-zA-Z0-9_-]+$"},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "查询成功",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/UserDetailResponse"}
                                }
                            },
                        },
                        "404": {
                            "description": "用户不存在",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                        "500": {
                            "description": "服务器内部错误",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                    },
                },
                "put": {
                    "operationId": "updateUser",
                    "summary": "更新用户",
                    "description": "根据 ID 更新用户信息，ID 不可修改",
                    "tags": ["用户"],
                    "parameters": [
                        {
                            "name": "user_id",
                            "in": "path",
                            "required": True,
                            "description": "要更新的用户唯一标识",
                            "schema": {"type": "string", "pattern": "^[a-zA-Z0-9_-]+$"},
                        }
                    ],
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/UserUpdateRequest"},
                                "example": {
                                    "name": "张三（更新）",
                                    "age": 29,
                                    "work_unit": "华为技术有限公司",
                                },
                            }
                        },
                    },
                    "responses": {
                        "200": {
                            "description": "更新成功",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/UserMutationResponse"}
                                }
                            },
                        },
                        "400": {
                            "description": "参数校验失败",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                        "404": {
                            "description": "用户不存在",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                        "500": {
                            "description": "服务器内部错误",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                    },
                },
                "delete": {
                    "operationId": "deleteUser",
                    "summary": "删除用户",
                    "tags": ["用户"],
                    "parameters": [
                        {
                            "name": "user_id",
                            "in": "path",
                            "required": True,
                            "description": "要删除的用户唯一标识",
                            "schema": {"type": "string", "pattern": "^[a-zA-Z0-9_-]+$"},
                        }
                    ],
                    "responses": {
                        "200": {
                            "description": "删除成功",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/SuccessMessageResponse"}
                                }
                            },
                        },
                        "404": {
                            "description": "用户不存在",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                        "500": {
                            "description": "服务器内部错误",
                            "content": {
                                "application/json": {
                                    "schema": {"$ref": "#/components/schemas/ErrorResponse"}
                                }
                            },
                        },
                    },
                },
            },
        },
        "components": {
            "schemas": {
                "User": {
                    "type": "object",
                    "properties": {
                        "id": {"type": "string", "description": "用户唯一标识"},
                        "name": {"type": "string", "description": "姓名"},
                        "age": {"type": "integer", "description": "年龄", "minimum": 1, "maximum": 150},
                        "work_unit": {"type": "string", "description": "工作单位"},
                        "created_at": {"type": "string", "description": "创建时间"},
                        "updated_at": {"type": "string", "description": "更新时间"},
                    },
                    "required": ["id", "name", "age", "work_unit"],
                },
                "UserCreateRequest": {
                    "type": "object",
                    "properties": {
                        "id": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 64,
                            "pattern": "^[a-zA-Z0-9_-]+$",
                            "description": "用户唯一标识",
                        },
                        "name": {"type": "string", "minLength": 1, "maxLength": 100, "description": "姓名"},
                        "age": {"type": "integer", "minimum": 1, "maximum": 150, "description": "年龄"},
                        "work_unit": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 200,
                            "description": "工作单位",
                        },
                    },
                    "required": ["id", "name", "age", "work_unit"],
                },
                "UserUpdateRequest": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string", "minLength": 1, "maxLength": 100, "description": "姓名"},
                        "age": {"type": "integer", "minimum": 1, "maximum": 150, "description": "年龄"},
                        "work_unit": {
                            "type": "string",
                            "minLength": 1,
                            "maxLength": 200,
                            "description": "工作单位",
                        },
                    },
                    "required": ["name", "age", "work_unit"],
                },
                "UserListResponse": {
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean", "example": True},
                        "data": {"type": "array", "items": {"$ref": "#/components/schemas/User"}},
                        "total": {"type": "integer", "description": "用户总数"},
                    },
                    "required": ["success", "data", "total"],
                },
                "UserDetailResponse": {
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean", "example": True},
                        "data": {"$ref": "#/components/schemas/User"},
                    },
                    "required": ["success", "data"],
                },
                "UserMutationResponse": {
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean", "example": True},
                        "message": {"type": "string"},
                        "data": {"$ref": "#/components/schemas/User"},
                    },
                    "required": ["success", "message", "data"],
                },
                "SuccessMessageResponse": {
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean", "example": True},
                        "message": {"type": "string"},
                    },
                    "required": ["success", "message"],
                },
                "ErrorResponse": {
                    "type": "object",
                    "properties": {
                        "success": {"type": "boolean", "example": False},
                        "message": {"type": "string"},
                    },
                    "required": ["success", "message"],
                },
            }
        },
    }
