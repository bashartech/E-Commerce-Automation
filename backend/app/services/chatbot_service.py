from sqlalchemy.orm import Session
from typing import List, Dict
from app.agents.ecommerce_agent_sdk import ecommerce_agent
from app.services.session_manager import session_manager
from agents import Runner


class ChatbotService:
    """Service for managing chatbot conversations with OpenAI Agents SDK."""

    def __init__(self, user_id: str, db: Session):
        self.user_id = user_id
        self.db = db
        # Load conversation history from persistent storage
        self.conversation_history: List[Dict] = session_manager.load_session(user_id)

    async def chat(self, user_message: str) -> str:
        """
        Process a user message using OpenAI Agents SDK with Gemini.

        Args:
            user_message: The user's input message

        Returns:
            AI assistant's response
        """
        # Prepare context for tools
        context = {
            "db": self.db,
            "user_id": self.user_id
        }

        print(f"[DEBUG] ========== CHATBOT REQUEST START ==========")
        print(f"[DEBUG] Context keys: {context.keys()}")
        print(f"[DEBUG] User ID type: {type(self.user_id)}")

        try:
            # Run the agent using the SDK Runner with max_turns to allow tool execution
            result = await Runner.run(
                starting_agent=ecommerce_agent,
                input=user_message,
                context=context,
                max_turns=10  # Allow multiple turns for tool execution
            )

            print(f"[DEBUG] ========== RUNNER RESULT ==========")
            print(f"[DEBUG] Result type: {type(result)}")

            # Extract the final output text from RunResult
            ai_response = ""

            if hasattr(result, 'final_output') and result.final_output:
                ai_response = str(result.final_output).strip()
                print(f"[DEBUG] Extracted from final_output: '{ai_response[:100]}'")

            # If final_output is empty, try to extract from new_items
            if not ai_response and hasattr(result, 'new_items') and result.new_items:
                print(f"[DEBUG] final_output empty, extracting from new_items...")
                print(f"[DEBUG] new_items count: {len(result.new_items)}")

                for i, item in enumerate(result.new_items):
                    item_class = type(item).__name__
                    print(f"[DEBUG] Item {i}: {item_class}")

                    # Extract from MessageOutputItem
                    if item_class == 'MessageOutputItem':
                        if hasattr(item, 'content') and item.content:
                            if isinstance(item.content, list):
                                for content_item in item.content:
                                    if hasattr(content_item, 'text'):
                                        ai_response += content_item.text
                                        print(f"[DEBUG] Added text from MessageOutputItem: {content_item.text[:50]}")
                            elif isinstance(item.content, str):
                                ai_response += item.content
                                print(f"[DEBUG] Added string content: {item.content[:50]}")

            # If still empty, check if there were tool calls that need manual handling
            if not ai_response:
                print(f"[DEBUG] WARNING: Empty response after extraction!")
                print(f"[DEBUG] Checking for tool calls that weren't processed...")

                # This means the Runner stopped after tool call without getting final response
                # We need to manually format a response based on what happened
                if hasattr(result, 'new_items') and result.new_items:
                    for item in result.new_items:
                        if type(item).__name__ == 'ToolCallOutputItem':
                            # Tool was called but no final response
                            ai_response = "I found some results for you. Please try asking your question again or rephrase it."
                            print(f"[DEBUG] Tool call detected but no final response - using fallback")
                            break

            # Final fallback
            if not ai_response or ai_response.strip() == "":
                print(f"[DEBUG] Using final fallback message")
                ai_response = "I processed your request, but couldn't generate a proper response. Please try rephrasing your question."

            print(f"[DEBUG] Final AI response length: {len(ai_response)}")
            print(f"[DEBUG] Final AI response: '{ai_response[:200]}'")
            print(f"[DEBUG] ========== CHATBOT REQUEST END ==========\n")

            # Store conversation history
            self.conversation_history.append({
                "role": "user",
                "content": user_message
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": ai_response
            })

            # Save to persistent storage
            session_manager.save_session(self.user_id, self.conversation_history)

            return ai_response

        except Exception as e:
            print(f"[ERROR] Agent error: {e}")
            import traceback
            traceback.print_exc()
            return "I'm experiencing technical difficulties. Please try again shortly."

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []
        session_manager.clear_session(self.user_id)
