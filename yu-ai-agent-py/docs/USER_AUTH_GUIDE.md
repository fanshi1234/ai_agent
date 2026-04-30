# MySQL 用户管理功能使用指南

## 功能概述

本项目新增了基于 MySQL 的用户管理系统，包含以下功能：
- 用户注册
- 用户登录（JWT Token 认证）
- 用户信息管理
- 账户删除

## 数据库配置

### 1. 创建数据库

在 MySQL 中创建数据库 `wgy`：

```sql
CREATE DATABASE wgy DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. 配置环境变量

在项目根目录的 `.env` 文件中添加以下配置：

```env
# 数据库配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=wgy
DB_PASSWORD=641942
DB_NAME=wgy
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

主要新增的依赖：
- `sqlalchemy==2.0.23` - ORM 框架
- `PyMySQL==1.1.0` - MySQL 驱动
- `cryptography==41.0.7` - 加密库
- `pyjwt[crypto]==2.8.0` - JWT 认证

### 4. 初始化数据库

运行初始化脚本创建数据表：

```bash
cd e:\yu-ai-agent\yu-ai-agent-py
python scripts\init_db.py
```

成功后会看到日志：
```
开始初始化数据库...
数据库初始化完成！
已创建的表：users
```

## API 接口说明

所有用户相关的 API 接口都在 `/api/user` 路径下。

### 1. 用户注册

**接口**: `POST /api/user/register`

**请求体**:
```json
{
  "username": "testuser",
  "password": "123456",
  "email": "test@example.com",
  "phone": "13800138000"
}
```

**响应**:
```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "phone": "13800138000",
  "is_active": true,
  "created_at": "2026-03-10T15:00:00"
}
```

### 2. 用户登录

**接口**: `POST /api/user/login`

**请求体**:
```json
{
  "username": "testuser",
  "password": "123456"
}
```

**响应**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "username": "testuser"
}
```

### 3. 删除账户

**接口**: `DELETE /api/user/delete`

**请求体**:
```json
{
  "username": "testuser",
  "password": "123456"
}
```

**响应**:
```json
{
  "message": "账户 'testuser' 已删除"
}
```

### 4. 获取当前用户信息

**接口**: `GET /api/user/me`

**请求头**:
```
Authorization: Bearer <access_token>
```

**响应**:
```json
{
  "id": 1,
  "username": "testuser",
  "email": "test@example.com",
  "phone": "13800138000",
  "is_active": true,
  "created_at": "2026-03-10T15:00:00"
}
```

## 前端使用

### 1. 访问登录页面

在浏览器中打开：`http://localhost:8123/auth`

或者点击首页右上角的"登录/注册"按钮。

### 2. 用户注册

1. 切换到"注册"标签
2. 填写用户名和密码（必填）
3. 可选填写邮箱和手机号
4. 点击"注册"按钮
5. 注册成功后会自动切换到登录界面

### 3. 用户登录

1. 在"登录"标签输入用户名和密码
2. 点击"登录"按钮
3. 登录成功后会显示用户名和"退出"按钮

### 4. 删除账户

1. 登录后点击"删除账户"按钮
2. 在弹出的确认框中输入密码
3. 点击"确认删除"
4. 删除成功后会自动退出登录

## 安全说明

### 密码加密

- 使用 SHA-256 哈希算法加密密码
- 密码不会以明文形式存储在数据库中

### JWT Token

- 登录后获得 JWT Token
- Token 有效期为 7 天
- Token 存储在浏览器的 localStorage 中
- 敏感操作需要验证 Token

### 注意事项

⚠️ **生产环境配置建议**：

1. 修改 JWT_SECRET_KEY 为强随机字符串
2. 使用 bcrypt 或 argon2 替代 SHA-256 加密密码
3. 配置 HTTPS
4. 限制 CORS 允许的域名
5. 添加密码强度验证
6. 实现登录失败次数限制
7. 添加邮箱验证功能

## 数据库表结构

### users 表

| 字段名 | 类型 | 说明 | 约束 |
|--------|------|------|------|
| id | INTEGER | 用户 ID | 主键，自增 |
| username | VARCHAR(50) | 用户名 | 唯一，非空 |
| password | VARCHAR(255) | 密码（加密） | 非空 |
| email | VARCHAR(100) | 邮箱 | 可选 |
| phone | VARCHAR(20) | 手机号 | 可选 |
| is_active | BOOLEAN | 是否激活 | 默认 true |
| created_at | DATETIME | 创建时间 | 自动生成 |
| updated_at | DATETIME | 更新时间 | 自动更新 |

## 常见问题

### 1. 数据库连接失败

**问题**: 无法连接到 MySQL 数据库

**解决方案**:
- 检查 MySQL 服务是否启动
- 检查 `.env` 文件中的数据库配置是否正确
- 检查防火墙设置
- 确认数据库 `wgy` 已创建

### 2. 表创建失败

**问题**: 运行初始化脚本时报错

**解决方案**:
- 确认已安装所有依赖
- 检查数据库用户权限
- 查看日志文件获取详细错误信息

### 3. Token 失效

**问题**: 登录后提示 Token 无效

**解决方案**:
- Token 有效期为 7 天，过期需要重新登录
- 清除浏览器缓存后重新登录
- 检查系统时间是否正确

### 4. 用户名已存在

**问题**: 注册时提示用户名已存在

**解决方案**:
- 更换其他用户名
- 用户名区分大小写

## 技术栈

- **后端**:
  - FastAPI - Web 框架
  - SQLAlchemy - ORM 框架
  - PyMySQL - MySQL 驱动
  - PyJWT - JWT 认证
  - Hashlib - 密码加密

- **前端**:
  - Vue 3 - 前端框架
  - Element Plus - UI 组件库
  - Axios - HTTP 请求库

## 下一步计划

- [ ] 添加邮箱验证功能
- [ ] 实现密码重置功能
- [ ] 添加用户头像上传
- [ ] 实现用户角色权限管理
- [ ] 添加登录日志记录
- [ ] 实现双因素认证（2FA）
- [ ] 优化密码加密算法（使用 bcrypt）
