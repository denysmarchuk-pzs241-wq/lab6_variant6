# Лабораторна робота 6 — Варіант 6 (N=6)
## Безпека та ресурси: Auth Service + Resource API

---

## Структура проєкту

```
lab6/
├── docker-compose.yml
├── collection.json                   ← Postman-колекція для Newman
├── sequence_diagram.puml             ← Діаграма послідовності
├── .github/
│   └── workflows/
│       └── api-tests.yml            ← GitHub Actions CI
├── auth_service/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── main.py                      ← POST /login, GET /validate-token
└── resource_api/
    ├── Dockerfile
    ├── requirements.txt
    └── main.py                      ← GET /secure-data, POST /update-data
```

---

## Персоналізація (N = 6)

| Параметр            | Значення          |
|---------------------|-------------------|
| Порт Auth Service   | **8006** (8000+6) |
| Порт Resource API   | **9006** (9000+6) |
| Початкові ID даних  | **601, 602, 603** (100×6+1…) |
| Поле у відповіді    | `"student_id": 6` |

---

## Запуск

```bash
# Запустити у GitHub Codespaces або локально
docker-compose up -d --build

# Перевірити що контейнери запущені
docker ps
```

---

## Тестування в Postman (публічні URL Codespaces)

Замінити `localhost` на публічний URL Codespaces у відповідних запитах:

### Запит 1 — POST /login
- **Метод:** POST
- **URL:** `http://localhost:8006/login`
- **Body (raw JSON):**
```json
{
  "username": "admin",
  "password": "secret123"
}
```
- **Очікувана відповідь (200 OK):**
```json
{
  "student_id": 6,
  "token": "token-6-601",
  "user_id": 601,
  "message": "Login successful"
}
```

### Запит 2 — GET /validate-token
- **Метод:** GET
- **URL:** `http://localhost:8006/validate-token?token=token-6-601`
- **Очікувана відповідь (200 OK):**
```json
{
  "student_id": 6,
  "valid": true,
  "user_id": 601,
  "role": "admin"
}
```

### Запит 3 — GET /secure-data (з токеном)
- **Метод:** GET
- **URL:** `http://localhost:9006/secure-data?token=token-6-601`
- **Очікувана відповідь (200 OK):**
```json
{
  "student_id": 6,
  "authenticated_as": 601,
  "role": "admin",
  "resources": [...]
}
```

### Запит 4 — POST /update-data
- **Метод:** POST
- **URL:** `http://localhost:9006/update-data?token=token-6-601`
- **Body (raw JSON):**
```json
{
  "resource_id": 601,
  "new_content": "Оновлені фінансові дані Q1 — версія 2"
}
```
- **Очікувана відповідь (200 OK):**
```json
{
  "student_id": 6,
  "message": "Resource updated successfully",
  "log": { ... }
}
```

### Запит 5 — GET /secure-data (невалідний токен)
- **Метод:** GET
- **URL:** `http://localhost:9006/secure-data?token=invalid-token`
- **Очікувана відповідь:** `403 Forbidden`

---

## Тести у Postman (Scripts → Post-response)

```javascript
// Вставити для кожного успішного запиту:
pm.test("Status is 200", function () {
    pm.response.to.have.status(200);
});
pm.test("Response contains student_id = 6", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.student_id).to.eql(6);
});
```

---

## Важливо перед експортом collection.json

Перед Export замінити всі публічні URL Codespaces на `localhost`:
- Auth Service: `http://localhost:8006`
- Resource API: `http://localhost:9006`

---

## Що вставити у звіт

### 1. Скріншот `docker ps`
Після `docker compose up -d --build` виконати `docker ps`.
Видно два контейнери: `auth-service-06` та `resource-api-06`.

### 2. Скріншоти Postman
Зробити скріншоти кожного з 5 запитів. На кожному скріншоті має бути видно:
- URL запиту
- Тіло відповіді з `"student_id": 6`
- Статус 200 OK (або 403 для негативного тесту)
- Зелені галочки у вкладці Test Results

### 3. Скріншот GitHub Actions
Після `git push` перейти на вкладку Actions у GitHub.
Дочекатися "зеленого" пайплайну — скріншот кроку "Run Postman Collection" з Newman-логами.

### 4. Sequence Diagram
Відкрити файл `sequence_diagram.puml` на сайті https://www.plantuml.com/plantuml/uml/
або https://plantuml.com/server — отримати зображення та вставити у звіт.

### 5. Посилання на GitHub-репозиторій
Вставити URL: `https://github.com/<ваш_username>/<назва_репозиторію>`

---

## Відповіді на запитання для самоконтролю

**1. Відмінність мікросервісів від монолітних систем:**
Монолітна система — це єдиний розгорнутий застосунок зі спільною пам'яттю та базою даних.
Мікросервіси — незалежні процеси, кожен з єдиною бізнес-функцією, що спілкуються через мережу (HTTP/REST).

**2. Функція docker-compose.yml:**
Описує, як запускати контейнери (образи, порти, залежності, мережі) та їх взаємодію через спільну мережу Docker.

**3. Чому потрібне автоматизоване тестування API:**
Мікросервіси спілкуються через мережу — будь-яка зміна в одному може зламати інший.
Newman у CI/CD гарантує, що кожен `git push` не порушує API-контракти.

**4. Як Resource API отримує дані від Auth Service:**
Resource API робить синхронний HTTP GET запит до `http://auth-service-06:8000/validate-token?token=...`.
Docker-мережа дозволяє звертатися по імені контейнера.

**5. Як контейнери знаходять один одного:**
Docker Compose створює внутрішню мережу (`lab-network`). У цій мережі кожен контейнер доступний за своїм іменем з `docker-compose.yml` як DNS-ім'ям.

**6. Різниця GET та POST:**
GET — отримання даних (без тіла запиту, ідемпотентний).
POST — створення/передача даних (з тілом запиту, неідемпотентний).

**7. Що станеться з Resource API якщо Auth Service зупиниться:**
У коді `main.py` є `try/except requests.exceptions.ConnectionError` — Resource API поверне `503 Service Unavailable` замість краші.

**8. Як Newman знає URL та параметри запитів:**
Newman читає файл `collection.json`, експортований з Postman. Там зберігаються всі URL, методи, тіла запитів та JavaScript-тести.
