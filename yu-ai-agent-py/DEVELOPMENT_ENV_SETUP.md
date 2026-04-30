# 开发环境配置指南

> 从零开始搭建 Yu-AI-Agent 开发环境的完整步骤

---

## 一、系统要求

### 1.1 操作系统

- **Windows:** Windows 10/11 (推荐 Windows 11)
- **Linux:** Ubuntu 20.04+ / CentOS 8+
- **macOS:** macOS 11+ (Intel/Apple Silicon)

### 1.2 硬件要求

| 组件 | 最低要求 | 推荐配置 |
|------|---------|---------|
| CPU | 4 核 | 8 核+ |
| 内存 | 8GB | 16GB+ |
| 硬盘 | 20GB 可用空间 | 50GB+ SSD |
| 网络 | 宽带连接 | 光纤 (访问 AI API) |

### 1.3 必需软件

```bash
# Python 版本要求
Python 3.9 - 3.11

# Node.js 版本要求
Node.js 18.x+

# 数据库
PostgreSQL 14+ (带 pgvector 扩展)
MySQL 8.0+

# 版本控制
Git 2.30+
```

---

## 二、开发环境搭建

### 2.1 安装 Python

#### Windows

```powershell
# 1. 下载 Python 3.11
# 访问 https://www.python.org/downloads/windows/

# 2. 安装时勾选 "Add Python to PATH"

# 3. 验证安装
python --version
pip --version
```

#### Linux (Ubuntu/Debian)

```bash
# 1. 安装依赖
sudo apt update
sudo apt install -y software-properties-common

# 2. 添加 deadsnakes PPA
sudo add-apt-repository ppa:deadsnakes/ppa

# 3. 安装 Python 3.11
sudo apt install -y python3.11 python3.11-venv python3.11-dev

# 4. 验证
python3.11 --version
```

#### macOS

```bash
# 使用 Homebrew 安装
brew install python@3.11

# 验证
python3.11 --version
```

---

### 2.2 安装 Node.js

#### Windows/macOS

```bash
# 访问 https://nodejs.org/ 下载 LTS 版本
# 运行安装程序
```

#### Linux

```bash
# 使用 NodeSource 仓库
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# 验证
node --version
npm --version
```

---

### 2.3 安装 PostgreSQL (带 pgvector)

#### Windows

```powershell
# 1. 下载 PostgreSQL 15
# 访问 https://www.postgresql.org/download/windows/

# 2. 安装时记住设置的密码

# 3. 安装 pgvector
# 下载预编译扩展：https://github.com/pgvector/pgvector-windows
# 解压到 PostgreSQL 安装目录

# 4. 验证
psql -U postgres
```

#### Linux (Ubuntu/Debian)

```bash
# 1. 添加 PostgreSQL 仓库
wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | sudo apt-key add -
sudo sh -c 'echo "deb http://apt.postgresql.org/pub/repos/apt/ $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list'

# 2. 安装 PostgreSQL 15 和 pgvector
sudo apt update
sudo apt install -y postgresql-15 postgresql-contrib-15

# 3. 安装 pgvector
sudo apt install -y postgresql-15-pgvector

# 4. 启动服务
sudo systemctl start postgresql
sudo systemctl enable postgresql

# 5. 验证
sudo -u postgres psql -c "SELECT version();"
```

#### macOS

```bash
# 使用 Homebrew 安装
brew install postgresql@15

# 安装 pgvector
brew install pgvector

# 启动服务
brew services start postgresql@15
```

---

### 2.4 安装 MySQL

#### Windows

```powershell
# 1. 下载 MySQL Installer
# 访问 https://dev.mysql.com/downloads/installer/

# 2. 运行安装程序，选择 Developer Default

# 3. 设置 root 密码

# 4. 验证
mysql --version
```

#### Linux

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install -y mysql-server

# 启动服务
sudo systemctl start mysql
sudo systemctl enable mysql

# 安全配置
sudo mysql_secure_installation
```

#### macOS

```bash
# 使用 Homebrew 安装
brew install mysql@8.0

# 启动服务
brew services start mysql
```

---

### 2.5 安装 Git

#### Windows

```powershell
# 下载并安装 Git for Windows
# 访问 https://git-scm.com/download/win
```

#### Linux

```bash
# Ubuntu/Debian
sudo apt install -y git

# CentOS/RHEL
sudo yum install -y git
```

#### macOS

```bash
# 使用 Homebrew 安装
brew install git
```

---

## 三、项目克隆与配置

### 3.1 克隆项目

```bash
# 1. 选择项目目录
cd /path/to/your/workspace

# 2. 克隆项目
git clone <repository-url> yu-ai-agent-py
cd yu-ai-agent-py

# 3. 查看项目结构
ls -la
```

### 3.2 配置环境变量

#### 3.2.1 创建 .env 文件

```bash
# 复制示例文件
cp .env.example .env
```

#### 3.2.2 编辑 .env 文件

```bash
# ===================== LLM 配置 =====================
# 阿里云 DashScope API Key (必需)
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

