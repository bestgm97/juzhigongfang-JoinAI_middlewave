"""中间件功能测试脚本

测试MCPToolsMiddleware和FileSessionMiddleware的基本功能
"""

import sys
from pathlib import Path

# 添加项目路径到系统路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from joinai_middleware.middleware.mcp.mcp_parser import MCPConfigParser, MCPToolInfo


def test_mcp_config_parser():
    """测试MCP配置解析器"""
    print("=" * 60)
    print("测试MCP配置解析器")
    print("=" * 60)
    
    config_path = project_root / "joinai_middleware" / "config" / "mcp_server.json"
    
    if not config_path.exists():
        print(f"错误: 配置文件不存在: {config_path}")
        return False
    
    try:
        # 测试配置加载
        print(f"\n1. 加载配置文件: {config_path}")
        parser = MCPConfigParser(config_path)
        config_data = parser.load_config()
        print(f"   ✓ 成功加载配置，包含 {len(config_data)} 个服务器")
        
        # 测试服务器解析
        print("\n2. 解析服务器配置")
        servers = parser.parse_servers(config_data)
        print(f"   ✓ 成功解析 {len(servers)} 个服务器:")
        for server_name, server in servers.items():
            print(f"     - {server_name}: {server.transport}, enabled={server.enabled}")
        
        # 测试工具生成
        print("\n3. 生成工具列表")
        tools = parser.generate_tool_listings()
        print(f"   ✓ 成功生成 {len(tools)} 个工具:")
        for tool in tools:
            print(f"     - {tool.tool_name} (from {tool.server_name}): {tool.description[:50]}...")
        
        # 测试系统提示词生成
        print("\n4. 生成系统提示词")
        system_prompt = parser.get_system_prompt_addition()
        print(f"   ✓ 成功生成系统提示词:")
        print(f"   {system_prompt[:200]}...")
        
        print("\n✅ MCP配置解析器测试通过")
        return True
        
    except Exception as e:
        print(f"\n❌ MCP配置解析器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_mcp_middleware():
    """测试MCP中间件"""
    print("\n" + "=" * 60)
    print("测试MCP中间件")
    print("=" * 60)
    
    try:
        from joinai_middleware.middleware.mcp.mcp_middleware import MCPToolsMiddleware
        
        config_path = project_root / "joinai_middleware" / "config" / "mcp_server.json"
        
        print(f"\n1. 创建MCP中间件")
        middleware = MCPToolsMiddleware(
            config_path=config_path,
            auto_inject=True
        )
        print(f"   ✓ 成功创建MCP中间件")
        
        print("\n2. 测试工具格式化")
        # 模拟加载配置
        parser = middleware._load_configuration()
        tools_section = middleware._format_tools_section(parser.tools)
        print(f"   ✓ 成功格式化工具信息:")
        print(f"   {tools_section[:300]}...")
        
        print("\n3. 测试提示词注入")
        test_prompt = "你是一个AI助手"
        modified_prompt = middleware._inject_tools_into_prompt(test_prompt, parser.tools)
        print(f"   ✓ 成功注入工具信息到提示词")
        print(f"   原始提示词长度: {len(test_prompt)}")
        print(f"   修改后提示词长度: {len(modified_prompt)}")
        
        print("\n✅ MCP中间件测试通过")
        return True
        
    except Exception as e:
        print(f"\n❌ MCP中间件测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_file_session_utils():
    """测试文件会话工具函数"""
    print("\n" + "=" * 60)
    print("测试文件会话工具函数")
    print("=" * 60)
    
    try:
        from joinai_middleware.middleware.file_session.utils import (
            validate_file_path,
            get_session_directory,
            format_file_paths_for_message,
        )
        
        print("\n1. 测试路径验证")
        base_dir = "/shared/sessions"
        session_dir = get_session_directory("test-thread-123", base_dir)
        print(f"   会话目录: {session_dir}")
        
        is_valid, msg = validate_file_path(session_dir, base_dir)
        print(f"   ✓ 路径验证结果: {is_valid}, {msg}")
        
        # 测试不安全路径
        unsafe_path = "/etc/passwd"
        is_valid, msg = validate_file_path(unsafe_path, base_dir)
        print(f"   ✓ 不安全路径检测: {is_valid}, {msg}")
        
        print("\n2. 测试文件路径格式化")
        test_files = [
            "/shared/sessions/test-thread-123/document.pdf",
            "/shared/sessions/test-thread-123/image.png"
        ]
        formatted = format_file_paths_for_message(test_files, session_dir)
        print(f"   ✓ 成功格式化文件路径:")
        print(f"   {formatted}")
        
        print("\n✅ 文件会话工具函数测试通过")
        return True
        
    except Exception as e:
        print(f"\n❌ 文件会话工具函数测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("中间件功能测试套件")
    print("=" * 60)
    
    results = []
    
    # 运行测试
    results.append(("MCP配置解析器", test_mcp_config_parser()))
    results.append(("MCP中间件", test_mcp_middleware()))
    results.append(("文件会话工具函数", test_file_session_utils()))
    
    # 汇总结果
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("✅ 所有测试通过")
    else:
        print("❌ 部分测试失败")
    print("=" * 60)
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
