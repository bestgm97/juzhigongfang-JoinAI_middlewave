"""MCP Server Configuration Parser and Tool Registry.

This module provides utilities for parsing MCP server configuration files
and registering the available tools in the agent context.

优化说明：
1. 改进配置文件查找逻辑，支持更多默认路径
2. 增强工具信息解析，支持从配置中提取description
3. 优化工具列表生成逻辑，提供更智能的工具命名
4. 增加配置验证和错误处理
"""

import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class MCPServerConfig:
    """Configuration for a single MCP server."""
    name: str
    command: str
    transport: str
    args: List[str]
    enabled: bool = True
    description: Optional[str] = None


@dataclass
class MCPToolInfo:
    """Information about an available MCP tool.
    
    优化说明：
    - 增加了enabled字段，支持工具级别的开关
    - 增加了server_description字段，记录服务器描述
    """
    server_name: str
    tool_name: str
    description: Optional[str] = None
    prefix: Optional[str] = None
    enabled: bool = True
    server_description: Optional[str] = None


class MCPConfigParser:
    """Parser for MCP server configuration files."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize the parser with optional config file path.
        
        Args:
            config_path: Path to the MCP configuration file. 
                        If None, looks for default locations.
        """
        self.config_path = config_path or self._find_default_config_path()
        self.servers: Dict[str, MCPServerConfig] = {}
        self.tools: List[MCPToolInfo] = []
        
    def _find_default_config_path(self) -> Path:
        """Find the default MCP configuration file path.
        
        优化说明：
        - 增加了更多默认路径查找位置
        - 支持从环境变量获取配置路径
        - 提供更详细的日志信息
        
        Looks for mcp_server.json in the following locations (in order):
        1. Environment variable MCP_CONFIG_PATH
        2. Current directory
        3. joinai_middleware/config directory
        4. Project root
        5. User home directory
        
        Returns:
            Path to the configuration file
            
        Raises:
            FileNotFoundError: If no configuration file is found
        """
        import os
        
        # 1. 检查环境变量
        env_config = os.environ.get("MCP_CONFIG_PATH")
        if env_config:
            env_path = Path(env_config)
            if env_path.exists():
                logger.info(f"Found MCP config from environment variable: {env_path}")
                return env_path
        
        # 2. 当前目录
        possible_locations = [
            Path.cwd() / "mcp_server.json",
            Path.cwd() / "config" / "mcp_server.json",
            Path(__file__).parent.parent.parent / "config" / "mcp_server.json",  # joinai_middleware/config/
            Path(__file__).parent.parent.parent.parent / "config" / "mcp_server.json",  # project root/config/
            Path(__file__).parent.parent.parent.parent / "mcp_server.json",  # project root/
            Path.home() / ".config" / "joinai" / "mcp_server.json",  # user home config
        ]
        
        for path in possible_locations:
            if path.exists():
                logger.info(f"Found MCP config at: {path}")
                return path
        
        # 如果没找到，返回默认路径（会在后续创建）
        default_path = Path(__file__).parent.parent.parent / "config" / "mcp_server.json"
        logger.warning(f"MCP config not found, will use default path: {default_path}")
        return default_path
    
    def load_config(self) -> Dict[str, Any]:
        """Load and parse the MCP configuration file.
        
        Returns:
            Dictionary containing the raw configuration data
            
        Raises:
            FileNotFoundError: If config file doesn't exist
            json.JSONDecodeError: If config file is invalid JSON
        """
        if not self.config_path.exists():
            raise FileNotFoundError(f"MCP configuration file not found: {self.config_path}")
            
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
            logger.info(f"Loaded MCP configuration from {self.config_path}")
            return config_data
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in MCP config file {self.config_path}: {e}")
            raise
    
    def parse_servers(self, config_data: Dict[str, Any]) -> Dict[str, MCPServerConfig]:
        """Parse server configurations from loaded data.
        
        Args:
            config_data: Raw configuration dictionary
            
        Returns:
            Dictionary mapping server names to MCPServerConfig objects
        """
        servers = {}
        
        for server_name, server_config in config_data.items():
            try:
                server = MCPServerConfig(
                    name=server_name,
                    command=server_config.get("command", ""),
                    transport=server_config.get("transport", "stdio"),
                    args=server_config.get("args", []),
                    enabled=server_config.get("enabled", True),
                    description=server_config.get("description")
                )
                servers[server_name] = server
                logger.debug(f"Parsed server config: {server_name}")
            except Exception as e:
                logger.warning(f"Failed to parse server {server_name}: {e}")
                continue
                
        self.servers = servers
        return servers
    
    def get_enabled_servers(self) -> Dict[str, MCPServerConfig]:
        """Get only the enabled servers.
        
        Returns:
            Dictionary of enabled server configurations
        """
        return {name: server for name, server in self.servers.items() if server.enabled}
    
    def generate_tool_listings(self) -> List[MCPToolInfo]:
        """Generate tool listings based on server configurations.
        
        优化说明：
        - 改进了工具命名逻辑，更智能地识别服务器类型
        - 从配置中提取description信息
        - 增加了更多常见的服务器类型和工具模式
        
        This creates placeholder tool information that can be enhanced
        with actual tool discovery mechanisms.
        
        Returns:
            List of MCPToolInfo objects
        """
        tools = []
        
        # 常见工具模式映射（服务器名称关键词 -> 工具列表）
        tool_patterns = {
            "jina": ["search", "reader"],
            "serper": ["search"],
            "serpapi": ["search"],
            "baidu": ["search"],
            "duckduckgo": ["search"],
            "ddg": ["search"],
            "browser": ["navigate", "click", "type", "screenshot", "scroll"],
            "browser-use": ["navigate", "click", "type", "screenshot", "scroll"],
            "filesystem": ["read", "write", "list", "delete"],
            "github": ["read", "write", "search"],
            "git": ["status", "commit", "push"],
            "postgres": ["query", "execute"],
            "mysql": ["query", "execute"],
            "sqlite": ["query", "execute"],
            "slack": ["send", "read", "list"],
            "email": ["send", "read", "list"],
        }
        
        # 前缀映射
        prefixes = {
            "jina": "jina_",
            "serper": "serper_",
            "serpapi": "serpapi_",
            "baidu": "baidu_",
            "duckduckgo": "ddg_",
            "browser": "browser_",
            "browser-use": "browser_",
            "filesystem": "fs_",
            "github": "github_",
            "git": "git_",
            "postgres": "pg_",
            "mysql": "mysql_",
            "sqlite": "sqlite_",
            "slack": "slack_",
            "email": "email_",
        }
        
        for server_name, server in self.servers.items():
            if not server.enabled:
                logger.debug(f"Skipping disabled server: {server_name}")
                continue
                
            # 智能识别服务器类型
            server_type = None
            server_lower = server_name.lower()
            
            # 优先匹配完整名称
            for pattern in tool_patterns.keys():
                if pattern == server_lower or server_lower.startswith(pattern + "-") or server_lower.endswith("-" + pattern):
                    server_type = pattern
                    break
            
            # 如果没有匹配到，尝试部分匹配
            if not server_type:
                for pattern in tool_patterns.keys():
                    if pattern in server_lower:
                        server_type = pattern
                        break
            
            if server_type:
                # 根据服务器类型生成工具
                prefix = prefixes.get(server_type, f"{server_type}_")
                tool_names = tool_patterns[server_type]
                
                for tool_name in tool_names:
                    full_tool_name = f"{prefix}{tool_name}"
                    # 生成描述
                    tool_desc = f"{server_type.title()} {tool_name} tool"
                    if server.description:
                        tool_desc += f" from {server.description}"
                    
                    tools.append(MCPToolInfo(
                        server_name=server_name,
                        tool_name=full_tool_name,
                        description=tool_desc,
                        prefix=prefix,
                        enabled=True,
                        server_description=server.description
                    ))
                
                logger.debug(f"Generated {len(tool_names)} tools for {server_name} (type: {server_type})")
            else:
                # 生成通用工具
                server_prefix = server_name.replace("-", "_").lower()
                tools.append(MCPToolInfo(
                    server_name=server_name,
                    tool_name=f"{server_prefix}_tool",
                    description=f"Tool from {server_name} server" + (f": {server.description}" if server.description else ""),
                    prefix=f"{server_prefix}_",
                    enabled=True,
                    server_description=server.description
                ))
                logger.debug(f"Generated generic tool for {server_name}")
        
        self.tools = tools
        logger.info(f"Total generated {len(tools)} MCP tools from {len(self.servers)} servers")
        return tools
    
    def get_system_prompt_addition(self) -> str:
        """Generate system prompt addition for available MCP tools.
        
        Returns:
            Formatted string to add to system prompt
        """
        if not self.tools:
            return ""
            
        prompt_lines = [
            "## Available MCP Tools",
            "",
            "The following external tools are available through MCP servers:",
            ""
        ]
        
        # Group tools by server
        tools_by_server = {}
        for tool in self.tools:
            if tool.server_name not in tools_by_server:
                tools_by_server[tool.server_name] = []
            tools_by_server[tool.server_name].append(tool)
        
        for server_name, tools in tools_by_server.items():
            server = self.servers.get(server_name)
            if server and server.enabled:
                prompt_lines.append(f"**{server_name}**:")
                if server.description:
                    prompt_lines.append(f"  Description: {server.description}")
                prompt_lines.append("  Available tools:")
                for tool in tools:
                    prompt_lines.append(f"  - {tool.tool_name}" + 
                                     (f": {tool.description}" if tool.description else ""))
                prompt_lines.append("")
        
        prompt_lines.extend([
            "**Usage Guidelines:**",
            "- These tools provide access to external services and capabilities",
            "- Use appropriate tools based on the task requirements",
            "- Tool names follow the pattern: [server_prefix]_[action]",
            ""
        ])
        
        return "\n".join(prompt_lines)


# Convenience functions
def load_and_parse_mcp_config(config_path: Optional[Path] = None) -> MCPConfigParser:
    """Load and parse MCP configuration.
    
    Args:
        config_path: Optional path to configuration file
        
    Returns:
        Initialized MCPConfigParser with loaded configuration
    """
    parser = MCPConfigParser(config_path)
    config_data = parser.load_config()
    parser.parse_servers(config_data)
    parser.generate_tool_listings()
    return parser


def get_mcp_tools_for_prompt(config_path: Optional[Path] = None) -> str:
    """Get MCP tools information formatted for system prompt.
    
    Args:
        config_path: Optional path to configuration file
        
    Returns:
        Formatted string for system prompt
    """
    try:
        parser = load_and_parse_mcp_config(config_path)
        return parser.get_system_prompt_addition()
    except Exception as e:
        logger.warning(f"Failed to load MCP tools for prompt: {e}")
        return ""