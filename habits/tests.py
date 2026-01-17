from datetime import time

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from habits.validators import PeriodicityValidator, RelatedHabitRewardValidator

from .models import Habit

# Получение модели пользователя
User = get_user_model()


class BaseHabitTest:
    """Базовый класс для тестов привычек с общими настройками."""

    @classmethod
    def setUpTestData(cls):
        """Настройка тестовых данных для всех тестов."""
        cls.user = User.objects.create_user(
            email="test@example.com",
            password="Test123456",
            first_name="Test",
            last_name="User",
        )

        # Базовые данные для создания привычки
        cls.habit_data = {
            "place": "Дома",
            "time": "08:00:00",
            "action": "Пить воду",
            "is_pleasant": False,
            "periodicity": 1,
            "duration": 60,
            "is_public": False,
        }


class HabitModelTest(BaseHabitTest, TestCase):
    """Тесты модели Habit."""

    def test_create_habit(self):
        """Тест создания привычки."""
        habit = Habit.objects.create(
            user=self.user,
            place="Дома",
            time=time(8, 0),
            action="Пить воду",
            periodicity=1,
            duration=60,
            is_public=False,
        )

        self.assertEqual(habit.action, "Пить воду")
        self.assertEqual(habit.place, "Дома")
        self.assertEqual(habit.periodicity, 1)
        self.assertEqual(habit.duration, 60)
        self.assertFalse(habit.is_public)
        self.assertEqual(str(habit), f"{self.user.email}: Пить воду")

    def test_habit_duration_validator(self):
        """Тест валидатора длительности (не более 120 секунд)."""
        habit = Habit(
            user=self.user,
            place="Дома",
            time=time(8, 0),
            action="Тест",
            periodicity=1,
            duration=180,  # Больше 120 - должно вызвать ошибку
            is_public=False,
        )

        with self.assertRaises(Exception):
            habit.full_clean()

    def test_habit_periodicity_validator(self):
        """Тест валидатора периодичности (1-7 дней)."""
        # Тест: периодичность меньше 1
        habit = Habit(
            user=self.user,
            place="Дома",
            time=time(8, 0),
            action="Тест",
            periodicity=0,  # Меньше 1
            duration=60,
            is_public=False,
        )

        with self.assertRaises(Exception):
            habit.full_clean()

        # Тест: периодичность больше 7
        habit.periodicity = 8

        with self.assertRaises(Exception):
            habit.full_clean()

    def test_habit_auto_timestamps(self):
        """Тест автоматического заполнения временных меток."""
        habit = Habit.objects.create(
            user=self.user,
            place="Офис",
            time=time(12, 0),
            action="Обед",
            periodicity=1,
            duration=30,
        )

        self.assertIsNotNone(habit.created_at)
        self.assertIsNotNone(habit.updated_at)

        # Проверяем, что разница менее 1 секунды
        time_difference = abs((habit.updated_at - habit.created_at).total_seconds())
        self.assertLess(time_difference, 1.0)


