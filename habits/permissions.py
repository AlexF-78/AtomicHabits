from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Разрешение, позволяющее редактировать объект только его владельцу.

    Правила доступа:
    - GET, HEAD, OPTIONS: разрешены всем (даже анонимным пользователям для публичных привычек)
    - POST, PUT, PATCH, DELETE: разрешены только владельцу объекта
    """

    def has_object_permission(self, request, view, obj):
        """
        Проверка прав доступа к конкретному объекту.

        Args:
            request: Объект запроса
            view: Представление, обрабатывающее запрос
            obj: Объект, к которому проверяется доступ

        Returns:
            bool: True если доступ разрешен, False если запрещен
        """
        # Разрешает чтение для безопасных методов (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True

        # Разрешаем запись (изменение/удаление) только владельцу объекта
        return obj.user == request.user
