# CheckYourServ
A web app that lets you check the status of Minecraft servers: your own, your favorites, and other

The web app is available here : https://checkyourserv.guenks-serveur.fr/

## Tech stack

- **Frontend:** Vue.js (served by Nginx in production)
- **Backend:** Python FastAPI
- **Database:** SQLite (stored in an external volume)
- **Deployment:** Docker Compose

## External Tools (for extra points)

- [McServerStatus API](https://api.mcsrvstat.us/) main API to get minecraft server's information

# Local Deployment (Docker)

## Prerequisites

- [Docker Engine](https://docs.docker.com/engine/install/) with the Docker Compose plugin


## Project structure

```
CheckYourServ/
├── docker-compose.yml
├── .env                # your secrets (not versioned)
├── .env.example        # template
├── data/               # SQLite database (not versioned)
├── backend/
│   ├── Dockerfile
│   └── ...
└── frontend/
    ├── Dockerfile
    ├── nginx.conf
    └── ...
```

## Setup

1. Clone the repository:

```bash
git clone https://github.com/Guenks/CheckYourServ
cd CheckYourServ
```

2. Create the environment file:

```bash
cp .env.example .env
```

3. Edit `.env` and set a real secret key:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

| Variable        | Description                                                                 |
| --------------- | --------------------------------------------------------------------------- |
| `SECRET_KEY`    | Secret used to sign JWT tokens. **Required.** Never commit it.              |
| `DATABASE_PATH` | Path of the SQLite file inside the container. Keep `/data/app.db`.          |
| `CORS_ORIGINS`  | Allowed CORS origins (comma-separated). Only useful for local development. |

4. Create the folder that will hold the database:

```bash
mkdir -p data
```

## Run

```bash
docker compose up --build -d
```

The app is available at **http://localhost:8080**.

Nginx serves the frontend and forwards every `/api/` request to the backend container, so the browser only talks to a single origin.


# Development mod

The backend needs a `SECRET_KEY` environment variable (used to sign JWT tokens):
```bash
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
```

```bash
#Terminal 1 in frontend files
npm run dev
```

```bash
#Terminal 2 in backend files
uvicorn main:app --reload #NEED TO BE IN VENV!
```

Without `DATABASE_PATH`, the backend uses a local `app.db` file.

## Linters 

### Backend

- ruff
- mypy

```bash
ruff check --fix .   # lint + auto correct
ruff format .        # formate
mypy *.py            #check static types
```


### Frontend

- eslint
- prettier

```bash
npm run lint   # check errors
npm run lint:fix #correct
npm run format # format with prettier
```


### General

- cspell

```bash
npm i -D cspell #at root
```