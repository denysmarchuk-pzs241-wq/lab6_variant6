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