# 使用的模型 (可选，默认 qwen-plus)
LOVE_MODEL=qwen3.5-plus
HEALTH_MODEL=qwen3.5-plus-2026-02-15
RAG_MODEL=qwen3.5-397b-a17b

# ===================== 数据库配置 =====================
# PostgreSQL 配置 (RAG 知识库)
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=postgres
POSTGRES_USER=wgy
POSTGRES_PASSWORD=641942

# MySQL 配置 (用户系统)
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DB=yu_agent
MYSQL_USER=wgy
MYSQL_PASSWORD=your_mysql_password

# ===================== JWT 配置 =====================
# JWT 密钥 (生产环境请修改为随机字符串)
JWT_SECRET_KEY=your-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# ===================== MCP 配置 =====================
# 地图 API Key (可选)
MAP_API_KEY=your-map-api-key

# 图片搜索 API Key (可选)
IMAGE_SEARCH_API_KEY=your-image-search-api-key

# ===================== 其他配置 =====================
# 日志级别
LOG_LEVEL=INFO

# 是否启用调试模式
DEBUG=True

# 前端 API 基础 URL (开发环境)
VITE_API_BASE_URL=http://localhost:8122/api
```

---

## 四、后端环境配置

### 4.1 创建虚拟环境

```bash
# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# Windows (CMD)
python -m venv venv
venv\Scripts\activate.bat

# Linux/macOS
python3.11 -m venv venv
source venv/bin/activate
```

### 4.2 安装 Python 依赖

```bash
# 升级 pip
pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt

# 安装开发工具
pip install pytest pytest-cov black flake8 isort mypy

# 验证安装
python -c "import fastapi; print(f'FastAPI version: {fastapi.__version__}')"
```

### 4.3 初始化数据库

#### 4.3.1 PostgreSQL 初始化

```bash
# 1. 连接到 PostgreSQL
psql -U wgy -h localhost -d postgres

# 2. 创建扩展
CREATE EXTENSION IF NOT EXISTS vector;

# 3. 运行初始化脚本
\i app/rag/init_database.sql

# 4. 验证表创建
\dt
\q
```

#### 4.3.2 MySQL 初始化

```bash
# 1. 连接到 MySQL
mysql -u wgy -p

# 2. 创建数据库
CREATE DATABASE IF NOT EXISTS yu_agent CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# 3. 运行初始化脚本
USE yu_agent;
SOURCE app/db/init.sql;

# 4. 验证表创建
SHOW TABLES;
EXIT;
```

### 4.4 启动后端服务

```bash
# 开发模式（热重载）
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8122

# 生产模式
python -m uvicorn app.main:app --host 0.0.0.0 --port 8122 --workers 4

# 验证服务
# 访问 http://localhost:8122/health
# 访问 http://localhost:8122/docs (Swagger UI)
```

---

## 五、前端环境配置

### 5.1 安装依赖

```bash
cd frontend

# 安装 Node 模块
npm install

# 如果安装失败，尝试清理缓存
npm cache clean --force
npm install
```

### 5.2 配置开发服务器

#### 5.2.1 创建 .env.development

```bash
# frontend/.env.development
VITE_API_BASE_URL=http://localhost:8122/api
VITE_APP_TITLE=Yu-AI-Agent - 开发环境
```

#### 5.2.2 创建 .env.production

```bash
# frontend/.env.production
VITE_API_BASE_URL=/api
VITE_APP_TITLE=Yu-AI-Agent
```

### 5.3 启动前端开发服务器

```bash
# 开发模式
npm run dev

# 指定端口
npm run dev -- --port 3000

# 生产构建
npm run build

# 预览生产构建
npm run preview
```

### 5.4 访问前端

```
开发环境：http://localhost:5173
生产构建：需要配置 Nginx 或其他 Web 服务器
```

---

## 六、Docker 环境配置（可选）

### 6.1 安装 Docker

#### Windows/macOS

```bash
# 下载 Docker Desktop
# 访问 https://www.docker.com/products/docker-desktop
```

#### Linux

```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER

# 验证安装
docker --version
docker-compose --version
```

### 6.2 使用 Docker Compose 启动

```bash
# 进入 scripts 目录
cd scripts

# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 6.3 Docker 服务端口

| 服务 | 端口 | 说明 |
|------|------|------|
| FastAPI | 8122 | 后端 API 服务 |
| PostgreSQL | 5432 | RAG 数据库 |
| MySQL | 3306 | 用户数据库 |
| Frontend | 3000 | 前端服务（开发） |

---

## 七、开发工具配置

### 7.1 VS Code 配置

#### 7.1.1 安装推荐插件

```
Python (Microsoft)
Pylance
Python Debugger
Vue.volar
ESLint
Prettier
Docker
GitLens
```

