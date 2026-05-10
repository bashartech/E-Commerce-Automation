"""
Test to see what the SDK sends after tool execution.
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.agents.ecommerce_agent_sdk import ecommerce_agent
from app.database import SessionLocal
from app.models.user import User
from agents import Runner


async def test_with_max_turns():
    print("\n" + "="*80)
    print("TEST: Full Agent Flow with max_turns=10")
    print("="*80)

    db = SessionLocal()
    test_user = db.query(User).first()

    if not test_user:
        print("ERROR: No test user found")
        db.close()
        return

    print(f"Using user: {test_user.email}")

    context = {
        "db": db,
        "user_id": str(test_user.id)
    }

    try:
        print("\nCalling Runner.run() with max_turns=10...")
        result = await Runner.run(
            starting_agent=ecommerce_agent,
            input="show me shoes",
            context=context,
            max_turns=10  # Allow multiple turns
        )

        print(f"\n{'='*80}")
        print("RESULT:")
        print(f"{'='*80}")
        print(f"final_output: '{result.final_output}'")
        print(f"final_output length: {len(result.final_output) if result.final_output else 0}")
        print(f"new_items count: {len(result.new_items)}")

        for i, item in enumerate(result.new_items):
            print(f"\nItem {i}:")
            print(f"  Type: {type(item).__name__}")
            print(f"  Attributes: {[a for a in dir(item) if not a.startswith('_')][:10]}")

        db.close()

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        db.close()


if __name__ == "__main__":
    asyncio.run(test_with_max_turns())
