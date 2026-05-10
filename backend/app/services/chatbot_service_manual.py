"""
Complete working chatbot service using the Gemini agent with checkout support.
"""
from sqlalchemy.orm import Session
from typing import List, Dict
import json
from app.agents.ecommerce_agent_gemini import ecommerce_agent
from app.services.session_manager import session_manager


class ChatbotServiceManual:
    """Service for managing chatbot conversations using Gemini agent."""

    def __init__(self, user_id: str, db: Session):
        self.user_id = user_id
        self.db = db
        self.conversation_history: List[Dict] = session_manager.load_session(user_id)
        self.agent = ecommerce_agent
        # Persistent context across messages
        self.context = {
            "db": self.db,
            "user_id": self.user_id,
            "conversation_history": self.conversation_history,
            "checkout_initiated": False,
            "checkout_confirmed": False
        }


    async def chat(self, user_message: str) -> str:
        """
        Process a user message using the Gemini agent.

        Args:
            user_message: The user's input message

        Returns:
            AI assistant's response
        """
        print(f"\n[CHATBOT] ========== NEW CHAT REQUEST ==========")
        print(f"[CHATBOT] User message: {user_message}")
        print(f"[CHATBOT] Current context checkout_initiated: {self.context.get('checkout_initiated')}")

        # Update context with latest conversation history
        self.context["conversation_history"] = self.conversation_history

        # Use the Gemini agent's run method
        try:
            response = self.agent.run(user_message, self.context)
            print(f"[CHATBOT] Agent response: {response[:200]}")
            print(f"[CHATBOT] Context after run - checkout_initiated: {self.context.get('checkout_initiated')}")
        except Exception as e:
            print(f"[CHATBOT] ERROR: {e}")
            import traceback
            traceback.print_exc()
            response = "I'm having trouble processing that. Please try again or rephrase your request."

        # Store conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })

        # Save to persistent storage
        session_manager.save_session(self.user_id, self.conversation_history)

        return response

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        self.context["checkout_initiated"] = False
        self.context["checkout_confirmed"] = False
        session_manager.clear_session(self.user_id)
