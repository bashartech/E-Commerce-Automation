"""
Direct test of chatbot with comprehensive logging.
Run this to see exactly what's happening.
"""
import asyncio
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.services.chatbot_service import ChatbotService
from app.database import SessionLocal
from app.models.user import User
from sqlalchemy import text


async def test_chatbot():
    print("\n" + "="*80)
    print("CHATBOT DIRECT TEST")
    print("="*80 + "\n")

    db = SessionLocal()

    # Get or create a test user
    test_user = db.query(User).first()

    if not test_user:
        print("ERROR: No users found in database!")
        print("Please run: python create_test_user.py")
        db.close()
        return

    print(f"Using test user: {test_user.email} (ID: {test_user.id})")
    print(f"User ID type: {type(test_user.id)}\n")

    # Create chatbot service
    chatbot = ChatbotService(str(test_user.id), db)

    # Test messages
    test_messages = [
        "show me shoes",
        "do you have shirts",
        "what products do you have"
    ]

    for i, message in enumerate(test_messages, 1):
        print(f"\n{'='*80}")
        print(f"TEST {i}: {message}")
        print(f"{'='*80}\n")

        try:
            response = await chatbot.chat(message)
            print(f"\n{'='*80}")
            print(f"RESPONSE {i}:")
            print(f"{'='*80}")
            print(response)
            print(f"{'='*80}\n")

            # Wait a bit between messages
            await asyncio.sleep(2)

        except Exception as e:
            print(f"\n{'='*80}")
            print(f"ERROR {i}:")
            print(f"{'='*80}")
            print(f"Exception: {e}")
            import traceback
            traceback.print_exc()
            print(f"{'='*80}\n")

    db.close()
    print("\nTest complete!")


if __name__ == "__main__":
    asyncio.run(test_chatbot())
