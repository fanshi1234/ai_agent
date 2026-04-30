# 测试计划与集成方案

> Yu-AI-Agent 项目全面测试策略与联调计划

---

## 一、测试策略概览

### 1.1 测试层级

```
┌─────────────────────────────────────┐
│         E2E 测试 (5%)                │  用户完整流程
├─────────────────────────────────────┤
│         集成测试 (15%)               │  模块间交互
├─────────────────────────────────────┤
│         单元测试 (60%)               │  函数/方法级别
├─────────────────────────────────────┤
│         烟雾测试 (20%)               │  基本功能验证
└─────────────────────────────────────┘
```

### 1.2 测试类型

| 类型 | 目标 | 工具 | 覆盖率目标 |
|------|------|------|-----------|
| 单元测试 | 验证单个函数/方法 | pytest, Jest | 60%+ |
| 集成测试 | 验证模块间交互 | pytest, Supertest | 40%+ |
| E2E 测试 | 验证完整用户流程 | Playwright | 核心流程 100% |
| 性能测试 | 验证系统性能 | locust, ab | 响应时间<500ms |
| 安全测试 | 发现安全漏洞 | OWASP ZAP | 无高危漏洞 |

---

## 二、单元测试

### 2.1 后端单元测试

#### 2.1.1 用户服务测试

**文件:** `tests/unit/test_user_service.py`

```python
import pytest
from app.service.user_service import UserService
from app.db.models.user import User

@pytest.fixture
def test_db():
    """测试数据库会话"""
    # 创建测试数据库
    engine = create_engine("mysql+pymysql://wgy:641942@localhost/yu_agent_test")
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # 创建表
    Base.metadata.create_all(engine)
    
    yield session
    
    # 清理
    session.close()
    Base.metadata.drop_all(engine)

def test_create_user(test_db):
    """测试创建用户"""
    user_service = UserService(test_db)
    
    user = user_service.create_user(
        username="testuser",
        password="password123",
        email="test@example.com"
    )
    
    assert user.username == "testuser"
    assert user.email == "test@example.com"
    assert user.id is not None
    assert user.password != "password123"  # 应该已加密

def test_authenticate_user(test_db):
    """测试用户认证"""
    user_service = UserService(test_db)
    
    # 创建用户
    user_service.create_user(
        username="testuser",
        password="password123"
    )
    
    # 验证认证
    authenticated_user = user_service.authenticate_user(
        "testuser",
        "password123"
    )
    
    assert authenticated_user is not None
    assert authenticated_user.username == "testuser"
    
    # 错误密码
    wrong_auth = user_service.authenticate_user(
        "testuser",
        "wrongpassword"
    )
    
    assert wrong_auth is None

def test_delete_user(test_db):
    """测试删除用户"""
    user_service = UserService(test_db)
    
    # 创建用户
    user = user_service.create_user(
        username="testuser",
        password="password123"
    )
    
    # 删除用户
    user_service.delete_user(user.id)
    
    # 验证已删除
    deleted_user = user_service.get_user_by_id(user.id)
    assert deleted_user is None
```

#### 2.1.2 RAG 服务测试

**文件:** `tests/unit/test_rag_service.py`

```python
import pytest
from app.rag.database import RAGDatabase
from app.rag.service import RAGService

@pytest.fixture
def rag_db():
    """RAG 数据库会话"""
    db = RAGDatabase()
    db.init_db()
    yield db

@pytest.fixture
def rag_service(rag_db):
    """RAG 服务实例"""
    return RAGService(rag_db.get_session())

def test_create_knowledge_base(rag_service):
    """测试创建知识库"""
    kb = rag_service.create_knowledge_base(
        username="wgy",
        name="测试知识库",
        description="用于测试"
    )
    
    assert kb.name == "测试知识库"
    assert kb.username == "wgy"
    assert kb.id is not None

def test_upload_document(rag_service, tmp_path):
    """测试上传文档"""
    # 创建测试文件
    test_file = tmp_path / "test.pdf"
    test_file.write_text("测试内容")
    
    # 创建知识库
    kb = rag_service.create_knowledge_base(
        username="wgy",
        name="测试知识库"
    )
    
    # 上传文档
    doc = rag_service.upload_document(
        kb_id=kb.id,
        file_path=str(test_file)
    )
    
    assert doc.filename == "test.pdf"
    assert doc.status == "uploaded"

def test_vector_search(rag_service):
    """测试向量检索"""
    # 假设有已索引的文档
    results = rag_service.query(
        kb_id=1,
        query="健康饮食",
        top_k=5
    )
    
    assert len(results) <= 5
    assert all('content' in r for r in results)
    assert all('score' in r for r in results)
```

