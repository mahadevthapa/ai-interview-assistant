
import json
from typing import Any, Dict, List

from app.db.redis import redis_client


class MemoryService:

    def __init__(self, max_messages: int = 10) -> None:
        self.max_messages = max_messages

    def get_history(
        self,
        session_id: str
    ) -> List[Dict[str, str]]:

        key = f"chat:{session_id}"

        history = redis_client.get(key)

        return json.loads(history) if history else []

    def save_message(
        self,
        session_id: str,
        role: str,
        content: str
    ) -> None:

        key = f"chat:{session_id}"

        history = self.get_history(session_id)

        history.append({
            "role": role,
            "content": content
        })

        history = history[-self.max_messages:]

        redis_client.setex(
            key,
            86400,
            json.dumps(history)
        )

    def get_pending_booking(
        self,
        session_id: str
    ) -> Dict[str, Any]:

        value = redis_client.get(
            f"booking:{session_id}"
        )

        return json.loads(value) if value else {}

    def save_pending_booking(
        self,
        session_id: str,
        booking: Dict[str, Any]
    ) -> None:

        redis_client.setex(
            f"booking:{session_id}",
            1800,
            json.dumps(booking)
        )

    def clear_pending_booking(
        self,
        session_id: str
    ) -> None:

        redis_client.delete(
            f"booking:{session_id}"
        )


memory_service = MemoryService()
