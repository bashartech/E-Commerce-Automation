from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.services.chatbot_service_manual import ChatbotServiceManual
from app.middleware.rate_limit import limiter
from app.config.settings import settings

router = APIRouter(prefix="/api/chatbot", tags=["AI Chatbot"])

# In-memory storage for chat sessions (use Redis in production)
chat_sessions = {}


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


@router.post("/chat", response_model=ChatResponse)
@limiter.limit(settings.CHATBOT_RATE_LIMIT)
async def chat(
    request: Request,
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Chat with AI shopping assistant (requires authentication).

    The AI can help with:
    - Searching and filtering products
    - Viewing product details
    - Adding items to cart
    - Managing cart contents
    - Preparing orders for checkout

    Rate limit: 20 messages per minute per user

    Note: Payment must be completed manually on the payment page.
    """
    user_id = str(current_user.id)

    # Get or create chat session
    if user_id not in chat_sessions:
        chat_sessions[user_id] = ChatbotServiceManual(user_id, db)

    chatbot = chat_sessions[user_id]

    # Get AI response
    response = await chatbot.chat(chat_request.message)

    return ChatResponse(response=response)


@router.post("/clear")
async def clear_chat(current_user: User = Depends(get_current_user)):
    """Clear chat history for the current user."""
    user_id = str(current_user.id)

    if user_id in chat_sessions:
        chat_sessions[user_id].clear_history()

    return {"message": "Chat history cleared"}


@router.get("/status")
async def chatbot_status(current_user: User = Depends(get_current_user)):
    """Check if chatbot is available for the current user."""
    from app.services.session_manager import session_manager

    user_id = str(current_user.id)
    session_info = session_manager.get_session_info(user_id)

    return {
        "available": True,
        "user_id": user_id,
        "message": "AI shopping assistant is ready to help!",
        "session": session_info,
        "capabilities": [
            "Product search and filtering",
            "Product recommendations",
            "Cart management",
            "Checkout assistance",
            "Conversation memory"
        ]
    }
