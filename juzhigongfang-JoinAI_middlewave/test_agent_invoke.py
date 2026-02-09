"""测试 Agent 调用"""

import sys
import os
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "joinai_middleware"))

print("=" * 60)
print("测试 Agent 调用")
print("=" * 60)

try:
    # 设置环境变量
    print("\n1. 设置环境变量...")
    os.environ["OPENAI_API_KEY"] = "test_key"
    os.environ["OPENAI_BASE_URL"] = "http://localhost:8000"
    os.environ["OPENAI_MODEL_NAME"] = "gpt-4"
    os.environ["TAVILY_API_KEY"] = "test_tavily_key"
    os.environ["JINA_API_KEY"] = "test_jina_key"
    print("   ✓ 环境变量设置完成")
    
    # 导入 agent
    print("\n2. 导入 agent...")
    from deepagents_agent import agent
    print("   ✓ Agent 导入成功")
    
    # 尝试调用 agent
    print("\n3. 尝试调用 agent...")
    print("   准备调用 agent with simple message...")
    
    # 尝试简单调用
    try:
        # 使用 invoke 而不是 astream，因为 astream 可能涉及更多复杂的逻辑
        print("   正在调用 agent.invoke()...")
        # 注意：这可能会失败，因为这是假的 API key，但我们主要想看是否有 NoneType 错误
        response = agent.invoke({
            "messages": [{"role": "user", "content": "Hello"}]
        }, config={"configurable": {"thread_id": "test-thread-123"}})
        print(f"   ✓ Agent 调用成功")
    except Exception as e:
        error_msg = str(e)
        print(f"   ✗ Agent 调用失败: {error_msg}")
        
        # 检查是否是 NoneType 错误
        if "NoneType" in error_msg and "not iterable" in error_msg:
            print("\n" + "!" * 60)
            print("❌ 发现目标错误: argument of type 'NoneType' is not iterable")
            print("!" * 60)
            import traceback
            traceback.print_exc()
            sys.exit(1)
        else:
            # 其他错误是预期的（因为 API key 是假的），不是我们要找的错误
            print(f"   (预期的错误，因为使用了假的 API key: {type(e).__name__})")
    
    print("\n" + "=" * 60)
    print("✅ 未发现 'NoneType is not iterable' 错误")
    print("=" * 60)
    
except Exception as e:
    error_msg = str(e)
    print(f"\n❌ 测试失败: {error_msg}")
    
    # 检查是否是 NoneType 错误
    if "NoneType" in error_msg and "not iterable" in error_msg:
        print("\n" + "!" * 60)
        print("❌ 发现目标错误: argument of type 'NoneType' is not iterable")
        print("!" * 60)
    
    import traceback
    traceback.print_exc()
    sys.exit(1)
