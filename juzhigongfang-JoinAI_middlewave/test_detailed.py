"""详细错误定位测试

尝试创建完整的中间件栈，找出具体的NoneType错误
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "joinai_middleware"))

print("=" * 60)
print("详细错误定位测试")
print("=" * 60)

try:
    # 1. 设置环境变量
    print("\n1. 设置环境变量...")
    os.environ["OPENAI_API_KEY"] = "test_key"
    os.environ["OPENAI_BASE_URL"] = "http://localhost:8000"
    os.environ["OPENAI_MODEL_NAME"] = "gpt-4"
    print("   ✓ 环境变量设置完成")
    
    # 2. 逐个导入中间件
    print("\n2. 逐个导入中间件...")
    
    print("   - 导入 Logger...")
    from joinai_middleware.middleware.logger import LoggerMiddleware, LogLevel
    print("     ✓ Logger 导入成功")
    
    print("   - 导入 Skills...")
    from joinai_middleware.middleware.skills import SkillsMiddleware
    print("     ✓ Skills 导入成功")
    
    print("   - 导入 MCP...")
    from joinai_middleware.middleware.mcp import MCPToolsMiddleware
    print("     ✓ MCP 导入成功")
    
    print("   - 导入 FileSession...")
    from joinai_middleware.middleware.file_session import FileSessionMiddleware
    print("     ✓ FileSession 导入成功")
    
    print("   - 导入 Preprocessing...")
    from joinai_middleware.middleware.preprocessing import PreprocessingMiddleware
    print("     ✓ Preprocessing 导入成功")
    
    print("   - 导入 StateField...")
    from joinai_middleware.middleware.state_field import StateFieldMiddleware
    print("     ✓ StateField 导入成功")
    
    print("   - 导入 SubAgentTracker...")
    from joinai_middleware.middleware.subagent_tracker import SubAgentTrackerMiddleware
    print("     ✓ SubAgentTracker 导入成功")
    
    # 3. 创建必要的目录
    print("\n3. 创建必要的目录...")
    CURRENT_DIR = project_root / "joinai_middleware"
    FS_ROOT = CURRENT_DIR / "fs"
    CACHE_DIR = project_root / ".cache"
    LOGS_DIR = CURRENT_DIR / "logs"
    USER_SKILLS_DIR = CURRENT_DIR / "user_skills"
    PROJECT_SKILLS_DIR = CURRENT_DIR / "project_skills"
    
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    FS_ROOT.mkdir(parents=True, exist_ok=True)
    print("   ✓ 目录创建完成")
    
    # 4. 导入并创建后端
    print("\n4. 创建后端...")
    from deepagents.backends import FilesystemBackend, CompositeBackend
    
    _default_filesystem_backend = FilesystemBackend()
    _fs_filesystem_backend = FilesystemBackend(root_dir=str(FS_ROOT), virtual_mode=True)
    
    def make_backend(runtime):
        return CompositeBackend(
            default=_default_filesystem_backend,
            routes={
                "/fs/": _fs_filesystem_backend,
            }
        )
    print("   ✓ 后端创建成功")
    
    # 5. 逐个创建中间件实例
    print("\n5. 逐个创建中间件实例...")
    
    try:
        print("   - 创建 PreprocessingMiddleware...")
        preprocessing_middleware = PreprocessingMiddleware(cache_dir=CACHE_DIR)
        print("     ✓ PreprocessingMiddleware 创建成功")
    except Exception as e:
        print(f"     ✗ PreprocessingMiddleware 创建失败: {e}")
        raise
    
    try:
        print("   - 创建 SkillsMiddleware...")
        skills_middleware = SkillsMiddleware(
            backend=make_backend,
            sources=[str(USER_SKILLS_DIR), str(PROJECT_SKILLS_DIR)],
        )
        print("     ✓ SkillsMiddleware 创建成功")
    except Exception as e:
        print(f"     ✗ SkillsMiddleware 创建失败: {e}")
        raise
    
    try:
        print("   - 创建 FileSessionMiddleware...")
        file_session_middleware = FileSessionMiddleware(
            backend=make_backend,
            base_directory=str(FS_ROOT / "sessions"),
            scan_interval=5.0
        )
        print("     ✓ FileSessionMiddleware 创建成功")
    except Exception as e:
        print(f"     ✗ FileSessionMiddleware 创建失败: {e}")
        raise
    
    try:
        print("   - 创建 StateFieldMiddleware...")
        state_field_middleware = StateFieldMiddleware(fields={
            "subagent_tracker": {"thread_id": "", "sub_agents": []},
        })
        print("     ✓ StateFieldMiddleware 创建成功")
    except Exception as e:
        print(f"     ✗ StateFieldMiddleware 创建失败: {e}")
        raise
    
    try:
        print("   - 创建 SubAgentTrackerMiddleware...")
        subagent_tracker_middleware = SubAgentTrackerMiddleware()
        print("     ✓ SubAgentTrackerMiddleware 创建成功")
    except Exception as e:
        print(f"     ✗ SubAgentTrackerMiddleware 创建失败: {e}")
        raise
    
    try:
        print("   - 创建 LoggerMiddleware...")
        from joinai_middleware.middleware.logger.formatters import JSONFormatter
        main_logger_middleware = LoggerMiddleware(
            level=LogLevel.DEBUG,
            formatter=JSONFormatter(),
            log_dir=str(LOGS_DIR),
            enable_console=False,
            agent_name="planner-agent",
        )
        print("     ✓ LoggerMiddleware 创建成功")
    except Exception as e:
        print(f"     ✗ LoggerMiddleware 创建失败: {e}")
        raise
    
    try:
        print("   - 创建 MCPToolsMiddleware...")
        config_path = CURRENT_DIR / "config" / "mcp_server.json"
        mcp_middleware = MCPToolsMiddleware(
            config_path=config_path,
            auto_inject=True
        )
        print("     ✓ MCPToolsMiddleware 创建成功")
    except Exception as e:
        print(f"     ✗ MCPToolsMiddleware 创建失败: {e}")
        raise
    
    print("\n" + "=" * 60)
    print("✅ 所有中间件创建成功")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
