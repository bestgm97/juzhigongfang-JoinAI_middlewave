"""测试所有中间件导入"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "joinai_middleware"))

try:
    print("测试所有中间件导入...\n")
    
    # Logger
    from middleware.logger import LoggerMiddleware, LogLevel, JSONFormatter, FileSink, ConsoleSink
    print("✓ Logger 中间件导入成功")
    
    # Skills
    from middleware.skills import SkillsMiddleware, SkillMetadata
    print("✓ Skills 中间件导入成功")
    
    # MCP
    from middleware.mcp import MCPToolsMiddleware, MCPToolInfo
    print("✓ MCP 中间件导入成功")
    
    # File Session
    from middleware.file_session import FileSessionMiddleware
    print("✓ File Session 中间件导入成功")
    
    # Preprocessing
    from middleware.preprocessing import PreprocessingMiddleware
    print("✓ Preprocessing 中间件导入成功")
    
    # State Field
    from middleware.state_field import StateFieldMiddleware
    print("✓ State Field 中间件导入成功")
    
    # SubAgent Tracker
    from middleware.subagent_tracker import SubAgentTrackerMiddleware
    print("✓ SubAgent Tracker 中间件导入成功")
    
    print("\n✅ 所有中间件导入成功！")
    
except Exception as e:
    print(f"\n❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
