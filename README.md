# simple-music-streaming-service

Вся необходимая инфомрация для ознакомления с проектом содержится в файлах корневой директории `/docs`.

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
