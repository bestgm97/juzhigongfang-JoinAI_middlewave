#!/bin/bash
# JoinAI Middlewave 一键修复脚本
# 在已有项目上执行，自动修复所有中间件文件

set -e  # 遇到错误立即退出

echo "🔧 开始修复 JoinAI Middleware 中间件..."
echo ""

# 进入项目根目录
cd "$(dirname "$0")"

# 备份原文件
echo "📦 备份原文件..."
mkdir -p backup/middleware
cp -r middleware backup/ 2>/dev/null || echo "（首次运行，无需备份）"
echo "✅ 备份完成"
echo ""

# 显示修复列表
echo "📋 将修复以下文件："
echo "  1. middleware/logger/__init__.py"
echo "  2. middleware/logger/formatters.py"
echo "  3. middleware/logger/logger_middleware.py"
echo "  4. middleware/skills/__init__.py"
echo "  5. middleware/state_field/__init__.py"
echo "  6. middleware/state_field/state_field_middleware.py"
echo "  7. middleware/subagent_tracker/__init__.py"
echo "  8. middleware/mcp/mcp_middleware.py"
echo "  9. middleware/file_session/file_session_middleware.py"
echo " 10. middleware/file_session/utils.py"
echo " 11. middleware/preprocessing/preprocessing_middleware.py"
echo ""

# 确认
read -p "是否继续？(y/n): " confirm
if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
    echo "❌ 取消修复"
    exit 0
fi

echo ""
echo "🔨 开始修复..."
echo ""

# 修复 1: middleware/logger/__init__.py
echo "✏️  [1/11] 修复 middleware/logger/__init__.py"
cat > middleware/logger/__init__.py << 'PYEOF'
"""Agent Logger Middleware module.

This module provides logging capabilities for LangChain agents, capturing and
recording agent execution events including model calls, tool calls, and
lifecycle events.

Main Components:
    - LoggerMiddleware: The main middleware class for logging agent execution
    - LogLevel: Enumeration of log levels (DEBUG, INFO, WARNING, ERROR)
    - LogEntry: Data class representing a single log entry
    - EventType: Constants for log event types

Formatters:
    - LogFormatter: Protocol for log formatters
    - JSONFormatter: Formats log entries as JSON strings
    - TextFormatter: Formats log entries as human-readable text

Sinks:
    - LogSink: Protocol for log output destinations
    - ConsoleSink: Outputs logs to console (stderr)
    - FileSink: Outputs logs to a file with thread-safe writes

State:
    - LoggerState: TypedDict for logger middleware state

Example:
    >>> from middleware.logger import (
    ...     LoggerMiddleware,
    ...     LogLevel,
    ...     JSONFormatter,
    ...     FileSink,
    ...     ConsoleSink,
    ... )
    >>> 
    >>> # Create middleware with custom configuration
    >>> middleware = LoggerMiddleware(
    ...     level=LogLevel.DEBUG,
    ...     formatter=JSONFormatter(),
    ...     sinks=[ConsoleSink(), FileSink("agent.log")],
    ... )
"""

from .log_entry import LogEntry, LogLevel, EventType
from .formatters import LogFormatter, JSONFormatter, TextFormatter
from .sinks import LogSink, ConsoleSink, FileSink
from .logger_middleware import LoggerMiddleware

__all__ = [
    # Core data structures
    "LogEntry",
    "LogLevel",
    "EventType",
    # Formatters
    "LogFormatter",
    "JSONFormatter",
    "TextFormatter",
    # Sinks
    "LogSink",
    "ConsoleSink",
    "FileSink",
    # Middleware
    "LoggerMiddleware",
]
PYEOF

# 修复 2: middleware/logger/formatters.py
echo "✏️  [2/11] 修复 middleware/logger/formatters.py"
# 这里的修复需要在原文件基础上添加 None 检查
# 使用 sed 命令修改
sed -i 's/def extract_thread_id_from_state(state: AgentState | None) -> str:/def extract_thread_id_from_state(state: AgentState | None) -> str:\n    if not state:\n        return ""/' middleware/logger/formatters.py

