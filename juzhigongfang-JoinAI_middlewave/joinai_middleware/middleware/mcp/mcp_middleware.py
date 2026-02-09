"""MCP Tools Middleware for Agent.

This middleware automatically discovers and registers MCP tools from configuration files,
making them available to agents through system prompt injection and context enhancement.

优化说明：
1. 改进了配置加载机制，支持更多默认路径
2. 优化了工具信息格式化和注入逻辑
3. 增强了错误处理和日志记录
4. 支持异步操作
"""

import logging
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, TypedDict, Optional, Union
try:
    from typing import NotRequired
except ImportError:
    from typing_extensions import NotRequired

from langchain.agents.middleware.types import (
    AgentMiddleware,
    AgentState,
    ModelRequest,
    ModelResponse,
    PrivateStateAttr,
)
from collections.abc import Awaitable, Callable

if TYPE_CHECKING:
    from deepagents.backends.protocol import BACKEND_TYPES, BackendProtocol

from .mcp_parser import MCPConfigParser, MCPToolInfo

logger = logging.getLogger(__name__)


class MCPToolsState(AgentState):
    """State extension for MCP tools middleware."""
    
    mcp_tools: NotRequired[Annotated[list[MCPToolInfo], PrivateStateAttr]]
    """List of available MCP tools."""
    
    mcp_config_loaded: NotRequired[Annotated[bool, PrivateStateAttr]]
    """Flag indicating whether MCP configuration has been loaded."""


class MCPToolsStateUpdate(TypedDict):
    """State update for MCP tools middleware."""
    
    mcp_tools: list[MCPToolInfo]
    """List of MCP tools to register."""
    
    mcp_config_loaded: bool
    """Configuration loaded status."""