class HabitAPITest(BaseHabitTest, APITestCase):
    """Тесты API привычек (CRUD)."""

    def setUp(self):
        """Дополнительная настройка перед каждым тестом."""
        super().setUp()
        self.client.force_authenticate(user=self.user)

        # Создаем тестовую привычку
        self.habit = Habit.objects.create(
            user=self.user,
            place="Парк",
            time=time(9, 0),
            action="Бег",
            periodicity=2,
            duration=120,
            is_public=True,
        )

    def test_create_habit(self):
        """Тест создания привычки (CREATE)."""
        url = reverse("habits-list")
        response = self.client.post(url, self.habit_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["action"], "Пить воду")
        self.assertEqual(response.data["periodicity"], 1)
        self.assertEqual(response.data["duration"], 60)
        self.assertFalse(response.data["is_public"])

    def test_get_habits_list(self):
        """Тест получения списка привычек (READ list)."""
        url = reverse("habits-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["action"], "Бег")

    def test_get_habit_detail(self):
        """Тест получения деталей привычки (READ detail)."""
        url = reverse("habits-detail", args=[self.habit.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["action"], "Бег")
        self.assertEqual(response.data["periodicity"], 2)

    def test_update_habit(self):
        """Тест обновления привычки (UPDATE)."""
        url = reverse("habits-detail", args=[self.habit.id])
        update_data = {"action": "Бег трусцой", "duration": 90}

        response = self.client.patch(url, update_data, format="json")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["action"], "Бег трусцой")
        self.assertEqual(response.data["duration"], 90)

        # Проверяем в базе
        self.habit.refresh_from_db()
        self.assertEqual(self.habit.action, "Бег трусцой")
        self.assertEqual(self.habit.duration, 90)

    def test_delete_habit(self):
        """Тест удаления привычки (DELETE)."""
        url = reverse("habits-detail", args=[self.habit.id])

        response = self.client.delete(url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Habit.objects.filter(id=self.habit.id).exists())

    def test_unauthenticated_access(self):
        """Тест доступа без аутентификации."""
        self.client.force_authenticate(user=None)

        url = reverse("habits-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_habit_validation_api(self):
        """Тест валидации через API."""
        url = reverse("habits-list")

        # Тест: длительность больше 120 секунд
        invalid_data = self.habit_data.copy()
        invalid_data["duration"] = 180

        response = self.client.post(url, invalid_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        # Тест: периодичность вне диапазона
        invalid_data = self.habit_data.copy()
        invalid_data["duration"] = 60
        invalid_data["periodicity"] = 0

        response = self.client.post(url, invalid_data, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_habit_not_found(self):
        """Тест получения несуществующей привычки."""
        # Создаем и удаляем привычку, чтобы получить несуществующий ID
        habit = Habit.objects.create(
            user=self.user,
            place="Тест",
            time=time(10, 0),
            action="Тест",
            periodicity=1,
            duration=30,
        )
        habit_id = habit.id
        habit.delete()

        url = reverse("habits-detail", args=[habit_id])
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class PublicHabitAPITest(BaseHabitTest, APITestCase):
    """Тесты публичных привычек."""

    def setUp(self):
        """Дополнительная настройка перед каждым тестом."""
        super().setUp()

        # Создаем публичную привычку
        self.public_habit = Habit.objects.create(
            user=self.user,
            place="Парк",
            time=time(9, 0),
            action="Бег",
            periodicity=1,
            duration=120,
            is_public=True,
        )

        # Создаем приватную привычку
        self.private_habit = Habit.objects.create(
            user=self.user,
            place="Дома",
            time=time(10, 0),
            action="Чтение",
            periodicity=1,
            duration=60,
            is_public=False,
        )

    def test_public_habits_list(self):
        """Тест получения списка публичных привычек."""
        url = reverse("public-habits-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Должна быть только публичная привычка
        results = response.data["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["action"], "Бег")

    def test_public_habits_detail(self):
        """Тест получения деталей публичной привычки."""
        url = reverse("public-habits-detail", args=[self.public_habit.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["action"], "Бег")

    def test_private_habit_not_in_public_list(self):
        """Тест, что приватная привычка не входит в публичный список."""
        url = reverse("public-habits-list")
        response = self.client.get(url)

        results = response.data["results"]
        habit_actions = [habit["action"] for habit in results]

        self.assertIn("Бег", habit_actions)
        self.assertNotIn("Чтение", habit_actions)


class ValidatorsTest(TestCase):
    """Тесты кастомных валидаторов."""

    def test_periodicity_validator_valid_values(self):
        """Тест валидатора периодичности с валидными значениями."""
        validator = PeriodicityValidator()

        valid_values = [1, 2, 3, 4, 5, 6, 7, "1", "7", "3"]

        for value in valid_values:
            with self.subTest(value=value):
                try:
                    validator(value)
                except ValidationError:
                    self.fail(
                        f"PeriodicityValidator raised ValidationError for valid value: {value}"
                    )

    def test_periodicity_validator_invalid_values(self):
        """Тест валидатора периодичности с невалидными значениями."""
        validator = PeriodicityValidator()

        invalid_cases = [
            (0, "меньше 1"),
            (8, "больше 7"),
            (10, "больше 7"),
            (-1, "отрицательное"),
            ("abc", "не число"),
            ("", "пустая строка"),
            (None, "None"),
            ("1.5", "дробное"),
        ]

        for value, description in invalid_cases:
            with self.subTest(value=value, description=description):
                with self.assertRaises(ValidationError) as context:
                    validator(value)

                # Проверяем что ошибка связана с полем periodicity
                error_message = str(context.exception)
                self.assertIn("periodicity", error_message.lower())

    def test_related_habit_reward_validator(self):
        """Тест валидатора связанной привычки и вознаграждения."""
        validator = RelatedHabitRewardValidator()

        # Тест: оба поля заполнены - ошибка
        with self.assertRaises(ValidationError) as context:
            validator({"related_habit": "habit", "reward": "reward"})

        error = context.exception
        self.assertIn("related_habit", str(error))
        self.assertIn("reward", str(error))

        # Тест: только одно поле - OK
        try:
            validator({"related_habit": "habit", "reward": None})
            validator({"related_habit": None, "reward": "reward"})
            validator({"related_habit": None, "reward": None})
        except ValidationError:
            self.fail(
                "RelatedHabitRewardValidator raised ValidationError for valid cases"
            )
