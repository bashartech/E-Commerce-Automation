"""
Comprehensive chatbot diagnostic test.
This will test each component separately to isolate the issue.
"""
import asyncio
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.models.gemini_model_adapter import GeminiModelAdapter
from app.agents.ecommerce_agent_sdk import ecommerce_agent
from app.database import SessionLocal
from app.models.user import User
from agents import Runner
from agents.model_settings import ModelSettings


async def test_1_gemini_adapter_basic():
    """Test 1: Basic Gemini adapter without tools"""
    print("\n" + "="*80)
    print("TEST 1: Gemini Adapter - Basic Text Response")
    print("="*80)

    adapter = GeminiModelAdapter()

    try:
        result = await adapter.get_response(
            system_instructions="You are a helpful assistant.",
            input="Say hello",
            model_settings=ModelSettings(temperature=0.7),
            tools=[],
            output_schema=None,
            handoffs=[],
            tracing=None,
            previous_response_id=None,
            conversation_id=None,
            prompt=None
        )

        print(f"✅ SUCCESS: Got response")
        print(f"Response type: {type(result)}")
        print(f"Output count: {len(result.output)}")

        if result.output:
            msg = result.output[0]
            print(f"Message type: {type(msg)}")
            print(f"Message content: {msg.content}")
            if msg.content:
                print(f"First content item: {msg.content[0]}")
                if hasattr(msg.content[0], 'text'):
                    print(f"Text: {msg.content[0].text}")

        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_2_gemini_adapter_with_tools():
    """Test 2: Gemini adapter with tools (should trigger function call)"""
    print("\n" + "="*80)
    print("TEST 2: Gemini Adapter - With Tools (Function Calling)")
    print("="*80)

    from app.tools.ecommerce_tools_sdk import search_products

    adapter = GeminiModelAdapter()

    try:
        result = await adapter.get_response(
            system_instructions="You are a shopping assistant. When users ask about products, use the search_products tool.",
            input="show me shoes",
            model_settings=ModelSettings(temperature=0.7),
            tools=[search_products],
            output_schema=None,
            handoffs=[],
            tracing=None,
            previous_response_id=None,
            conversation_id=None,
            prompt=None
        )

        print(f"✅ SUCCESS: Got response")
        print(f"Output count: {len(result.output)}")

        if result.output:
            msg = result.output[0]
            print(f"Has tool_calls: {hasattr(msg, 'tool_calls') and msg.tool_calls}")
            if hasattr(msg, 'tool_calls') and msg.tool_calls:
                print(f"Tool calls count: {len(msg.tool_calls)}")
                for tc in msg.tool_calls:
                    print(f"  - Tool: {tc.name}")
                    print(f"  - Args: {tc.arguments}")

        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_3_full_agent_flow():
    """Test 3: Full agent flow with Runner"""
    print("\n" + "="*80)
    print("TEST 3: Full Agent Flow with OpenAI Agents SDK Runner")
    print("="*80)

    db = SessionLocal()
    test_user = db.query(User).first()

    if not test_user:
        print("❌ FAILED: No test user found")
        db.close()
        return False

    print(f"Using user: {test_user.email}")

    context = {
        "db": db,
        "user_id": str(test_user.id)
    }

    try:
        print("\nCalling Runner.run()...")
        result = await Runner.run(
            starting_agent=ecommerce_agent,
            input="show me shoes",
            context=context
        )

        print(f"✅ SUCCESS: Runner completed")
        print(f"Result type: {type(result)}")
        print(f"Has final_output: {hasattr(result, 'final_output')}")

        if hasattr(result, 'final_output'):
            print(f"final_output type: {type(result.final_output)}")
            print(f"final_output value: {result.final_output}")

        if hasattr(result, 'new_items'):
            print(f"new_items count: {len(result.new_items)}")
            for i, item in enumerate(result.new_items):
                print(f"  Item {i}: {type(item).__name__}")

        db.close()
        return True

    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        db.close()
        return False


async def test_4_tool_execution():
    """Test 4: Direct tool execution"""
    print("\n" + "="*80)
    print("TEST 4: Direct Tool Execution")
    print("="*80)

    from app.tools.ecommerce_tools_sdk import search_products
    from agents import RunContextWrapper

    db = SessionLocal()
    test_user = db.query(User).first()

    if not test_user:
        print("❌ FAILED: No test user found")
        db.close()
        return False

    # Create a mock context wrapper
    class MockContext:
        def __init__(self, data):
            self.context = data

    mock_wrapper = MockContext({
        "db": db,
        "user_id": str(test_user.id)
    })

    try:
        print("Calling search_products directly...")
        result = search_products(
            context=mock_wrapper,
            query="shoes"
        )

        print(f"✅ SUCCESS: Tool executed")
        print(f"Result type: {type(result)}")
        print(f"Result: {json.dumps(result[:2] if isinstance(result, list) else result, indent=2)}")

        db.close()
        return True

    except Exception as e:
        print(f"❌ FAILED: {e}")
        import traceback
        traceback.print_exc()
        db.close()
        return False


async def main():
    print("\n" + "="*80)
    print("CHATBOT COMPREHENSIVE DIAGNOSTIC TEST")
    print("="*80)

    results = {}

    # Run all tests
    results['test_1'] = await test_1_gemini_adapter_basic()
    results['test_2'] = await test_2_gemini_adapter_with_tools()
    results['test_3'] = await test_3_full_agent_flow()
    results['test_4'] = await test_4_tool_execution()

    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)

    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")

    all_passed = all(results.values())

    if all_passed:
        print("\n🎉 All tests passed! The chatbot should be working.")
    else:
        print("\n⚠️ Some tests failed. Check the logs above to see which component is broken.")

    print("="*80 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