#### 7.1.2 配置 settings.json

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/venv/Scripts/python.exe",
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "python.formatting.provider": "black",
  "editor.formatOnSave": true,
  "editor.codeActionsOnSave": {
    "source.organizeImports": true
  },
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter",
    "editor.tabSize": 4
  },
  "[vue]": {
    "editor.defaultFormatter": "esbenp.prettier-vscode",
    "editor.tabSize": 2
  }
}
```

### 7.2 PyCharm 配置

#### 7.2.1 配置 Python 解释器

```
File → Settings → Project → Python Interpreter
→ Add → Existing Environment
→ 选择 venv/Scripts/python.exe
```

#### 7.2.2 配置代码检查

```
File → Settings → Editor → Inspections
→ Python → 启用 Flake8、Black
```

---

## 八、测试环境配置

### 8.1 后端测试

```bash
# 运行所有测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_user_service.py -v

# 生成覆盖率报告
pytest tests/ --cov=app --cov-report=html

# 查看覆盖率报告
# 打开 htmlcov/index.html
```

### 8.2 前端测试

```bash
# 运行单元测试
npm run test:unit

# 运行 E2E 测试
npm run test:e2e

# 生成覆盖率报告
npm run test:coverage
```

---

## 九、常见问题排查

### 9.1 Python 环境问题

#### 问题 1：pip 安装包失败

```bash
# 使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 问题 2：虚拟环境激活失败

```bash
# Windows PowerShell 执行策略问题
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# 重新激活
venv\Scripts\Activate.ps1
```

### 9.2 数据库连接问题

#### 问题 1：PostgreSQL 连接失败

```bash
# 检查服务状态
# Windows: 服务管理器中查看
# Linux: sudo systemctl status postgresql

# 检查 pg_hba.conf
# 确保允许本地连接
# host all all 127.0.0.1/32 md5
```

#### 问题 2：pgvector 扩展未安装

```sql
-- 检查扩展
\dx

-- 安装扩展
CREATE EXTENSION vector;

-- 如果失败，检查 pgvector 是否正确安装
```

### 9.3 前端问题

#### 问题 1：npm install 失败

```bash
# 清理缓存
npm cache clean --force

# 删除 node_modules 和 package-lock.json
rm -rf node_modules package-lock.json
npm install

# 使用淘宝镜像
npm config set registry https://registry.npmmirror.com
npm install
```

#### 问题 2：跨域问题

```javascript
// frontend/vite.config.js
export default {
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8122',
        changeOrigin: true
      }
    }
  }
}
```

---

## 十、健康检查

### 10.1 后端健康检查

```bash
# 检查 API 健康
curl http://localhost:8122/health

# 预期响应
{"status": "healthy", "timestamp": "2026-03-13T10:00:00Z"}
```

### 10.2 前端健康检查

```
1. 访问 http://localhost:5173
2. 查看页面是否正常加载
3. 打开浏览器控制台，检查是否有错误
```

### 10.3 数据库连接检查

```bash
# PostgreSQL
psql -U wgy -h localhost -d postgres -c "SELECT version();"

# MySQL
mysql -u wgy -p -e "SELECT VERSION();"
```

---

## 十一、下一步

环境配置完成后，请参考以下文档开始开发：

1. **[DEVELOPMENT_PLAN.md](./DEVELOPMENT_PLAN.md)** - 开发规划与任务分解
2. **[README.md](./README.md)** - 项目说明书
3. **[app/rag/README_ALIYUN_IMPORT.md](./app/rag/README_ALIYUN_IMPORT.md)** - 阿里云向量知识库导入指南
4. **[docs/USER_AUTH_GUIDE.md](./docs/USER_AUTH_GUIDE.md)** - 用户认证指南

---

## 十二、快速参考

### 12.1 常用命令

```bash
# 后端
pip install -r requirements.txt
python -m uvicorn app.main:app --reload

# 前端
npm install
npm run dev

# 测试
pytest tests/ -v
npm run test:unit

# 数据库
psql -U wgy -h localhost -d postgres
mysql -u wgy -p
```

### 12.2 重要端口

| 服务 | 端口 | URL |
|------|------|-----|
| FastAPI | 8122 | http://localhost:8122 |
| FastAPI Docs | 8122 | http://localhost:8122/docs |
| Frontend | 5173 | http://localhost:5173 |
| PostgreSQL | 5432 | localhost:5432 |
| MySQL | 3306 | localhost:3306 |

### 12.3 重要文件

| 文件 | 说明 |
|------|------|
| `.env` | 环境变量配置 |
| `requirements.txt` | Python 依赖 |
| `frontend/package.json` | Node.js 依赖 |
| `app/main.py` | 后端入口 |
| `frontend/src/main.js` | 前端入口 |

---

**文档版本：** v1.0  
**创建时间：** 2026-03-13  
**最后更新：** 2026-03-13
