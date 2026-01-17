from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .tasks import send_telegram_test_message


class SetTelegramChatIdView(APIView):
    """
    API для сохранения Telegram chat_id пользователя.

    Параметры:
    - telegram_chat_id (string, required): ID чата Telegram пользователя

    Пример запроса:
    {
        "telegram_chat_id": "123456789"
    }
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        """Сохраняет telegram_chat_id для текущего пользователя."""
        # Получаем текущего пользователя из запроса
        user = request.user

        # Извлекаем chat_id из данных запроса
        telegram_chat_id = request.data.get("telegram_chat_id")

        # Проверка, что chat_id предоставлен
        if not telegram_chat_id:
            return Response(
                {"error": "telegram_chat_id обязателен"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Проверка формата chat_id
        if not str(telegram_chat_id).isdigit():
            return Response(
                {"error": "telegram_chat_id должен содержать только цифры"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Сохраняем chat_id в профиль пользователя
        user.telegram_chat_id = telegram_chat_id
        user.save(update_fields=["telegram_chat_id"])

        # Асинхронно отправляем тестовое сообщение для подтверждения
        send_telegram_test_message.delay(telegram_chat_id)

        return Response(
            {
                "message": "Telegram chat_id успешно сохранен",
                "telegram_chat_id": telegram_chat_id,
                "email": user.email,
            },
            status=status.HTTP_200_OK,
        )
