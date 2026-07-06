-- 用户管理数据库建表脚本
-- 数据库: SQLite

CREATE TABLE IF NOT EXISTS users (
    id          TEXT PRIMARY KEY,           -- 用户唯一标识
    name        TEXT NOT NULL,              -- 姓名
    age         INTEGER NOT NULL CHECK (age >= 1 AND age <= 150),  -- 年龄
    work_unit   TEXT NOT NULL,              -- 工作单位
    created_at  TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),  -- 创建时间
    updated_at  TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))   -- 更新时间
);

-- 创建索引以加速按姓名查询
CREATE INDEX IF NOT EXISTS idx_users_name ON users(name);