#### 2.1.3 AI 应用测试

**文件:** `tests/unit/test_ai_app.py`

```python
import pytest
from unittest.mock import Mock, patch
from app.app.health_app import HealthApp

@pytest.fixture
def mock_chat_client():
    """模拟聊天客户端"""
    client = Mock()
    client.invoke.return_value = Mock(content="这是 AI 回答")
    return client

def test_health_app_chat(mock_chat_client):
    """测试健康大师对话"""
    with patch('app.app.health_app.ChatClient', return_value=mock_chat_client):
        health_app = HealthApp()
        
        response = health_app.do_chat(
            message="如何保持健康？",
            chat_id="test123"
        )
        
        assert response is not None
        assert 'message' in response
        mock_chat_client.invoke.assert_called_once()

def test_health_app_sse(mock_chat_client):
    """测试 SSE 流式对话"""
    with patch('app.app.health_app.ChatClient', return_value=mock_chat_client):
        health_app = HealthApp()
        
        chunks = []
        for chunk in health_app.do_chat_sse(
            message="如何保持健康？",
            chat_id="test123"
        ):
            chunks.append(chunk)
        
        assert len(chunks) > 0
```

### 2.2 前端单元测试

#### 2.2.1 组件测试

**文件:** `tests/unit/components/Auth.test.js`

```javascript
import { mount } from '@vue/test-utils'
import { describe, it, expect, vi } from 'vitest'
import Auth from '@/views/Auth.vue'
import { createRouter, createWebHistory } from 'vue-router'

describe('Auth.vue', () => {
  const createWrapper = () => {
    const router = createRouter({
      history: createWebHistory(),
      routes: [{ path: '/', component: { template: '<div/>' } }]
    })
    
    return mount(Auth, {
      global: {
        plugins: [router]
      }
    })
  }

  it('应该能正确渲染登录表单', () => {
    const wrapper = createWrapper()
    
    expect(wrapper.find('input[type="text"]').exists()).toBe(true)
    expect(wrapper.find('input[type="password"]').exists()).toBe(true)
    expect(wrapper.find('button[type="submit"]').exists()).toBe(true)
  })

  it('应该能切换登录/注册模式', async () => {
    const wrapper = createWrapper()
    
    // 默认是登录模式
    expect(wrapper.text()).toContain('登录')
    
    // 切换到注册模式
    await wrapper.find('.switch-to-register').trigger('click')
    expect(wrapper.text()).toContain('注册')
  })

  it('应该能正确处理登录成功', async () => {
    const wrapper = createWrapper()
    
    // Mock API 调用
    const mockLogin = vi.fn().mockResolvedValue({
      data: { access_token: 'token123' }
    })
    wrapper.vm.$api.login = mockLogin
    
    // 填写表单
    await wrapper.find('input[type="text"]').setValue('wgy')
    await wrapper.find('input[type="password"]').setValue('123456')
    await wrapper.find('form').trigger('submit.prevent')
    
    // 验证
    expect(mockLogin).toHaveBeenCalledWith({
      username: 'wgy',
      password: '123456'
    })
  })

  it('应该能处理密码验证错误', () => {
    const wrapper = createWrapper()
    
    wrapper.vm.registerForm.password = '123456'
    wrapper.vm.registerForm.confirmPassword = '654321'
    
    expect(wrapper.vm.validatePasswordConfirm()).toBe(false)
  })
})
```

#### 2.2.2 API 模块测试

**文件:** `tests/unit/api/index.test.js`

