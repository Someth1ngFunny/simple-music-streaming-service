# simple-music-streaming-service

## Описание

Проект представляет из себя систему для стриминга музыки. В системе обеспечивается поддержание двух ролей: user и admin. Система аутентификации реализована через сессионное управление, позволяющее контролировать активные сессии пользователя в различных браузерах. Хранение данных реализовано в реляционной СУБД Postgres, хранение сессий реализовано в нереляционной СУБД Redis, хранение файлов реализованно в системе S3 - Minio.

Вся необходимая инфомрация для ознакомления с проектом содержится в файлах корневой директории `/docs`.

### Предметная область

Система должна обеспечивать систему, предоставляющую услуги прослушивания музыки, а также её загрузки и редактирования. Система должна поддерживать аутентификацию и авторизацию, а также иметь возможностьу управлять сессиями пользователей.

---

## Данные

`users` - таблица, описывающая пользователя: данные профиля, его роль в системе;
`playlists` - таблица, описывающая наборы, объединяющие в себе выбранные пользователем произведения;

`arists` - таблица, описывающая исполнителей;
`albums` - таблица, описывающая альбомы исполнителей;
`tracks` - таблица, описывающая сущность произведения исполнителя;
`genres` - таблица, описывающая сущность жанров музыки;

`files` - таблица, описывающая сущность, хранящуюся в S3 хранилище;

`track_files` - вспомогательная таблица для создания связи Many-to-Many двух таблиц: `tracks` и `files`;
`track_genres` - вспомогательная таблица для создания связи Many-to-Many двух таблиц: `tracks` и `genres`;
`playlist_tracks` - вспомогательная таблица для создания связи Many-to-Many двух таблиц: `playlists` и `tracks`;
`track_artists` - вспомогательная таблица для создания связи Many-to-Many двух таблиц: `tracks` и `artists`;

`alembic_version` - вспомогательная таблица для хранения версий применнённых миграций.

---

## Пользовательские роли

User - роль "пользователь". Данная роль обладает возможностью изменять свои собственные данные профиля, а также запрашивать прослушивание музыки у системы.

Admin - роль "администратор". Данная роль обаладет возможностью создавать сущности, описывающие музыку, а также связанные с ней сущности: исполнители, альбомы, жанры.

---

## UI / API

### Backend API

Список "API endpoints":

- `/me`: `GET`, `PATCH`
- `/auth/register`: `GET`, `PATCH`
- `/auth/sessions`: `GET`, `POST`, `DELETE`
- `/auth/sessions/current`: `DELETE`
- `/auth/sessions/{id}`: `DELETE`
- `/auth/password`: `PUT`
- `/auth/account`: `DELETE`
- `/tracks`: `GET`, `POST`
- `/tracks/{id}`: `GET`, `PATCH`, `DELETE`
- `/tracks/{id}/image`: `PUT`, `DELETE`
- `/tracks/{id}/stream`: `GET`
- `/playlists`: `GET`, `POST`
- `/playlists/{id}`: `GET`, `PATCH`, `DELETE`
- `/playlists/{id}/tracks`: `POST`
- `/playlists/{id}/tracks/{id}`: `DELETE`
- `/genres`: `GET`, `POST`
- `/genres/{id}`: `GET`, `PATCH`, `DELETE`
- `/artists`: `GET`, `PATCH`, `DELETE`
- `/artists/{id}`: `GET`, `PATCH`, `DELETE`
- `/artists/{id}/image`: `PUT`, `DELETE`
- `/albums`: `GET`, `POST`
- `/albums/{id}`: `GET`, `PATCH`, `DELETE`
- `/albums/{id}/image`: `PUT`, `DELETE`

### Frontend UI

#### page `/account`

Страница, предоставляющая UI для просмотра и изменения данных таблицы `user` - конкретного авторизованного пользователя.

#### page `/admin`

Страница, предоставляющая UI для работы с базой данных: создание, удаление сущностей таблиц `tracks`, `artists`, `albums`, `genres`, а также для создания связи между этими сущностями.

#### page `/albums`

Страница, предоставляющая UI для просмотра сущностей таблицы `albums`.

#### page `/albums/[id]`

Страница, предоставляющая UI для просмотра конкретной сущности таблицы `albums`, а также связанных с ней сущностей таблицы `tracks`.

#### page `/atists`

Страница, предоставляющая UI для просмотра сущностей таблицы `artists`.

#### page `/atists/[id]`

Страница, предоставляющая UI для просмотра конкретной сущности таблицы `artists`, а также связанных с ней сущностей таблиц `albums` и `tracks`.

#### page `/login`

Страница, предоставляющая UI для работы с системой создания сессий (т.е. записей сессии в Redis).

#### page `/register`

Страница, предоставляющая UI для создания сущностей таблицы `users` и сессии для новой созданной сущности.

#### page `/playlists`

Страница, предоставляющая UI для просмотра сущностей таблицы `playlists`, связанных с текущей авторизованной сущностью таблицы `user`.

#### page `/playlists/[id]`

Страница, предоставляющая UI для просмотра и изменения конкретной сущности таблицы `playlists`, а также связанных с ней сущностей таблицы `tracks`.

---

## Технологии разработки

Вспомогательные: Git, Docker.

### backend

ЯП: Python;
Фреймворк: FastAPI;
Хранилища данных: Postgres, Redis, Minio;
Библиотеки: SQLAlchemy, Alembic, Pydantic, Mutagen;

### frontend

ЯП: JS;
Фреймворк: NextJS.

---

## Тестирование

Система покрыта набором из unit-тестов для проверки корректности работы функций программы.

---

## Installation

```bash
git clone https://github.com/Someth1ngFunny/simple-music-streaming-service.git
```

```bash
cd simple-music-streaming-service
```

Create .env file accroding to .env.example template

```bash
cp .env.example .env
```

Edit .env variables as you like. After that build and start the project:

```bash
docker compose --env-file .env up -d
```

If you want to edit config of `backend/` behaviour, then you need to create .env file accroding to inner .env.example template:

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` file as you like. After that build and start the project:

```bash
docker compose --env-file .env up -d
```

---

## Docs

All the the docs about the project can be found inside `docs/` folder.

The User flow:

![user flow](./docs/user_flow.png)

The DB diagram:

![db diagram](./docs/db_diagram.png)
