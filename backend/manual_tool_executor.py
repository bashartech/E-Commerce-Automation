"""
Manual tool execution wrapper for OpenAI Agents SDK.
This ensures tools are executed and results are sent back to Gemini.
"""
import asyncio
from typing import Any, Dict
from agents import Runner
from agents.items import ToolCallOutputItem
from app.agents.ecommerce_agent_sdk import ecommerce_agent
from app.tools.ecommerce_tools_sdk import (
    search_products,
    get_product_details,
    get_cart,
    add_to_cart,
    remove_from_cart,
    update_cart_quantity
)


class ManualToolExecutor:
    """Manually execute tools and feed results back to the agent."""

    def __init__(self):
        # Map tool names to actual functions
        self.tools = {
            'search_products': search_products,
            'get_product_details': get_product_details,
            'get_cart': get_cart,
            'add_to_cart': add_to_cart,
            'remove_from_cart': remove_from_cart,
            'update_cart_quantity': update_cart_quantity
        }

    def execute_tool(self, tool_name: str, arguments: Dict[str, Any], context: Dict) -> Any:
        """Execute a tool with given arguments."""
        print(f"[MANUAL EXECUTOR] Executing tool: {tool_name}")
        print(f"[MANUAL EXECUTOR] Arguments: {arguments}")

        if tool_name not in self.tools:
            print(f"[MANUAL EXECUTOR] ERROR: Unknown tool {tool_name}")
            return {"error": f"Unknown tool: {tool_name}"}

        tool_func = self.tools[tool_name]

        # Create a mock context wrapper
        class MockContextWrapper:
            def __init__(self, ctx):
                self.context = ctx

        try:
            # Call the tool function
            # Note: tools are decorated with @function_tool, so we need to call them properly
            result = tool_func.func(MockContextWrapper(context), **arguments)
            print(f"[MANUAL EXECUTOR] Tool result: {str(result)[:200]}")
            return result
        except Exception as e:
            print(f"[MANUAL EXECUTOR] ERROR executing tool: {e}")
            import traceback
            traceback.print_exc()
            return {"error": str(e)}


async def run_agent_with_manual_tools(user_message: str, context: Dict) -> str:
    """
    Run the agent with manual tool execution.
    This ensures tools are executed and results are sent back to Gemini.
    """
    executor = ManualToolExecutor()
    max_iterations = 5
    conversation_history = []

    print(f"\n[MANUAL RUNNER] Starting agent with message: {user_message}")

    for iteration in range(max_iterations):
        print(f"\n[MANUAL RUNNER] ========== ITERATION {iteration + 1} ==========")

        # Run the agent
        result = await Runner.run(
            starting_agent=ecommerce_agent,
            input=user_message if iteration == 0 else conversation_history,
            context=context,
            max_turns=1  # One turn at a time so we can intercept tool calls
        )

        print(f"[MANUAL RUNNER] Result final_output: '{result.final_output}'")
        print(f"[MANUAL RUNNER] Result new_items count: {len(result.new_items)}")

        # Check if we got a final text response
        if result.final_output and result.final_output.strip():
            print(f"[MANUAL RUNNER] Got final response: {result.final_output[:100]}")
            return result.final_output

        # Check for tool calls in new_items
        tool_calls_found = False
        for item in result.new_items:
            item_class = type(item).__name__
            print(f"[MANUAL RUNNER] Processing item: {item_class}")

            # Check if this is a tool call
            if hasattr(item, 'tool_calls') and item.tool_calls:
                tool_calls_found = True
                print(f"[MANUAL RUNNER] Found {len(item.tool_calls)} tool calls")

                # Execute each tool call
                for tool_call in item.tool_calls:
                    tool_name = tool_call.name
                    tool_args = eval(tool_call.arguments) if isinstance(tool_call.arguments, str) else tool_call.arguments

                    print(f"[MANUAL RUNNER] Executing: {tool_name}({tool_args})")

                    # Execute the tool
                    tool_result = executor.execute_tool(tool_name, tool_args, context)

                    # Add tool result to conversation history
                    conversation_history.append({
                        "type": "function_result",
                        "role": "tool",
                        "name": tool_name,
                        "content": str(tool_result)
                    })

                    print(f"[MANUAL RUNNER] Tool result added to history")

        if not tool_calls_found:
            # No tool calls and no final output - something went wrong
            print(f"[MANUAL RUNNER] No tool calls found and no final output")
            break

    # If we get here, we didn't get a final response
    print(f"[MANUAL RUNNER] Failed to get final response after {max_iterations} iterations")
    return "I processed your request but couldn't generate a proper response. Please try again."


# Test function
async def test_manual_executor():
    from app.database import SessionLocal
    from app.models.user import User

    db = SessionLocal()
    test_user = db.query(User).first()

    if not test_user:
        print("No test user found")
        db.close()
        return

    context = {
        "db": db,
        "user_id": str(test_user.id)
    }

    response = await run_agent_with_manual_tools("show me shoes", context)
    print(f"\n{'='*80}")
    print("FINAL RESPONSE:")
    print(f"{'='*80}")
    print(response)
    print(f"{'='*80}\n")

    db.close()


if __name__ == "__main__":
    asyncio.run(test_manual_executor())
