"""验证 NoneType 错误修复"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "joinai_middleware"))

print("=" * 60)
print("验证 NoneType 错误修复")
print("=" * 60)

try:
    print("\n1. 测试 logger_middleware 的 before_agent 方法...")
    from joinai_middleware.middleware.logger.logger_middleware import LoggerMiddleware, LogLevel
    
    middleware = LoggerMiddleware(
        level=LogLevel.DEBUG,
        log_dir=str(project_root / "logs"),
        agent_name="test-agent",
    )
    
    # 测试 state 为 None 的情况
    print("   - 测试 state=None...")
    try:
        result = middleware.before_agent(state=None, runtime=None)
        print("     ✓ before_agent 可以处理 state=None")
    except TypeError as e:
        if "NoneType" in str(e) and "not iterable" in str(e):
            print(f"     ✗ 错误仍然存在: {e}")
            raise
        else:
            raise
    
    print("\n2. 测试 file_session_middleware 的 before_agent 方法...")
    from joinai_middleware.middleware.file_session.file_session_middleware import FileSessionMiddleware
    from deepagents.backends import FilesystemBackend, CompositeBackend
    
    FS_ROOT = project_root / "joinai_middleware" / "fs"
    FS_ROOT.mkdir(parents=True, exist_ok=True)
    
    _default_filesystem_backend = FilesystemBackend()
    _fs_filesystem_backend = FilesystemBackend(root_dir=str(FS_ROOT), virtual_mode=True)
    
    def make_backend(runtime):
        return CompositeBackend(
            default=_default_filesystem_backend,
            routes={"/fs/": _fs_filesystem_backend}
        )
    
    file_middleware = FileSessionMiddleware(
        backend=make_backend,
        base_directory=str(FS_ROOT / "sessions"),
        scan_interval=5.0
    )
    
    # 测试 state 为 None 的情况
    print("   - 测试 state=None...")
    try:
        result = file_middleware.before_agent(state=None, runtime=None)
        print("     ✓ before_agent 可以处理 state=None")
    except TypeError as e:
        if "NoneType" in str(e) and "not iterable" in str(e):
            print(f"     ✗ 错误仍然存在: {e}")
            raise
        else:
            raise
    
    print("\n3. 测试 preprocessing_middleware 的 _get_thread_id 函数...")
    from joinai_middleware.middleware.preprocessing.preprocessing_middleware import _get_thread_id
    
    # 测试 state 为 None 的情况
    print("   - 测试 state=None...")
    try:
        thread_id = _get_thread_id(runtime=None, state=None)
        print(f"     ✓ _get_thread_id 可以处理 state=None，返回: {thread_id}")
    except TypeError as e:
        if "NoneType" in str(e) and "not iterable" in str(e):
            print(f"     ✗ 错误仍然存在: {e}")
            raise
        else:
            raise
    
    print("\n4. 测试 state_field_middleware 的 before_agent 方法...")
    from joinai_middleware.middleware.state_field.state_field_middleware import StateFieldMiddleware
    
    state_field_middleware = StateFieldMiddleware(fields={
        "test_field": {"value": "default"},
    })
    
    # 测试 state 为 None 的情况
    print("   - 测试 state=None...")
    try:
        result = state_field_middleware.before_agent(state=None, runtime=None)
        print("     ✓ before_agent 可以处理 state=None")
    except TypeError as e:
        if "NoneType" in str(e) and "not iterable" in str(e):
            print(f"     ✗ 错误仍然存在: {e}")
            raise
        else:
            raise
    
    print("\n5. 测试 file_session 的 extract_thread_id_from_state 函数...")
    from joinai_middleware.middleware.file_session.utils import extract_thread_id_from_state
    
    # 测试 state 为 None 的情况
    print("   - 测试 state=None...")
    try:
        thread_id = extract_thread_id_from_state(state=None)
        print(f"     ✓ extract_thread_id_from_state 可以处理 state=None，返回: {thread_id}")
    except TypeError as e:
        if "NoneType" in str(e) and "not iterable" in str(e):
            print(f"     ✗ 错误仍然存在: {e}")
            raise
        else:
            raise
    
    print("\n" + "=" * 60)
    print("✅ 所有 NoneType 错误已修复")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ 测试失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
