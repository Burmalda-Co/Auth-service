# Auth service

Отдельный сервис аутентификации: Django + DRF + SimpleJWT + drf-spectacular.
Кастомная модель `users.User` (наследник `AbstractUser`, уникальный email).

## Запуск
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
python manage.py test
```

## Документация
- Swagger UI: http://127.0.0.1:8000/api/docs/
- ReDoc: http://127.0.0.1:8000/api/redoc/
- OpenAPI: http://127.0.0.1:8000/api/schema/

Swagger UI отдаётся локально (drf-spectacular-sidecar), доступ к CDN не нужен.

## Эндпоинты (`/api/auth/`)
| Метод | URL | Тело | Описание |
|---|---|---|---|
| POST | `register/` | username, email, password, password2 | регистрация → access + refresh + user |
| POST | `login/` | username, password | access + refresh + user |
| POST | `refresh/` | refresh | новая пара токенов, старый refresh отзывается |
| POST | `logout/` | refresh (+ `Authorization: Bearer <access>`) | refresh в blacklist, 204 |

Access живёт 15 минут, refresh — 7 дней. Чтобы вызвать `logout` из Swagger: выполните `login`,
нажмите **Authorize** и вставьте access-токен (без `Bearer`).
