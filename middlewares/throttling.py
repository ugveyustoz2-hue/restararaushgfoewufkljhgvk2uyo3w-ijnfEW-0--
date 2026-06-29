from typing import Callable, Awaitable, Any
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject
from cachetools import TTLCache

class ThrottlingMiddleware(BaseMiddleware):
    def __init__(self, rate: float = 0.5):
        super().__init__()
        self.cache = TTLCache(maxsize=10000, ttl=rate)

    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict], Awaitable[Any]],
        event: TelegramObject,
        data: dict
    ) -> Any:
        user = getattr(event, "from_user", None)
        if user:
            user_id = user.id
            if user_id in self.cache:
                # Silently ignore spam messages
                return
            self.cache[user_id] = True
        return await handler(event, data)
