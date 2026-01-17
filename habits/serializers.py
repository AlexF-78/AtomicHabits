from rest_framework import serializers

from .models import Habit


class HabitSerializer(serializers.ModelSerializer):
    """
    Основной сериализатор для привычек.

    Обеспечивает полный CRUD функционал с автоматическим определением
    пользователя и кастомизацией вывода данных.

    Особенности:
    - Автоматическое определение текущего пользователя
    - Полная валидация через модель Habit
    - Динамическое скрытие пользователя для публичных привычек
    - Расширенное отображение связанных привычек
    """

    # Скрытое поле пользователя (автоматически устанавливается текущий пользователь)
    user = serializers.HiddenField(default=serializers.CurrentUserDefault())

    class Meta:
        model = Habit
        fields = [
            "id",
            "user",
            "place",
            "time",
            "action",
            "is_pleasant",
            "related_habit",
            "periodicity",
            "reward",
            "duration",
            "is_public",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    def validate(self, data):
        """
        Валидация данных с использованием бизнес-логики модели.

        Args:
            data: Данные для валидации

        Returns:
            dict: Валидированные данные

        Raises:
            serializers.ValidationError: При нарушении бизнес-правил
        """
        # Создание временного экземпляра для валидации
        instance = Habit(**data)
        # Применение кастомной валидации из модели
        instance.clean()
        return data

    def to_representation(self, instance):
        """
        Кастомизация вывода данных привычки.

        Args:
            instance: Объект Habit для сериализации

        Returns:
            dict: Сериализованные данные с кастомизацией
        """
        # Базовое представление
        representation = super().to_representation(instance)

        # Получаем контекст запроса
        request = self.context.get("request")
        # Безопасность: скрываем пользователя для публичных привычек,
        # если запрос делает не владелец
        if request and instance.is_public and request.user != instance.user:
            representation.pop("user", None)

        # Если есть связанная привычка, показать её действие
        if instance.related_habit:
            representation["related_habit"] = {
                "id": instance.related_habit.id,
                "action": instance.related_habit.action,
                "is_pleasant": instance.related_habit.is_pleasant,
            }

        return representation


class PublicHabitSerializer(serializers.ModelSerializer):
    """Сериализатор для публичных привычек (только чтение)"""

    class Meta:
        model = Habit
        fields = ["id", "place", "time", "action", "periodicity", "duration"]
        read_only_fields = fields
