from datetime import time
from unittest.mock import MagicMock, patch

import requests
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from habits.models import Habit
from telegram_bot.tasks import (
    check_and_send_habit_reminders,
    send_habit_reminder,
    send_telegram_message,
)

User = get_user_model()


class TelegramAPITest(APITestCase):
    """Тесты для Telegram API"""

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="Test123456",
            first_name="Test",
            last_name="User",
        )
        self.client.force_authenticate(user=self.user)

        self.telegram_url = reverse("telegram_bot:set_telegram_chat_id")
        self.valid_data = {"telegram_chat_id": "123456789"}

    def test_set_telegram_chat_id_success(self):
        """Тест успешной установки telegram_chat_id"""
        with patch("telegram_bot.views.send_telegram_test_message.delay") as mock_task:
            response = self.client.post(
                self.telegram_url, self.valid_data, format="json"
            )

            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertEqual(response.data["telegram_chat_id"], "123456789")
            self.assertEqual(response.data["email"], "test@example.com")

            # Проверяем что задача была вызвана
            mock_task.assert_called_once_with("123456789")

            # Проверяем что chat_id сохранен в базе
            self.user.refresh_from_db()
            self.assertEqual(self.user.telegram_chat_id, "123456789")

    def test_set_telegram_chat_id_missing(self):
        """Тест запроса без telegram_chat_id"""
        response = self.client.post(self.telegram_url, {}, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)
        self.assertIn("telegram_chat_id", response.data["error"])

    def test_set_telegram_chat_id_empty(self):
        """Тест запроса с пустым telegram_chat_id"""
        response = self.client.post(
            self.telegram_url, {"telegram_chat_id": ""}, format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("error", response.data)

    def test_unauthenticated_access(self):
        """Тест, что неавторизованный пользователь не может установить chat_id"""
        self.client.force_authenticate(user=None)

        response = self.client.post(self.telegram_url, self.valid_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_update_existing_chat_id(self):
        """Тест обновления существующего chat_id"""
        # Сначала устанавливаем chat_id
        self.user.telegram_chat_id = "111111111"
        self.user.save()

        # Обновляем на новый
        with patch("telegram_bot.views.send_telegram_test_message.delay") as mock_task:
            response = self.client.post(
                self.telegram_url, {"telegram_chat_id": "222222222"}, format="json"
            )

            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertEqual(response.data["telegram_chat_id"], "222222222")

            # Проверяем обновление в базе
            self.user.refresh_from_db()
            self.assertEqual(self.user.telegram_chat_id, "222222222")

            # Проверяем что задача была вызвана
            mock_task.assert_called_once_with("222222222")

    def test_telegram_chat_id_must_be_digits_only(self):
        """Тест валидации формата chat_id."""

        # Проверяем невалидные значения
        response = self.client.post(
            self.telegram_url, {"telegram_chat_id": "abc123"}, format="json"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Проверяем валидное значение
        with patch("telegram_bot.views.send_telegram_test_message.delay"):
            response = self.client.post(
                self.telegram_url, {"telegram_chat_id": "123456789"}, format="json"
            )
            self.assertEqual(response.status_code, status.HTTP_200_OK)


class TelegramTasksTest(TestCase):
    """Тесты для задач Telegram"""

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="Test123456",
            telegram_chat_id="123456789",
        )

    @patch("telegram_bot.tasks.requests.post")
    def test_send_telegram_message_success(self, mock_post):
        """Тест успешной отправки сообщения в Telegram"""

        # Настраиваем mock
        mock_response = mock_post.return_value
        mock_response.status_code = 200
        mock_response.raise_for_status = lambda: None

        # Вызываем функцию
        success = send_telegram_message("123456789", "Test message")

        # Проверяем
        self.assertTrue(success)
        mock_post.assert_called_once()

    @patch("telegram_bot.tasks.requests.post")
    def test_send_telegram_message_failure(self, mock_post):
        """Тест неудачной отправки сообщения в Telegram"""

        # Настраиваем mock для вызова исключения
        mock_post.side_effect = Exception("Network error")

        # Вызываем функцию
        success = send_telegram_message("123456789", "Test message")

        # Проверяем
        self.assertFalse(success)

    def test_send_telegram_message_no_token(self):
        """Тест отправки сообщения без токена"""

        with override_settings(TELEGRAM_BOT_TOKEN=None):
            success = send_telegram_message("123456789", "Test message")
            self.assertFalse(success)


class TelegramTasksDetailedTest(TestCase):
    """Детальные тесты для задач Telegram"""

    def setUp(self):
        self.user = User.objects.create_user(
            email="test@example.com",
            password="Test123456",
            telegram_chat_id="123456789",
        )

        self.habit = Habit.objects.create(
            user=self.user,
            place="Дома",
            time=time(10, 30),
            action="Тестовая привычка",
            periodicity=1,
            duration=60,
            is_public=False,
        )

    @patch("telegram_bot.tasks.requests.post")
    def test_send_telegram_message_success_detailed(self, mock_post):
        """Детальный тест успешной отправки сообщения"""

        # Настраиваем mock
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        # Вызываем функцию
        success = send_telegram_message("123456789", "Test message")

        # Проверяем
        self.assertTrue(success)
        mock_post.assert_called_once()

        # Проверяем URL и данные
        call_args = mock_post.call_args
        self.assertIn("api.telegram.org", call_args[0][0])
        self.assertEqual(call_args[1]["json"]["chat_id"], "123456789")
        self.assertEqual(call_args[1]["json"]["text"], "Test message")

    @patch("telegram_bot.tasks.requests.post")
    def test_send_habit_reminder_success(self, mock_post):
        """Тест отправки напоминания о привычке"""

        # Настраиваем mock
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        # Вызываем функцию
        success = send_habit_reminder(self.habit.id)

        # Проверяем
        self.assertTrue(success)

    @patch("telegram_bot.tasks.requests.post")
    def test_send_habit_reminder_no_chat_id(self, mock_post):
        """Тест отправки напоминания без chat_id"""

        # Убираем chat_id у пользователя
        self.user.telegram_chat_id = None
        self.user.save()

        # Вызываем функцию
        success = send_habit_reminder(self.habit.id)

        # Проверяем
        self.assertFalse(success)
        mock_post.assert_not_called()

    @patch("telegram_bot.tasks.requests.post")
    def test_send_habit_reminder_habit_not_found(self, mock_post):
        """Тест отправки напоминания для несуществующей привычки"""

        # Вызываем функцию с несуществующим ID
        success = send_habit_reminder(9999)

        # Проверяем
        self.assertFalse(success)
        mock_post.assert_not_called()

    @patch("telegram_bot.tasks.requests.post")
    def test_check_and_send_habit_reminders(self, mock_post):
        """Тест периодической проверки привычек"""

        # Настраиваем mock
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.raise_for_status = MagicMock()
        mock_post.return_value = mock_response

        # Меняем время привычки на текущее
        now = timezone.localtime(timezone.now())
        self.habit.time = now.time()
        self.habit.save()

        # Вызываем функцию
        result = check_and_send_habit_reminders()

        # Проверяем
        self.assertIn("Запланировано", result)

    def test_send_telegram_message_timeout(self):
        """Тест таймаута при отправке сообщения"""

        with patch("telegram_bot.tasks.requests.post") as mock_post:
            mock_post.side_effect = requests.exceptions.Timeout()

            success = send_telegram_message("123456789", "Test message")
            self.assertFalse(success)

    def test_send_telegram_message_connection_error(self):
        """Тест ошибки соединения"""

        with patch("telegram_bot.tasks.requests.post") as mock_post:
            mock_post.side_effect = requests.exceptions.ConnectionError()

            success = send_telegram_message("123456789", "Test message")
            self.assertFalse(success)
