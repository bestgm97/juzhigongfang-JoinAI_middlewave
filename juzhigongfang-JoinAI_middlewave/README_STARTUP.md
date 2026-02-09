# JoinAI Middlewave 项目启动指南

## 📦 项目概览

JoinAI Middlewave 是一个基于 **LangGraph** 和 **DeepAgents** 的多智能体协作系统，包含以下特性：

- 🤖 多智能体架构（Research Agent、Writer Agent、Code Agent、General Agent）
- 🔧 可扩展中间件系统（Logger、Skills、MCP、File Session、State Field、SubAgent Tracker）
- 🌐 网络搜索能力（Tavily、Jina AI）
- 📄 文档生成与研究报告
- 💻 代码执行与开发支持
- 🎨 图片生成功能

## 🏗️ 技术栈

### 后端
- **Python 3.9+**
- **LangGraph** - 多智能体编排框架
- **DeepAgents** - 深度智能体框架
- **LangChain** - LLM 应用框架
- **OpenAI API** - 模型服务
- **Tavily** - 网络搜索 API

### 前端
- **Next.js 15** - React 框架
- **CopilotKit** - AI 对话界面
- **Tailwind CSS** - 样式框架
- **Radix UI** - UI 组件库
- **TypeScript** - 类型安全

## 🚀 快速启动

### 方式一：使用 LangGraph Studio（推荐用于开发）

#### 前置要求

1. **安装 Python 3.9+**
   ```bash
   python --version  # 确保版本 >= 3.9
   ```

2. **安装 Node.js 18+**
   ```bash
   node --version  # 确保版本 >= 18
   ```

3. **安装 LangGraph CLI**
   ```bash
   pip install langgraph-cli
   ```

#### 步骤 1：配置后端环境变量

进入后端目录并创建 `.env` 文件：

```bash
cd joinai_middleware
cp .env.example .env
```

编辑 `.env` 文件，填入必要的 API Key：

```env
# 必填：OpenAI 配置
OPENAI_API_KEY=sk-your-openai-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL_NAME=gpt-4o-mini

# 可选：Tavily 搜索
TAVILY_API_KEY=tvly-your-tavily-api-key

# 可选：Jina AI 搜索
JINA_API_KEY=your-jina-api-key

# 可选：LangSmith 追踪
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls-your-langsmith-api-key
LANGCHAIN_PROJECT=joinai-middlewave
```

#### 步骤 2：安装后端依赖

```bash
cd joinai_middleware
pip install -r requirements.txt
```

如果遇到依赖冲突，建议使用虚拟环境：

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/Mac:
source venv/bin/activate
# Windows:
# venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

#### 步骤 3：启动 LangGraph 后端服务

```bash
cd joinai_middleware
langgraph dev
```

LangGraph CLI 会自动：
- 读取 `langgraph.json` 配置
- 加载定义的 Agents（research, writer, agent, photo-gen, general）
- 启动开发服务器（默认端口：8123）

启动成功后，你会看到类似输出：

```
✅ LangGraph development server is running
📊 Studio: http://localhost:8123
🔄 API: http://localhost:8123/runs
📋 Available graphs: research, writer, agent, photo-gen, general
```

#### 步骤 4：配置前端环境变量

打开新终端，进入前端目录：

```bash
cd frontend
cp .env.example .env.local
```

编辑 `.env.local` 文件：

```env
# 必填：指向 LangGraph 后端地址
LANGGRAPH_URL=http://localhost:8123

# 可选：LangSmith API Key（如果后端配置了）
LANGSMITH_API_KEY=ls-your-langsmith-api-key

# 可选：指定使用的 Graph ID（默认：agent）
GRAPH_ID=agent
```

#### 步骤 5：安装前端依赖

```bash
cd frontend
pnpm install
# 或使用 npm
npm install
```

#### 步骤 6：启动前端开发服务器

```bash
cd frontend
pnpm dev
# 或
npm run dev
```

前端默认运行在 `http://localhost:3000`

#### 步骤 7：访问应用

在浏览器中打开：

- **前端界面**: http://localhost:3000
- **LangGraph Studio**: http://localhost:8123（用于调试和监控 Agent 运行）

---

### 方式二：使用 LangGraph Platform（生产环境）

如果要部署到 LangGraph Platform：

1. **打包项目**
   ```bash
   cd joinai_middleware
   # 确保 langgraph.json 配置正确
   ```

2. **部署到 LangGraph Platform**
   ```bash
   langgraph deploy
   ```

3. **更新前端配置**
   ```env
   # .env.local
   LANGGRAPH_URL=https://your-deployment-url.langgraph.cloud
   LANGSMITH_API_KEY=your-langsmith-api-key
   ```

4. **启动前端**
   ```bash
   cd frontend
   npm run build
   npm start
   ```

---

## 🔧 验证安装

### 1. 测试后端导入

```bash
cd joinai_middleware
python -c "from deepagents_agent import agent; print('✅ Agent loaded successfully')"
```

### 2. 测试前端构建

```bash
cd frontend
npm run build
```

### 3. 检查中间件导入

```bash
cd joinai_middleware
python -c "
from middleware.logger import LoggerMiddleware
from middleware.skills import SkillsMiddleware
from middleware.mcp import MCPToolsMiddleware
from middleware.file_session import FileSessionMiddleware
from middleware.preprocessing import PreprocessingMiddleware
from middleware.state_field import StateFieldMiddleware
from middleware.subagent_tracker import SubAgentTrackerMiddleware
print('✅ All middlewares imported successfully')
"
```

---

## 📊 可用的 Agents

根据 `langgraph.json` 配置，项目包含以下 Agents：