```javascript
import { describe, it, expect, vi, beforeEach } from 'vitest'
import axios from 'axios'
import api from '@/api/index'

vi.mock('axios')

describe('API Module', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('chatWithLoveApp 应该正确调用 API', async () => {
    const mockResponse = { data: { code: 200, data: { message: '回答' } } }
    axios.get.mockResolvedValue(mockResponse)
    
    const result = await api.chatWithLoveApp('你好', 'chat123')
    
    expect(axios.get).toHaveBeenCalledWith(
      '/ai/love_app/chat/sync',
      expect.objectContaining({
        params: {
          message: '你好',
          chat_id: 'chat123'
        }
      })
    )
    expect(result).toEqual(mockResponse.data)
  })

  it('connectSSE 应该正确创建 EventSource', () => {
    const mockEventSource = {
      addEventListener: vi.fn(),
      close: vi.fn()
    }
    global.EventSource = vi.fn().mockImplementation(() => mockEventSource)
    
    const { close } = api.connectSSE('/test', {
      onChunk: vi.fn(),
      onEnd: vi.fn()
    })
    
    expect(EventSource).toHaveBeenCalled()
    expect(mockEventSource.addEventListener).toHaveBeenCalledWith('chunk', expect.any(Function))
    
    close()
    expect(mockEventSource.close).toHaveBeenCalled()
  })
})
```

---

## 三、集成测试

### 3.1 后端集成测试

#### 3.1.1 用户认证流程测试

**文件:** `tests/integration/test_user_auth.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_full_auth_flow():
    """测试完整的认证流程"""
    
    # 1. 注册
    register_response = client.post('/api/user/register', json={
        'username': 'testuser',
        'password': 'password123',
        'email': 'test@example.com'
    })
    
    assert register_response.status_code == 200
    assert register_response.json()['code'] == 200
    
    # 2. 登录
    login_response = client.post('/api/user/login', json={
        'username': 'testuser',
        'password': 'password123'
    })
    
    assert login_response.status_code == 200
    token = login_response.json()['data']['access_token']
    assert token is not None
    
    # 3. 获取用户信息
    headers = {'Authorization': f'Bearer {token}'}
    me_response = client.get('/api/user/me', headers=headers)
    
    assert me_response.status_code == 200
    assert me_response.json()['data']['username'] == 'testuser'
    
    # 4. 修改密码
    change_response = client.post('/api/user/change-password', headers=headers, json={
        'username': 'testuser',
        'old_password': 'password123',
        'new_password': 'newpassword456'
    })
    
    assert change_response.status_code == 200
    
    # 5. 用新密码登录
    new_login_response = client.post('/api/user/login', json={
        'username': 'testuser',
        'password': 'newpassword456'
    })
    
    assert new_login_response.status_code == 200

def test_knowledge_base_crud():
    """测试知识库完整 CRUD 操作"""
    
    # 登录
    login_response = client.post('/api/user/login', json={
        'username': 'wgy',
        'password': '123456'
    })
    token = login_response.json()['data']['access_token']
    headers = {'Authorization': f'Bearer {token}'}
    
    # 创建知识库
    create_response = client.post('/api/rag/knowledge-bases', headers=headers, json={
        'name': '集成测试知识库',
        'description': '用于集成测试'
    })
    assert create_response.status_code == 200
    kb_id = create_response.json()['data']['id']
    
    # 获取列表
    list_response = client.get('/api/rag/knowledge-bases', headers=headers)
    assert list_response.status_code == 200
    assert any(kb['id'] == kb_id for kb in list_response.json()['data']['items'])
    
    # 更新
    update_response = client.put(
        f'/api/rag/knowledge-bases/{kb_id}',
        headers=headers,
        json={'description': '更新后的描述'}
    )
    assert update_response.status_code == 200
    
    # 删除
    delete_response = client.delete(
        f'/api/rag/knowledge-bases/{kb_id}',
        headers=headers
    )
    assert delete_response.status_code == 200
```

### 3.2 前后端集成测试

#### 3.2.1 E2E 测试

**文件:** `tests/e2e/test_user_flow.py`

```python
from playwright.sync_api import sync_playwright, expect

def test_full_user_flow():
    """测试完整用户流程"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        
        # 1. 访问首页
        page.goto('http://localhost:5173')
        expect(page).to_have_title('Yu-AI-Agent')
        
        # 2. 用户注册
        page.click('text=登录/注册')
        page.click('text=注册')
        page.fill('input[placeholder="用户名"]', 'testuser')
        page.fill('input[placeholder="密码"]', 'password123')
        page.fill('input[placeholder="确认密码"]', 'password123')
        page.fill('input[placeholder="邮箱"]', 'test@example.com')
        page.click('button[type="submit"]')
        
        # 3. 验证注册成功
        expect(page.locator('.el-message--success')).to_be_visible()
        
        # 4. 登录
        page.fill('input[placeholder="用户名"]', 'testuser')
        page.fill('input[placeholder="密码"]', 'password123')
        page.click('button[type="submit"]')
        
        # 5. 验证登录成功
        expect(page.locator('.user-info')).to_contain_text('testuser')
        
        # 6. 访问健康大师
        page.click('text=AI 健康大师')
        expect(page).to_have_url('http://localhost:5173/health-master')
        
        # 7. 发送消息
        page.fill('.chat-input textarea', '如何保持健康？')
        page.click('.send-button')
        
        # 8. 验证收到回复
        expect(page.locator('.chat-message.ai')).to_be_visible(timeout=10000)
        
        browser.close()
```

