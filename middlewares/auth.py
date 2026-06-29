from typing import Callable, Awaitable, Any
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery
from database.crud import get_user

class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[TelegramObject, dict], Awaitable[Any]],
        event: TelegramObject,
        data: dict
    ) -> Any:
        user = getattr(event, "from_user", None)
        if user:
            db_user = await get_user(user.id)
            if db_user:
                if db_user.get("is_blocked") == 1:
                    if isinstance(event, Message):
                        await event.answer("⛔ Siz botdan bloklangansiz. / Вы заблокированы. / You are blocked.")
                    elif isinstance(event, CallbackQuery):
                        await event.answer("⛔ Bloklangansiz.", show_alert=True)
                    return
                data["db_user"] = db_user
            else:
                data["db_user"] = None
        return await handler(event, data)