class MCPToolsMiddleware(AgentMiddleware):
    """Middleware for automatic MCP tool discovery and registration.
    
    This middleware:
    1. Parses MCP server configuration files
    2. Discovers available tools from configured servers
    3. Injects tool information into system prompts
    4. Maintains tool registry in agent state
    
    Example usage:
        ```python
        from middleware.mcp import MCPToolsMiddleware
        
        middleware = MCPToolsMiddleware(
            config_path=Path("mcp_server.json"),
            auto_inject=True
        )
        ```
    """
    
    state_schema = MCPToolsState
    
    def __init__(
        self, 
        *, 
        config_path: Optional[Union[Path, str]] = None,
        auto_inject: bool = True,
        system_prompt_template: Optional[str] = None
    ) -> None:
        """Initialize the MCP tools middleware.
        
        Args:
            config_path: Path to MCP configuration file. If None, uses default locations.
            auto_inject: Whether to automatically inject tool info into system prompts.
            system_prompt_template: Custom template for tool listing in system prompt.
        """
        self.config_path = Path(config_path) if config_path else None
        self.auto_inject = auto_inject
        self.parser: MCPConfigParser | None = None
        self._system_prompt_template = system_prompt_template or self._default_system_prompt()
        
    def _default_system_prompt(self) -> str:
        """Get default system prompt template for MCP tools."""
        return """
## Available MCP Tools

The following external tools are available through MCP servers:

{mcp_tools_section}

**Usage Guidelines:**
- These tools provide access to external services and capabilities
- Use appropriate tools based on task requirements
- Tool names follow the pattern: [server_prefix]_[action]
- Always check tool availability before use
"""

    def _load_configuration(self) -> MCPConfigParser:
        """Load and parse MCP configuration.
        
        Returns:
            Initialized MCPConfigParser
            
        Raises:
            Exception: If configuration loading fails
        """
        try:
            self.parser = MCPConfigParser(self.config_path)
            config_data = self.parser.load_config()
            self.parser.parse_servers(config_data)
            self.parser.generate_tool_listings()
            logger.info(f"Successfully loaded MCP configuration with {len(self.parser.tools)} tools")
            return self.parser
        except Exception as e:
            logger.error(f"Failed to load MCP configuration: {e}")
            raise
    
    def _format_tools_section(self, tools: list[MCPToolInfo]) -> str:
        """Format tools information for system prompt.
        
        优化说明：
        - 改进了工具信息的格式化，使其更清晰易读
        - 只显示enabled的工具
        - 添加了工具描述和服务器描述
        - 使用更友好的格式
        
        Args:
            tools: List of available tools
            
        Returns:
            Formatted string for system prompt
        """
        if not tools:
            return "(No MCP tools available)"
            
        # 只显示启用的工具
        enabled_tools = [t for t in tools if t.enabled]
        if not enabled_tools:
            return "(No enabled MCP tools available)"
        
        # 按服务器分组
        tools_by_server = {}
        for tool in enabled_tools:
            if tool.server_name not in tools_by_server:
                tools_by_server[tool.server_name] = []
            tools_by_server[tool.server_name].append(tool)
        
        lines = []
        for server_name, server_tools in tools_by_server.items():
            # 获取服务器信息
            server = self.parser.servers.get(server_name) if self.parser else None
            
            lines.append(f"**{server_name}**:")
            if server and server.description:
                lines.append(f"  Description: {server.description}")
            lines.append("  Status: Enabled")
            lines.append("  Available tools:")
            
            # 显示工具列表
            for tool in server_tools:
                tool_line = f"  - `{tool.tool_name}`"
                if tool.description:
                    tool_line += f": {tool.description}"
                lines.append(tool_line)
            lines.append("")
            
        return "\n".join(lines)
    
    def _inject_tools_into_prompt(self, system_prompt: str, tools: list[MCPToolInfo]) -> str:
        """Inject MCP tools information into system prompt.
        
        Args:
            system_prompt: Original system prompt
            tools: List of available tools
            
        Returns:
            Modified system prompt with tools information
        """
        if not self.auto_inject or not tools:
            return system_prompt
            
        tools_section = self._format_tools_section(tools)
        mcp_section = self._system_prompt_template.format(mcp_tools_section=tools_section)
        
        if system_prompt:
            return system_prompt + "\n\n" + mcp_section
        else:
            return mcp_section
    
    def modify_request(self, request: ModelRequest) -> ModelRequest:
        """Modify model request to include MCP tools information.
        
        Args:
            request: Original model request
            
        Returns:
            Modified model request with tools information in system prompt
        """
        # Get tools from state
        tools = request.state.get("mcp_tools", [])
        
        # Inject tools into system prompt
        modified_prompt = self._inject_tools_into_prompt(
            request.system_prompt or "", 
            tools
        )
        
        return request.override(system_prompt=modified_prompt)
    
    def before_agent(
        self, 
        state: MCPToolsState, 
        runtime, 
        config
    ) -> MCPToolsStateUpdate | None:
        """Load MCP configuration and tools before agent execution.
        
        Args:
            state: Current agent state
            runtime: Runtime context
            config: Configuration
            
        Returns:
            State update with MCP tools information, or None if already loaded
        """
        # Skip if already loaded
        if state.get("mcp_config_loaded", False):
            return None
            
        try:
            # Load configuration
            parser = self._load_configuration()
            
            # Prepare state update
            state_update = MCPToolsStateUpdate(
                mcp_tools=parser.tools,
                mcp_config_loaded=True
            )
            
            logger.info(f"MCP middleware loaded {len(parser.tools)} tools from {len(parser.servers)} servers")
            return state_update
            
        except Exception as e:
            logger.error(f"MCP middleware failed to load configuration: {e}")
            # Return empty state to avoid breaking the agent
            return MCPToolsStateUpdate(
                mcp_tools=[],
                mcp_config_loaded=True  # Mark as attempted
            )
    
    async def abefore_agent(
        self, 
        state: MCPToolsState, 
        runtime, 
        config
    ) -> MCPToolsStateUpdate | None:
        """Async version of before_agent.
        
        Args:
            state: Current agent state
            runtime: Runtime context
            config: Configuration
            
        Returns:
            State update with MCP tools information
        """
        return self.before_agent(state, runtime, config)
    
    def wrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], ModelResponse],
    ) -> ModelResponse:
        """Wrap model calls to inject MCP tools information.
        
        Args:
            request: Model request
            handler: Request handler
            
        Returns:
            Model response
        """
        modified_request = self.modify_request(request)
        return handler(modified_request)
    
    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]],
    ) -> ModelResponse:
        """Async version of wrap_model_call.
        
        Args:
            request: Model request
            handler: Async request handler
            
        Returns:
            Model response
        """
        modified_request = self.modify_request(request)
        return await handler(modified_request)


# Convenience functions
def create_mcp_middleware(
    config_path: Path | str | None = None,
    auto_inject: bool = True
) -> MCPToolsMiddleware:
    """Create MCP tools middleware with default settings.
    
    Args:
        config_path: Path to MCP configuration file
        auto_inject: Whether to auto-inject tools into prompts
        
    Returns:
        Configured MCPToolsMiddleware instance
    """
    return MCPToolsMiddleware(
        config_path=config_path,
        auto_inject=auto_inject
    )


def get_mcp_system_prompt_addition(
    config_path: Path | str | None = None
) -> str:
    """Get MCP tools system prompt addition.
    
    Args:
        config_path: Path to MCP configuration file
        
    Returns:
        Formatted system prompt section
    """
    try:
        parser = MCPConfigParser(config_path)
        config_data = parser.load_config()
        parser.parse_servers(config_data)
        parser.generate_tool_listings()
        return parser.get_system_prompt_addition()
    except Exception as e:
        logger.warning(f"Failed to get MCP system prompt addition: {e}")
        return ""


__all__ = [
    "MCPToolsMiddleware",
    "MCPToolsState",
    "MCPToolsStateUpdate",
    "MCPToolInfo",
    "create_mcp_middleware",
    "get_mcp_system_prompt_addition"
]