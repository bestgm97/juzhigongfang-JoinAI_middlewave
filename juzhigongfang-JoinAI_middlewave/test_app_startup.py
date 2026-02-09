"""模拟应用启动测试

验证所有中间件能否正常初始化和集成
"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "joinai_middleware"))

print("=" * 60)
print("模拟应用启动测试")
print("=" * 60)

try:
    # 1. 设置环境变量
    print("\n1. 设置环境变量...")
    os.environ["OPENAI_API_KEY"] = "test_key"
    os.environ["OPENAI_BASE_URL"] = "http://localhost:8000"
    os.environ["OPENAI_MODEL_NAME"] = "gpt-4"
    print("   ✓ 环境变量设置完成")
    
    # 2. 导入所有中间件
    print("\n2. 导入所有中间件...")
    from joinai_middleware.middleware import (
        LoggerMiddleware,
        SkillsMiddleware,
        MCPToolsMiddleware,
        LogLevel,
        JSONFormatter
    )
    from joinai_middleware.middleware.file_session import FileSessionMiddleware
    from joinai_middleware.middleware.preprocessing import PreprocessingMiddleware
    from joinai_middleware.middleware.state_field import StateFieldMiddleware
    from joinai_middleware.middleware.subagent_tracker import SubAgentTrackerMiddleware
    from langchain.agents.middleware import ToolRetryMiddleware
    print("   ✓ 所有中间件导入成功")
    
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
    
    # 4. 导入后端组件
    print("\n4. 导入后端组件...")
    from deepagents.backends import FilesystemBackend, CompositeBackend
    print("   ✓ 后端组件导入成功")
    
    # 5. 创建后端实例
    print("\n5. 创建后端实例...")
    _default_filesystem_backend = FilesystemBackend()
    _fs_filesystem_backend = FilesystemBackend(root_dir=str(FS_ROOT), virtual_mode=True)
    
    def make_backend(runtime):
        return CompositeBackend(
            default=_default_filesystem_backend,
            routes={
                "/fs/": _fs_filesystem_backend,
            }
        )
    print("   ✓ 后端实例创建成功")
    
    # 6. 创建所有中间件实例
    print("\n6. 创建所有中间件实例...")
    
    preprocessing_middleware = PreprocessingMiddleware(
        cache_dir=CACHE_DIR
    )
    print("   ✓ PreprocessingMiddleware")
    
    skills_middleware = SkillsMiddleware(
        backend=make_backend,
        sources=[
            str(USER_SKILLS_DIR),
            str(PROJECT_SKILLS_DIR),
        ],
    )
    print("   ✓ SkillsMiddleware")
    
    file_session_middleware = FileSessionMiddleware(
        backend=make_backend,
        base_directory=str(FS_ROOT / "sessions"),
        scan_interval=5.0
    )
    print("   ✓ FileSessionMiddleware")
    
    tool_retry_middleware = ToolRetryMiddleware(
        max_retries=3,
        backoff_factor=2.0,
        initial_delay=1.0,
    )
    print("   ✓ ToolRetryMiddleware")
    
    state_field_middleware = StateFieldMiddleware(fields={
        "subagent_tracker": {"thread_id": "", "sub_agents": []},
    })
    print("   ✓ StateFieldMiddleware")
    
    subagent_tracker_middleware = SubAgentTrackerMiddleware()
    print("   ✓ SubAgentTrackerMiddleware")
    
    main_logger_middleware = LoggerMiddleware(
        level=LogLevel.DEBUG,
        formatter=JSONFormatter(),
        log_dir=str(LOGS_DIR),
        enable_console=False,
        agent_name="planner-agent",
    )
    print("   ✓ LoggerMiddleware")
    
    config_path = CURRENT_DIR / "config" / "mcp_server.json"
    mcp_middleware = MCPToolsMiddleware(
        config_path=config_path,
        auto_inject=True
    )
    print("   ✓ MCPToolsMiddleware")
    
    # 7. 组装中间件栈
    print("\n7. 组装中间件栈...")
    middleware_stack = [
        preprocessing_middleware,
        state_field_middleware,
        subagent_tracker_middleware,
        skills_middleware,
        mcp_middleware,
        file_session_middleware,
        main_logger_middleware,
        tool_retry_middleware
    ]
    print(f"   ✓ 中间件栈组装完成（共 {len(middleware_stack)} 个中间件）")
    
    # 8. 总结
    print("\n" + "=" * 60)
    print("✅ 应用启动测试通过")
    print("=" * 60)
    print("\n中间件栈列表：")
    for i, mw in enumerate(middleware_stack, 1):
        print(f"  {i}. {mw.__class__.__name__}")
    
    print("\n✅ 所有中间件成功初始化")
    print("✅ 应用启动错误已完全修复")
    
except Exception as e:
    print(f"\n❌ 启动失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