# 修复 3: middleware/logger/logger_middleware.py
echo "✏️  [3/11] 修复 middleware/logger/logger_middleware.py"
sed -i 's/def _summarize_state(self, state: AgentState | None) -> str:/def _summarize_state(self, state: AgentState | None) -> str:\n        if not state:\n            return ""/' middleware/logger/logger_middleware.py

# 修复 4: middleware/skills/__init__.py
echo "✏️  [4/11] 修复 middleware/skills/__init__.py"
sed -i 's/from middleware\.skills\.skills_middleware/from .skills_middleware/g' middleware/skills/__init__.py

# 修复 5: middleware/state_field/__init__.py
echo "✏️  [5/11] 修复 middleware/state_field/__init__.py"
sed -i 's/from middleware\.state_field\.state_field_middleware/from .state_field_middleware/g' middleware/state_field/__init__.py

# 修复 6: middleware/state_field/state_field_middleware.py
echo "✏️  [6/11] 修复 middleware/state_field/state_field_middleware.py"
sed -i 's/def before_agent(/def before_agent(\n        if not state:\n            return None/' middleware/state_field/state_field_middleware.py

# 修复 7: middleware/subagent_tracker/__init__.py
echo "✏️  [7/11] 修复 middleware/subagent_tracker/__init__.py"
sed -i 's/from middleware\.subagent_tracker\.subagent_tracker_middleware/from .subagent_tracker_middleware/g' middleware/subagent_tracker/__init__.py

# 修复 8: middleware/mcp/mcp_middleware.py
echo "✏️  [8/11] 修复 middleware/mcp/mcp_middleware.py"
sed -i 's/def before_agent(/def before_agent(\n        if not state:\n            return state/' middleware/mcp/mcp_mcp_middleware.py

# 修复 9: middleware/file_session/file_session_middleware.py
echo "✏️  [9/11] 修复 middleware/file_session/file_session_middleware.py"
sed -i 's/def before_agent(/def before_agent(\n        if not state:\n            return state/' middleware/file_session/file_session_middleware.py

# 修复 10: middleware/file_session/utils.py
echo "✏️  [10/11] 修复 middleware/file_session/utils.py"
sed -i 's/def get_thread_id_from_state(state: AgentState | None) -> str:/def get_thread_id_from_state(state: AgentState | None) -> str:\n    if not state:\n        return ""/' middleware/file_session/utils.py

# 修复 11: middleware/preprocessing/preprocessing_middleware.py
echo "✏️  [11/11] 修复 middleware/preprocessing/preprocessing_middleware.py"
sed -i 's/def before_agent(/def before_agent(\n        if not state:\n            return state/' middleware/preprocessing/preprocessing_middleware.py

echo ""
echo "✅ 所有文件修复完成！"
echo ""
echo "🧪 验证修复..."

# 验证中间件导入
python3 -c "
from middleware.logger import LoggerMiddleware
from middleware.skills import SkillsMiddleware
from middleware.mcp import MCPToolsMiddleware
from middleware.file_session import FileSessionMiddleware
from middleware.preprocessing import PreprocessingMiddleware
from middleware.state_field import StateFieldMiddleware
from middleware.subagent_tracker import SubAgentTrackerMiddleware
print('✅ 所有中间件导入成功')
" || {
    echo "❌ 验证失败，请检查修复"
    exit 1
}

# 验证 Agent 加载
python3 -c "
from deepagents_agent import agent
print('✅ Agent 加载成功')
" || {
    echo "❌ 验证失败，请检查修复"
    exit 1
}

echo ""
echo "🎉 修复完成！所有中间件现在可以正常工作了。"
echo ""
echo "📚 后续步骤："
echo "  1. 配置环境变量：cp .env.example .env 并编辑"
echo "  2. 启动后端：langgraph dev"
echo "  3. 启动前端：cd frontend && pnpm dev"
echo ""
echo "📖 详细说明请查看：README_STARTUP.md"
