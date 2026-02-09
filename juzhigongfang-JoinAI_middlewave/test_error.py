"""测试错误定位脚本"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "joinai_middleware"))

try:
    from middleware.mcp.mcp_middleware import MCPToolsMiddleware
    print("✓ 成功导入 MCPToolsMiddleware")
    
    config_path = project_root / "joinai_middleware" / "config" / "mcp_server.json"
    print(f"✓ 配置文件路径: {config_path}")
    
    # 尝试创建中间件实例
    middleware = MCPToolsMiddleware(
        config_path=config_path,
        auto_inject=True
    )
    print("✓ 成功创建 MCPToolsMiddleware 实例")
    
    # 尝试加载配置
    parser = middleware._load_configuration()
    print(f"✓ 成功加载配置，包含 {len(parser.servers)} 个服务器")
    
    # 尝试生成工具列表
    tools = parser.generate_tool_listings()
    print(f"✓ 成功生成 {len(tools)} 个工具")
    
    print("\n✅ 所有测试通过")
    
except Exception as e:
    print(f"\n❌ 发生错误: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
