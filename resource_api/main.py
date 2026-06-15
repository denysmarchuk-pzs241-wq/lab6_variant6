import os
import requests
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

STUDENT_N = int(os.getenv("STUDENT_N", 6))

app = FastAPI(title=f"Resource API N{STUDENT_N}")

# URL Auth Service у внутрішній мережі Docker (по імені сервісу)
AUTH_SERVICE_URL = "http://auth-service-06:8000"

# Імітація захищеного сховища даних (ID починаються з 100 * N)
SECURE_DATA = {
    STUDENT_N * 100 + 1: {"title": "Конфіденційний звіт Q1", "content": "Дані про фінансові показники за 1 квартал"},
    STUDENT_N * 100 + 2: {"title": "Персональні дані клієнтів", "content": "Список клієнтів сегменту A"},
    STUDENT_N * 100 + 3: {"title": "Стратегічний план 2025", "content": "Розширення на ринок Центральної Європи"},
}

# Журнал оновлень
AUDIT_LOG = []


class UpdateRequest(BaseModel):
    resource_id: int
    new_content: str


def _check_auth(token: str) -> dict:
    """Допоміжна функція: перевіряє токен через Auth Service."""
    try:
        response = requests.get(f"{AUTH_SERVICE_URL}/validate-token", params={"token": token})
    except requests.exceptions.ConnectionError:
        raise HTTPException(status_code=503, detail="Auth Service is unavailable")

    if response.status_code == 403:
        raise HTTPException(status_code=403, detail="Access denied: invalid token")

    return response.json()


@app.get("/secure-data")
def get_secure_data(token: str):
    """
    Повертає список захищених ресурсів.
    Вимагає дійсний токен від Auth Service.
    """
    auth_info = _check_auth(token)

    return {
        "student_id": STUDENT_N,
        "authenticated_as": auth_info["user_id"],
        "role": auth_info["role"],
        "resources": list(SECURE_DATA.values())
    }


@app.post("/update-data")
def update_data(update: UpdateRequest, token: str):
    """
    Оновлює захищений ресурс.
    Дозволено лише для ролі 'admin' після перевірки Auth Service.
    """
    auth_info = _check_auth(token)

    # Перевірка прав: лише адміністратор може оновлювати дані
    if auth_info["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin role required for updates")

    if update.resource_id not in SECURE_DATA:
        raise HTTPException(status_code=404, detail="Resource not found")

    old_content = SECURE_DATA[update.resource_id]["content"]
    SECURE_DATA[update.resource_id]["content"] = update.new_content

    log_entry = {
        "log_id": len(AUDIT_LOG) + 1,
        "resource_id": update.resource_id,
        "updated_by": auth_info["user_id"],
        "old_content": old_content,
        "new_content": update.new_content,
    }
    AUDIT_LOG.append(log_entry)

    return {
        "student_id": STUDENT_N,
        "message": "Resource updated successfully",
        "log": log_entry
    }
