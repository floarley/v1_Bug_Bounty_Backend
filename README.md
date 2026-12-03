# Bug Bounty Platform API

API для платформы bug bounty

## Стек

- **FastAPI**
- **SQLAlchemy 2.0**
- **PostgreSQL** + **asyncpg**
- **Pydantic 2.0**
- **PyJWT**
- **pwdlib**

## Роли пользователей

| Роль | Описание |

| `hunter` | Ищет уязвимости, отправляет отчёты |
| `triager` | Обрабатывает отчёты, назначает награды |
| `vendor` | Владелец программы, нанимает триажеров |
| `support` | Модерация программ |
| `arbitr` | Рассматривает апелляции |
| `admin` | Полный доступ |


Ключи в проэкте `SECRET_KEY` нигде не используются и являются тестовыми.


## Эндпоинты

### Аутентификация (`/auth`)

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/auth/register` | Регистрация |
| POST | `/auth/login` | Вход, получение JWT |
| GET | `/auth/profile/top` | Топ хантеров |
| GET | `/auth/profile/{id}` | Профиль пользователя |

### Программы (`/programs`)

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/programs` | Создать программу (vendor) |
| PATCH | `/programs/{id}/verify` | Верифицировать (support/admin) |
| GET | `/programs` | Список активных программ |
| GET | `/programs/{id}` | Детали программы |

### Приглашения (`/invites`)

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/programs/{id}/invites` | Пригласить триажера (vendor) |
| PATCH | `/invites/{id}` | Ответить на приглашение (triager) |
| GET | `/invites` | Входящие приглашения (triager) |

### Отчёты

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/programs/{id}/bug-report` | Создать отчёт (hunter) |
| GET | `/programs/{program_id}/bug-reports` | Отчёты программы |
| GET | `/bug-reports/my` | Мои отчёты (hunter) |
| GET | `/bug-reports/{id}` | Детали отчёта |
| PATCH | `/bug-reports/{id}/triage` | Триаж отчёта |
| POST | `/bug-reports/{id}/comments` | Добавить комментарий |
| GET | `/bug-reports/{id}/comments` | Комментарии к отчёту |


### Про запуск

1. Клонируйте репозиторий
2. Создайте `.env`
3. Запустите бд в docker с помощью команды: `docker compose up -d`
4. Создайте окружение и установите зависимости
5. Запустите сам сервер командой: `uvicorn src.main:app --reload`