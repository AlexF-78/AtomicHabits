from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """
    Кастомный менеджер пользователей для работы с email вместо username.

    Переопределяет стандартные методы создания пользователей для использования
    email в качестве основного идентификатора.
    """

    def create_user(self, email, password=None, **extra_fields):
        """
        Создает и сохраняет обычного пользователя с указанным email и паролем.

        Args:
            email: Email адрес пользователя (уникальный идентификатор)
            password: Пароль пользователя
            **extra_fields: Дополнительные поля пользователя

        Returns:
            User: Созданный объект пользователя

        Raises:
            ValueError: Если email не указан
        """
        if not email:
            raise ValueError("Необходимо указать email")

        # Нормализация email (приведение к нижнему регистру)
        email = self.normalize_email(email)

        # Создание пользователя
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Создает и сохраняет суперпользователя с указанным email и паролем.

        Args:
            email: Email адрес суперпользователя
            password: Пароль суперпользователя
            **extra_fields: Дополнительные поля пользователя

        Returns:
            User: Созданный объект суперпользователя

        Raises:
            ValueError: Если не установлены флаги is_staff или is_superuser
        """
        # Установка флагов для суперпользователя
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        # Валидация флагов
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Кастомная модель пользователя с email в качестве уникального идентификатора.

    Заменяет стандартное поле username на email и добавляет дополнительные поля
    для интеграции с Telegram и хранения контактной информации.

    Attributes:
        email: Уникальный email адрес (используется для аутентификации)
        telegram_chat_id: Идентификатор чата Telegram для уведомлений
        phone: Номер телефона пользователя
        first_name: Имя пользователя
        last_name: Фамилия пользователя
        is_active: Флаг активности аккаунта
        is_staff: Флаг доступа к административной панели
        date_joined: Дата регистрации
    """

    # Убираем стандартное поле username
    username = None

    # Основной идентификатор - email
    email = models.EmailField("email address", unique=True)
    telegram_chat_id = models.CharField(
        max_length=100, blank=True, null=True, verbose_name="Telegram Chat ID"
    )
    phone = models.CharField(
        max_length=20, blank=True, null=True, verbose_name="Телефон"
    )

    USERNAME_FIELD = "email"  # Используем email для аутентификации
    REQUIRED_FIELDS = []  # Убираем username из required fields

    objects = UserManager()

    class Meta:
        """Мета-класс для настройки отображения модели."""

        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"

    def __str__(self):
        return self.email
