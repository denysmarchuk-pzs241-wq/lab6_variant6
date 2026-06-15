import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

STUDENT_N = int(os.getenv("STUDENT_N", 6))

app = FastAPI(title=f"Auth Service N{STUDENT_N}")

# Імітація бази даних користувачів (ID починаються з 100 * N)
USERS = {
    STUDENT_N * 100 + 1: {"username": "admin", "password": "secret123"},
    STUDENT_N * 100 + 2: {"username": "user_alice", "password": "pass456"},
    STUDENT_N * 100 + 3: {"username": "user_bob", "password": "pass789"},
}

# Імітація сховища активних токенів: token -> user_id
ACTIVE_TOKENS: dict[str, int] = {}


class LoginRequest(BaseModel):
    username: str
    password: str


@app.post("/login")
def login(credentials: LoginRequest):
    """Генерує токен доступу для вказаного користувача."""
    # Пошук користувача за іменем та паролем
    user_id = None
    for uid, data in USERS.items():
        if data["username"] == credentials.username and data["password"] == credentials.password:
            user_id = uid
            break

    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Генеруємо простий токен (у реальній системі — JWT)
    token = f"token-{STUDENT_N}-{user_id}"
    ACTIVE_TOKENS[token] = user_id

    return {
        "student_id": STUDENT_N,
        "token": token,
        "user_id": user_id,
        "message": "Login successful"
    }


@app.get("/validate-token")
def validate_token(token: str):
    """Перевіряє дійсність токена та повертає права доступу."""
    if token not in ACTIVE_TOKENS:
        raise HTTPException(status_code=403, detail="Invalid or expired token")

    user_id = ACTIVE_TOKENS[token]
    return {
        "student_id": STUDENT_N,
        "valid": True,
        "user_id": user_id,
        "role": "admin" if user_id == STUDENT_N * 100 + 1 else "user"
    }