---

## 四、性能测试

### 4.1 API 性能测试

**文件:** `tests/performance/test_api_performance.py`

```python
from locust import HttpUser, task, between

class APIUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        """登录获取 token"""
        response = self.client.post('/api/user/login', json={
            'username': 'wgy',
            'password': '123456'
        })
        self.token = response.json()['data']['access_token']
        self.headers = {'Authorization': f'Bearer {self.token}'}
    
    @task(3)
    def chat_with_ai(self):
        """AI 对话接口"""
        self.client.get(
            '/api/ai/health_app/chat/sync',
            params={'message': '测试消息', 'chat_id': 'perf_test'},
            headers=self.headers
        )
    
    @task(2)
    def get_knowledge_bases(self):
        """获取知识库列表"""
        self.client.get('/api/rag/knowledge-bases', headers=self.headers)
    
    @task(1)
    def query_knowledge_base(self):
        """检索知识库"""
        self.client.post(
            '/api/rag/knowledge-bases/1/query',
            json={'query': '测试查询', 'top_k': 5},
            headers=self.headers
        )
```

**运行命令:**

```bash
# 启动 Locust
locust -f tests/performance/test_api_performance.py --host=http://localhost:8122

# 访问 http://localhost:8089 查看报告
```

### 4.2 性能指标要求

| 接口 | P50 | P95 | P99 | 错误率 |
|------|-----|-----|-----|--------|
| 用户登录 | <200ms | <500ms | <1000ms | <0.1% |
| AI 对话 | <500ms | <1500ms | <3000ms | <1% |
| 知识库检索 | <300ms | <800ms | <1500ms | <0.5% |
| 向量检索 | <200ms | <500ms | <1000ms | <0.1% |

---

## 五、联调计划

### 5.1 联调时间节点

#### 第一轮联调：Week 1 Day 5

**主题:** RAG 知识库管理功能

**参与方:**
- 后端开发
- 前端开发
- 测试工程师

**测试内容:**
1. 知识库 CRUD 操作
2. 文档上传与解析
3. 向量检索功能
4. 错误处理

**验收标准:**
- [ ] 可以创建/更新/删除知识库
- [ ] 可以上传 PDF/TXT 文档
- [ ] 文档正确切分并生成向量
- [ ] 检索返回相关结果
- [ ] 前端界面正常交互

---

#### 第二轮联调：Week 2 Day 5

**主题:** YuManus 智能体功能

**参与方:**
- 后端开发
- 测试工程师

**测试内容:**
1. DashScope 集成
2. 工具调用机制
3. 多步任务执行
4. 错误恢复

**验收标准:**
- [ ] YuManus 可以调用 AI 模型
- [ ] 可以执行工具调用
- [ ] 可以完成简单任务
- [ ] 错误处理正确

---

#### 第三轮联调：Week 3 Day 5

**主题:** 完整用户流程

**参与方:**
- 全员参与

**测试内容:**
1. 用户注册登录
2. 知识库管理
3. AI 对话
4. 配置管理

**验收标准:**
- [ ] 用户可以完成所有核心操作
- [ ] 前后端数据一致
- [ ] 用户体验流畅
- [ ] 无严重 Bug

---

#### 第四轮联调：Week 4 Day 5

**主题:** 验收测试

**参与方:**
- 全员参与 + 产品经理

**测试内容:**
1. 全功能测试
2. 性能测试
3. 安全测试
4. 兼容性测试

**验收标准:**
- [ ] 所有功能正常
- [ ] 性能指标达标
- [ ] 无高危安全漏洞
- [ ] 主流浏览器兼容

---

## 六、测试报告模板

### 6.1 单元测试报告

