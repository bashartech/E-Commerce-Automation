import json
import os
from datetime import datetime
from typing import Dict, List


class SessionManager:
    """Manage persistent chat sessions."""

    def __init__(self, sessions_dir: str = "chat_sessions"):
        self.sessions_dir = sessions_dir
        os.makedirs(sessions_dir, exist_ok=True)

    def _get_session_file(self, user_id: str) -> str:
        """Get the session file path for a user."""
        return os.path.join(self.sessions_dir, f"{user_id}.json")

    def save_session(self, user_id: str, conversation_history: List[Dict]):
        """Save conversation history to file."""
        session_file = self._get_session_file(user_id)
        session_data = {
            "user_id": user_id,
            "last_updated": datetime.utcnow().isoformat(),
            "conversation_history": conversation_history
        }
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(session_data, f, indent=2)

    def load_session(self, user_id: str) -> List[Dict]:
        """Load conversation history from file."""
        session_file = self._get_session_file(user_id)
        if os.path.exists(session_file):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    session_data = json.load(f)
                    return session_data.get("conversation_history", [])
            except Exception:
                return []
        return []

    def clear_session(self, user_id: str):
        """Clear a user's session."""
        session_file = self._get_session_file(user_id)
        if os.path.exists(session_file):
            os.remove(session_file)

    def get_session_info(self, user_id: str) -> Dict:
        """Get session metadata."""
        session_file = self._get_session_file(user_id)
        if os.path.exists(session_file):
            try:
                with open(session_file, 'r', encoding='utf-8') as f:
                    session_data = json.load(f)
                    return {
                        "exists": True,
                        "last_updated": session_data.get("last_updated"),
                        "message_count": len(session_data.get("conversation_history", []))
                    }
            except Exception:
                return {"exists": False}
        return {"exists": False}


# Global session manager instance
session_manager = SessionManager()
