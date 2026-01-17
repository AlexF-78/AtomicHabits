from django.urls import path

from .views import SetTelegramChatIdView

app_name = "telegram_bot"

urlpatterns = [
    path(
        "set-telegram-chat-id/",
        SetTelegramChatIdView.as_view(),
        name="set_telegram_chat_id",
    ),
]
