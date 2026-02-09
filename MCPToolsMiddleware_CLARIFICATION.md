# MCPToolsMiddleware 中间件澄清文档

## 🎯 核心功能与定位

**MCPToolsMiddleware** 是一个专门处理MCP（Model Context Protocol）工具集成的中间件，其核心价值在于：
- 自动发现和注册MCP服务器提供的工具
- 将工具信息智能注入到AI系统的提示词中
- 让AI能够识别并使用各种外部服务能力
- 提供统一的工具管理框架

## 🏗️ 实现架构

### 类结构定义
```python
class MCPToolsMiddleware(AgentMiddleware):
    state_schema = MCPToolsState  # 状态模式定义
    
    def __init__(
        self, 
        *, 
        config_path: Optional[Union[Path, str]] = None,  # MCP配置文件路径
        auto_inject: bool = True,                        # 是否自动注入提示词
        system_prompt_template: Optional[str] = None     # 自定义提示词模板
    )
```

### 状态管理模式
```python
class MCPToolsState(AgentState):
    mcp_tools: NotRequired[Annotated[list[MCPToolInfo], PrivateStateAttr]]  # 可用工具列表
    mcp_config_loaded: NotRequired[Annotated[bool, PrivateStateAttr]]       # 配置加载状态

class MCPToolsStateUpdate(TypedDict):
    mcp_tools: list[MCPToolInfo]    # 工具列表更新
    mcp_config_loaded: bool         # 加载状态更新
```

## 🔧 核心工作机制

### 1. 配置解析与工具发现
```python
# 核心配置解析器
class MCPConfigParser:
    def load_config(self) -> Dict[str, Any]:          # 加载配置文件
    def parse_servers(self, config_data) -> Dict:     # 解析服务器配置
    def generate_tool_listings(self) -> List:         # 生成工具列表

# 工具信息结构
@dataclass
class MCPToolInfo:
    server_name: str        # 服务器名称
    tool_name: str          # 工具名称
    description: str        # 工具描述
    prefix: str            # 工具前缀
```

### 2. 生命周期钩子实现
```python
# Agent启动时加载配置
def before_agent(self, state, runtime) -> MCPToolsStateUpdate | None:
    # 检查配置是否已加载 → 解析配置文件 → 生成工具列表 → 更新状态

# 模型调用前注入工具信息
def modify_request(self, request) -> ModelRequest:
    # 获取可用工具 → 格式化工具信息 → 注入系统提示词

# 包装调用确保功能生效
def wrap_model_call(self, request, handler) -> ModelResponse:
    # 调用modify_request → 执行原始handler
```

### 3. 提示词注入机制
```python
def _inject_tools_into_prompt(self, system_prompt: str, tools: list) -> str:
    # 格式化工具信息 → 应用提示词模板 → 合并到原提示词
    if self.auto_inject and tools:
        tools_section = self._format_tools_section(tools)
        mcp_section = self._system_prompt_template.format(mcp_tools_section=tools_section)
        return system_prompt + "\n\n" + mcp_section
    return system_prompt
```

## 📡 调用方式与接口

### 标准初始化方式
```python
from middleware.mcp import MCPToolsMiddleware
from pathlib import Path

# 基本用法
mcp_middleware = MCPToolsMiddleware(
    config_path=Path("config/mcp_server.json"),  # MCP配置文件路径
    auto_inject=True                             # 自动注入工具信息
)

# 使用便利函数
from middleware.mcp import create_mcp_middleware
mcp_middleware = create_mcp_middleware(
    config_path="config/mcp_server.json",
    auto_inject=True
)
```

### 项目中的实际集成
```python
# 在各个Agent中的配置（统一配置）
research_mcp_middleware = MCPToolsMiddleware(
    config_path=Path("config/mcp_server.json"),
    auto_inject=True
)

writer_mcp_middleware = MCPToolsMiddleware(
    config_path=Path("config/mcp_server.json"),
    auto_inject=True
)

planner_mcp_middleware = MCPToolsMiddleware(
    config_path=Path("config/mcp_server.json"),
    auto_inject=True
)

# 集成到Agent中
research_sub_agent = {
    "middleware": [
        research_logger_middleware,
        skills_middleware,
        research_mcp_middleware,  # MCP工具支持
        file_session_middleware,
        tool_retry_middleware
    ]
}

writer_sub_agent = {
    "middleware": [
        writer_logger_middleware,
        writer_skills_middleware,
        writer_mcp_middleware,    # MCP工具支持
        file_session_middleware,
        tool_retry_middleware
    ]
}
```

## 🔄 工作流程示例

### 配置文件结构（mcp_server.json）
```json
{
  "joinai-jina": {
    "command": "npx",
    "transport": "stdio",
    "args": ["-y", "mcp-remote", "http://joinai-mcp-server:7803/mcp", "--allow-http"],
    "description": "Jina搜索引擎服务"
  },
  "joinai-serper": {
    "command": "npx",
    "transport": "stdio",
    "args": ["-y", "mcp-remote", "http://joinai-mcp-server:7801/mcp", "--allow-http"],
    "description": "Serper搜索引擎服务"
  },
  "browser-use": {
    "command": "npx",
    "transport": "stdio",
    "args": ["-y", "mcp-remote", "https://api.browser-use.com/mcp", "--header", "X-Browser-Use-API-Key: xxxxx"],
    "description": "浏览器自动化服务"
  }
}
```

