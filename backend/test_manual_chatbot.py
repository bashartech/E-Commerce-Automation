"""
Test the manual chatbot service.
This should work correctly with tool execution.
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.chatbot_service_manual import ChatbotServiceManual
from app.database import SessionLocal
from app.models.user import User


async def test_manual_chatbot():
    print("\n" + "="*80)
    print("TESTING MANUAL CHATBOT SERVICE")
    print("="*80 + "\n")

    db = SessionLocal()
    test_user = db.query(User).first()

    if not test_user:
        print("❌ ERROR: No test user found!")
        print("Run: python create_test_user.py")
        db.close()
        return

    print(f"✅ Using test user: {test_user.email}")
    print(f"   User ID: {test_user.id}\n")

    # Create chatbot service
    chatbot = ChatbotServiceManual(str(test_user.id), db)

    # Test messages
    test_messages = [
        "show me shoes",
        "tell me about the first one",
        "what's in my cart?"
    ]

    for i, message in enumerate(test_messages, 1):
        print(f"\n{'='*80}")
        print(f"TEST {i}: {message}")
        print(f"{'='*80}\n")

        try:
            response = await chatbot.chat(message)

            print(f"\n{'='*80}")
            print(f"✅ RESPONSE {i}:")
            print(f"{'='*80}")
            print(response)
            print(f"{'='*80}\n")

            # Wait between messages
            await asyncio.sleep(1)

        except Exception as e:
            print(f"\n{'='*80}")
            print(f"❌ ERROR {i}:")
            print(f"{'='*80}")
            print(f"Exception: {e}")
            import traceback
            traceback.print_exc()
            print(f"{'='*80}\n")

    db.close()
    print("\n✅ Test complete!")


if __name__ == "__main__":
    asyncio.run(test_manual_chatbot())
