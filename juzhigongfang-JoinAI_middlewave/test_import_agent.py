"""测试导入 deepagents_agent 模块"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "joinai_middleware"))

print("=" * 60)
print("测试导入 deepagents_agent 模块")
print("=" * 60)

try:
    print("\n1. 设置环境变量...")
    import os
    os.environ["OPENAI_API_KEY"] = "test_key"
    os.environ["OPENAI_BASE_URL"] = "http://localhost:8000"
    os.environ["OPENAI_MODEL_NAME"] = "gpt-4"
    os.environ["TAVILY_API_KEY"] = "test_tavily_key"
    os.environ["JINA_API_KEY"] = "test_jina_key"
    print("   ✓ 环境变量设置完成")
    
    print("\n2. 导入 deepagents_agent...")
    from deepagents_agent import agent
    print("   ✓ deepagents_agent 导入成功")
    print(f"   ✓ Agent 对象已创建: {type(agent)}")
    
    print("\n" + "=" * 60)
    print("✅ deepagents_agent 模块导入成功")
    print("=" * 60)
    
except Exception as e:
    print(f"\n❌ 导入失败: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
