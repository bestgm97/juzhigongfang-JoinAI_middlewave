"""测试Agent初始化"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "joinai_middleware"))

try:
    print("1. 设置环境变量...")
    os.environ["OPENAI_API_KEY"] = "test_key"
    os.environ["OPENAI_BASE_URL"] = "http://localhost:8000"
    os.environ["OPENAI_MODEL_NAME"] = "gpt-4"
    print("✓ 环境变量设置完成")
    
    print("\n2. 导入中间件模块...")
    from middleware.mcp.mcp_middleware import MCPToolsMiddleware
    from middleware.file_session.file_session_middleware import FileSessionMiddleware
    from middleware.logger.logger_middleware import LoggerMiddleware, LogLevel, JSONFormatter
    from middleware.preprocessing.preprocessing_middleware import PreprocessingMiddleware
    from middleware.state_field.state_field_middleware import StateFieldMiddleware
    from middleware.skills.skills_parallelism import SkillsMiddleware
    from middleware.subagent_tracker.subagent_tracker_middleware import SubAgentTrackerMiddleware
    from langchain.agents.middleware import ToolRetryMiddleware
    print("✓ 中间件模块导入成功")
    
    print("\n3. 导入Agent相关模块...")
    from deepagents import create_deep_agent
    from deepagents.backends import FilesystemBackend, CompositeBackend, StateBackend
    from langchain_openai import ChatOpenAI
    print("✓ Agent模块导入成功")
    
    print("\n4. 创建模型实例...")
    agent_model = ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
        model=os.getenv("OPENAI_MODEL_NAME")
    )
    print("✓ 模型实例创建成功")
    
    print("\n5. 创建后端实例...")
    CURRENT_DIR = project_root / "joinai_middleware"
    FS_ROOT = CURRENT_DIR / "fs"
    CACHE_DIR = project_root / ".cache"
    LOGS_DIR = CURRENT_DIR / "logs"
    USER_SKILLS_DIR = CURRENT_DIR / "user_skills"
    PROJECT_SKILLS_DIR = CURRENT_DIR / "project_skills"
    
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    FS_ROOT.mkdir(parents=True, exist_ok=True)
    
    _default_filesystem_backend = FilesystemBackend()
    _fs_filesystem_backend = FilesystemBackend(root_dir=str(FS_ROOT), virtual_mode=True)
    
    def make_backend(runtime):
        return CompositeBackend(
            default=_default_filesystem_backend,
            routes={
                "/fs/": _fs_filesystem_backend,
            }
        )
    
    print("✓ 后端实例创建成功")
    
    print("\n6. 创建中间件实例...")
    
    preprocessing_middleware = PreprocessingMiddleware(
        cache_dir=CACHE_DIR
    )
    print("  ✓ PreprocessingMiddleware")
    
    skills_middleware = SkillsMiddleware(
        backend=make_backend,
        sources=[
            str(USER_SKILLS_DIR),
            str(PROJECT_SKILLS_DIR),
        ],
    )
    print("  ✓ SkillsMiddleware")
    
    file_session_middleware = FileSessionMiddleware(
        backend=make_backend,
        base_directory=str(FS_ROOT / "sessions"),
        scan_interval=5.0
    )
    print("  ✓ FileSessionMiddleware")
    
    tool_retry_middleware = ToolRetryMiddleware(
        max_retries=3,
        backoff_factor=2.0,
        initial_delay=1.0,
    )
    print("  ✓ ToolRetryMiddleware")
    
    state_field_middleware = StateFieldMiddleware(fields={
        "subagent_tracker": {"thread_id": "", "sub_agents": []},
    })
    print("  ✓ StateFieldMiddleware")
    
    subagent_tracker_middleware = SubAgentTrackerMiddleware()
    print("  ✓ SubAgentTrackerMiddleware")
    
    main_logger_middleware = LoggerMiddleware(
        level=LogLevel.DEBUG,
        formatter=JSONFormatter(),
        log_dir=str(LOGS_DIR),
        enable_console=False,
        agent_name="planner-agent",
    )
    print("  ✓ LoggerMiddleware")
    
    # MCP中间件
    config_path = CURRENT_DIR / "config" / "mcp_server.json"
    mcp_middleware = MCPToolsMiddleware(
        config_path=config_path,
        auto_inject=True
    )
    print("  ✓ MCPToolsMiddleware")
    
    print("\n7. 所有中间件创建成功！")
    print("\n✅ 测试完成，没有发现错误")
    
except Exception as e:
    print(f"\n❌ 发生错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