### 提示词注入效果
```python
# 系统提示词中自动添加以下内容：

## Available MCP Tools

**joinai-jina**:
  Description: Jina搜索引擎服务
  Status: Enabled
  Available tools:
  - jina_search: Jina search tool
  - jina_reader: Jina reader tool

**browser-use**:
  Description: 浏览器自动化服务
  Status: Enabled
  Available tools:
  - browser_navigate: Browser navigate tool
  - browser_click: Browser click tool
  - browser_type: Browser type tool
  - browser_screenshot: Browser screenshot tool

**Usage Guidelines:**
- These tools provide access to external services and capabilities
- Use appropriate tools based on task requirements
- Tool names follow the pattern: [server_prefix]_[action]
- Always check tool availability before use
```

## ⚙️ 配置参数详解

| 参数 | 类型 | 默认值 | 必需性 | 说明 |
|------|------|--------|--------|------|
| config_path | Path/str | None | ❌ 可选 | MCP配置文件路径，None时使用默认位置 |
| auto_inject | bool | True | ❌ 可选 | 是否自动将工具信息注入系统提示词 |
| system_prompt_template | str | None | ❌ 可选 | 自定义提示词模板 |

## 🔧 支持的MCP服务类型

### 搜索引擎服务
- **Jina Search**: `jina_search`, `jina_reader`
- **Serper**: `serper_search`
- **SerpAPI**: `serpapi_search`
- **百度搜索**: `baidu_search`
- **DuckDuckGo**: `ddg_search`

### 浏览器自动化
- **Browser-Use**: `browser_navigate`, `browser_click`, `browser_type`, `browser_screenshot`

### 工具识别机制
```python
# 基于服务器名称的工具模式识别
tool_patterns = {
    "jina": ["search", "reader"],
    "serper": ["search"],
    "serpapi": ["search"],
    "baidu": ["search"],
    "duckduckgo": ["search"],
    "browser": ["navigate", "click", "type", "screenshot"]
}
```

## 📊 性能与可靠性

### 配置加载优化
- **一次性加载**：配置只在首次调用时加载
- **缓存机制**：避免重复解析配置文件
- **错误容错**：配置加载失败不影响Agent正常运行

### 状态管理
```python
# 防止重复加载
if state.get("mcp_config_loaded", False):
    return None  # 已加载，无需重复处理
```

## 🔒 安全与错误处理

### 配置文件安全
```python
# 文件大小限制（1MB）
MAX_CONFIG_FILE_SIZE = 1024 * 1024

# JSON格式验证
try:
    config_data = json.load(f)
except json.JSONDecodeError as e:
    logger.error(f"Invalid JSON in MCP config file: {e}")
    raise
```

### 异常处理策略
```python
def before_agent(self, state, runtime):
    try:
        # 正常处理流程
        parser = self._load_configuration()
        return MCPToolsStateUpdate(...)
    except Exception as e:
        logger.error(f"MCP middleware failed to load configuration: {e}")
        # 返回空状态避免破坏Agent
        return MCPToolsStateUpdate(mcp_tools=[], mcp_config_loaded=True)
```

## 🛠️ 故障排除

### 常见问题及解决方案

1. **配置文件未找到**
   ```python
   # 检查默认路径
   possible_locations = [
       Path.cwd() / "mcp_server.json",
       Path(__file__).parent.parent.parent / "mcp_server.json",
       Path(__file__).parent.parent.parent.parent / "mcp_server.json",
   ]
   ```

2. **工具信息未注入**
   ```python
   # 检查auto_inject参数和工具列表
   if not self.auto_inject or not tools:
       return system_prompt  # 不注入
   ```

3. **JSON解析错误**
   ```python
   # 详细的错误信息帮助定位
   except json.JSONDecodeError as e:
       logger.error(f"Invalid JSON in MCP config file {self.config_path}: {e}")
       raise
   ```

## 📈 扩展性设计

### 可扩展功能方向
1. **动态工具发现**：运行时发现新工具
2. **工具权限控制**：细粒度的工具访问控制
3. **使用统计**：工具调用频率和效果分析
4. **版本管理**：工具版本兼容性管理

### 插件化架构
```python
# 支持自定义工具解析器
class CustomMCPConfigParser(MCPConfigParser):
    def generate_tool_listings(self):
        # 自定义工具生成逻辑
        pass
```

## 🔄 与项目其他组件的关系

### 与SkillsMiddleware协同
```python
# 共同增强Agent能力
middleware_stack = [
    SkillsMiddleware(...),      # 技能管理
    MCPToolsMiddleware(...),    # 外部工具
    FileSessionMiddleware(...)  # 文件处理
]
```

### 与LoggerMiddleware配合
```python
# 记录工具使用情况
logger_middleware = LoggerMiddleware(level=LogLevel.INFO)
mcp_middleware = MCPToolsMiddleware(config_path="mcp_server.json")

# 组合使用提供完整监控
```

---
*文档版本：1.0 | 最后更新：2026年2月*