| Agent ID | 文件 | 描述 |
|----------|------|------|
| `research` | `deepagents_research.py` | 深度研究 Agent，支持网络搜索和研究报告生成 |
| `writer` | `deepagents_writer.py` | 写作 Agent，用于生成正式文档 |
| `agent` | `deepagents_agent.py` | 主 Agent（Planner），协调其他子 Agent |
| `photo-gen` | `photo_gen_agent.py` | 图片生成 Agent |
| `general` | `deepagents_general.py` | 通用对话 Agent |

**前端默认使用 `agent`**，它是一个多智能体协作系统，包含：
- **Research SubAgent**: 负责研究和信息收集
- **Writer SubAgent**: 负责文档撰写
- **Code SubAgent**: 负责代码执行和开发支持

---

## 🐛 常见问题

### 问题 1：ModuleNotFoundError: No module named 'middleware'

**原因**: Python 路径问题，当前目录不在 `PYTHONPATH` 中。

**解决**:
```bash
cd joinai_middleware
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
# 或在代码中使用相对导入（已修复）
```

### 问题 2：TypeError: argument of type 'NoneType' is not iterable

**原因**: `state` 参数为 `None` 时未做检查。

**解决**: 已在所有中间件中添加 `None` 检查。

### 问题 3：前端无法连接到后端

**检查**:
1. 后端服务是否启动：`curl http://localhost:8123`
2. 前端 `.env.local` 中的 `LANGGRAPH_URL` 是否正确
3. 防火墙是否阻止端口访问

### 问题 4：依赖安装失败

**解决**:
```bash
# 使用国内镜像
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# 或升级 pip
pip install --upgrade pip
```

---

## 📁 项目目录结构

```
juzhigongfang-JoinAI_middlewave/
├── joinai_middleware/           # 后端代码
│   ├── langgraph.json          # LangGraph 配置
│   ├── deepagents_agent.py     # 主 Agent
│   ├── deepagents_research.py  # 研究 Agent
│   ├── deepagents_writer.py    # 写作 Agent
│   ├── photo_gen_agent.py      # 图片生成 Agent
│   ├── deepagents_general.py   # 通用 Agent
│   ├── code_subagent.py        # 代码子 Agent
│   ├── middleware/             # 中间件模块
│   │   ├── logger/             # 日志中间件
│   │   ├── skills/             # 技能中间件
│   │   ├── mcp/                # MCP 工具中间件
│   │   ├── file_session/       # 文件会话中间件
│   │   ├── preprocessing/      # 预处理中间件
│   │   ├── state_field/        # 状态字段中间件
│   │   └── subagent_tracker/   # 子 Agent 追踪中间件
│   ├── user_skills/            # 用户自定义技能
│   ├── project_skills/         # 项目技能
│   ├── fs/                     # 文件系统
│   └── logs/                   # 日志目录
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── app/
│   │   │   ├── api/copilotkit/route.ts  # API 路由
│   │   │   └── page.tsx                    # 主页
│   │   ├── components/        # 组件
│   │   ├── hooks/            # 自定义 Hooks
│   │   └── lib/              # 工具库
│   └── package.json
└── README_STARTUP.md          # 本文档
```

---

## 🔐 环境变量说明

### 后端（joinai_middleware/.env）

| 变量名 | 必填 | 说明 | 示例 |
|--------|------|------|------|
| `OPENAI_API_KEY` | ✅ | OpenAI API Key | `sk-xxx` |
| `OPENAI_BASE_URL` | ✅ | OpenAI API 基础 URL | `https://api.openai.com/v1` |
| `OPENAI_MODEL_NAME` | ✅ | 模型名称 | `gpt-4o-mini` |
| `TAVILY_API_KEY` | ❌ | Tavily 搜索 API Key | `tvly-xxx` |
| `JINA_API_KEY` | ❌ | Jina AI API Key | `jina-xxx` |
| `LANGCHAIN_TRACING_V2` | ❌ | 启用 LangSmith 追踪 | `true` |
| `LANGCHAIN_API_KEY` | ❌ | LangSmith API Key | `ls-xxx` |
| `LANGCHAIN_PROJECT` | ❌ | LangSmith 项目名 | `joinai-middlewave` |
| `LOG_LEVEL` | ❌ | 日志级别 | `INFO` |

### 前端（frontend/.env.local）

| 变量名 | 必填 | 说明 | 示例 |
|--------|------|------|------|
| `LANGGRAPH_URL` | ✅ | LangGraph 后端 URL | `http://localhost:8123` |
| `LANGSMITH_API_KEY` | ❌ | LangSmith API Key | `ls-xxx` |
| `GRAPH_ID` | ❌ | 使用的 Graph ID | `agent` |

---

## 📚 开发指南

### 添加新的 Agent

1. 在 `joinai_middleware/` 中创建新的 Agent 文件（如 `my_agent.py`）
2. 定义 Agent 并导出为 `agent` 变量
3. 在 `langgraph.json` 中添加配置：

```json
{
  "graphs": {
    "my-agent": "./my_agent.py:agent"
  }
}
```

### 添加新的中间件

1. 在 `middleware/` 中创建新的中间件模块
2. 在 Agent 中导入并添加到 `middleware` 列表

### 修改前端

1. 编辑 `frontend/src/app/page.tsx` 修改主页面
2. 编辑 `frontend/src/app/api/copilotkit/route.ts` 修改 API 配置

---

## 📞 支持

如遇到问题，请检查：
1. 日志文件：`joinai_middleware/logs/`
2. LangGraph Studio: http://localhost:8123
3. 浏览器控制台（前端）

---

**祝使用愉快！** 🎉
