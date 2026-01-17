from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class UserTelegramTest(APITestCase):
    """Тесты для Telegram chat_id пользователя"""

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="Test123456",
            first_name="Test",
            last_name="User",
        )
        self.client.force_authenticate(user=self.user)

    def test_set_telegram_chat_id(self):
        """Тест установки telegram_chat_id"""
        url = reverse("telegram_bot:set_telegram_chat_id")
        data = {"telegram_chat_id": "123456789"}

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["telegram_chat_id"], "123456789")
        self.assertEqual(response.data["email"], "test@example.com")

        # Проверяем в базе
        self.user.refresh_from_db()
        self.assertEqual(self.user.telegram_chat_id, "123456789")

    def test_set_telegram_chat_id_required(self):
        """Тест что telegram_chat_id обязателен"""
        url = reverse("telegram_bot:set_telegram_chat_id")
        data = {}  # Пустой запрос

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("telegram_chat_id", response.data["error"])

    def test_unauthenticated_set_telegram_chat_id(self):
        """Тест, что неавторизованный пользователь не может установить chat_id"""
        self.client.force_authenticate(user=None)

        url = reverse("telegram_bot:set_telegram_chat_id")
        data = {"telegram_chat_id": "123456789"}

        response = self.client.post(url, data, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