```markdown
# 单元测试报告

## 测试概览
- 测试文件数：15
- 测试用例数：87
- 执行时间：12.5s

## 覆盖率统计
| 模块 | 行覆盖率 | 分支覆盖率 |
|------|---------|-----------|
| service/ | 75% | 68% |
| controller/ | 82% | 71% |
| agent/ | 65% | 58% |
| 总计 | 74% | 66% |

## 失败用例
### test_user_service.py::test_delete_user
- 错误信息：AssertionError
- 原因：测试数据未清理
- 解决方案：添加 fixture 清理逻辑

## 改进建议
1. 增加 agent 模块测试
2. 提高分支覆盖率
3. 添加边界条件测试
```

### 6.2 集成测试报告

```markdown
# 集成测试报告

## 测试概览
- 测试场景：12
- 通过：10
- 失败：2
- 阻塞：0

## 失败场景
### 知识库文档上传
- 步骤：上传大文件 (>10MB)
- 错误：TimeoutError
- 优先级：P1
- 负责人：后端开发

### SSE 对话中断
- 步骤：长对话 (>5 分钟)
- 错误：ConnectionResetError
- 优先级：P2
- 负责人：后端开发

## 性能统计
- 平均响应时间：350ms
- P95 响应时间：890ms
- 成功率：98.5%

## 上线建议
- [ ] 修复文档上传超时问题
- [ ] 优化 SSE 连接稳定性
- [ ] 增加错误重试机制
```

---

## 七、持续集成

### 7.1 GitHub Actions 配置

**文件:** `.github/workflows/ci.yml`

```yaml
name: CI/CD Pipeline

on:
  push:
    branches: [ main, develop ]
  pull_request:
    branches: [ main ]

jobs:
  backend-test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: pgvector/pgvector:pg15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432
      
      mysql:
        image: mysql:8.0
        env:
          MYSQL_ROOT_PASSWORD: root
          MYSQL_DATABASE: yu_agent_test
        options: >-
          --health-cmd "mysqladmin ping"
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 3306:3306
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        pytest tests/ --cov=app --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v3
      with:
        file: ./coverage.xml

  frontend-test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install dependencies
      run: |
        cd frontend
        npm ci
    
    - name: Run tests
      run: |
        cd frontend
        npm run test:unit -- --coverage
    
    - name: Build
      run: |
        cd frontend
        npm run build

  e2e-test:
    runs-on: ubuntu-latest
    needs: [backend-test, frontend-test]
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Run E2E tests
      run: |
        pip install playwright
        playwright install chromium
        pytest tests/e2e/ --video=on-first-retry
```

---

## 八、测试检查清单

### 8.1 发布前检查清单

#### 后端检查项
- [ ] 所有单元测试通过
- [ ] 所有集成测试通过
- [ ] 代码覆盖率 > 60%
- [ ] 无严重安全漏洞
- [ ] API 文档已更新
- [ ] 数据库迁移脚本已准备
- [ ] 环境变量配置完整
- [ ] 日志配置正确
- [ ] 错误处理完善
- [ ] 性能指标达标

#### 前端检查项
- [ ] 所有组件测试通过
- [ ] E2E 测试通过
- [ ] 无控制台错误
- [ ] 响应式设计正常
- [ ] 浏览器兼容性良好
- [ ] 构建产物大小合理
- [ ] 静态资源已优化
- [ ] 路由守卫正确
- [ ] 状态管理正常
- [ ] 用户体验流畅

#### 运维检查项
- [ ] 服务器配置完成
- [ ] 数据库备份策略
- [ ] 监控告警配置
- [ ] 日志收集系统
- [ ] 负载均衡配置
- [ ] SSL 证书配置
- [ ] CDN 配置
- [ ] 回滚方案准备
- [ ] 应急预案制定

---

## 九、总结

### 9.1 测试策略要点

1. **测试金字塔:** 大量单元测试 + 适量集成测试 + 少量 E2E 测试
2. **自动化优先:** CI/CD 流水线自动执行测试
3. **快速反馈:** 测试执行时间 < 10 分钟
4. **质量门禁:** 覆盖率不达标禁止合并

### 9.2 关键成功因素

- **早期介入:** 测试从开发阶段就开始
- **持续执行:** 每次提交都触发测试
- **快速修复:** 测试失败立即处理
- **持续改进:** 定期回顾测试策略

---

**文档版本:** v1.0  
**创建时间:** 2026-03-13  
**最后更新:** 2026-03-13
