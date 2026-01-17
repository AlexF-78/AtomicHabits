from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import HabitViewSet, PublicHabitViewSet

# Инициализация роутера для автоматической генерации URL
router = DefaultRouter()

# Регистрация ViewSet'ов с соответствующими префиксами
router.register(r"habits", HabitViewSet, basename="habits")
router.register(r"public-habits", PublicHabitViewSet, basename="public-habits")

# Основные URL patterns приложения
urlpatterns = [
    path("", include(router.urls)),
]
