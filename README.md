# Домашнє завдання №6 (PostgreSQL + SQLAlchemy + Alembic)

## 📌 Що всередині

- **models.py** – опис таблиць (студенти, групи, викладачі, предмети, оцінки).
- **alembic/** – міграції для створення таблиць.
- **seed.py** – наповнення бази випадковими даними (Faker).
- **my_select.py** – 10 основних запитів + 2 додаткових (extra).
- **run_selects.py** – зручний запуск усіх запитів, щоб побачити результати.

---

# 🛠 Повний старт

### 1. Клонувати репозиторій

```bash
git clone <url>
cd <project-folder>
```

### 2. Створити віртуальне середовище та встановити залежності

```bash
python3 -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate    # Windows PowerShell

pip install -r requirements.txt
```

### 3. Налаштувати змінні середовища

Скопіювати `.env.example` → `.env`:

```bash
cp .env.example .env
```

Вказати у `.env` свій URL:

```
DATABASE_URL=postgresql+psycopg://postgres:mysecretpassword@localhost:5432/university
```

### 4. Запустити контейнер Postgres

```bash
docker run --name hw6-pg -p 5432:5432 -e POSTGRES_PASSWORD=mysecretpassword -d postgres
```

### 5. Створити базу `university`

```bash
docker exec -it hw6-pg psql -U postgres -c "CREATE DATABASE university;"
```

### 6. Застосувати міграції

```bash
alembic upgrade head
```

### 7. Наповнити базу тестовими даними

```bash
python seed.py
```

### 8. Виконати запити

```bash
python run_selects.py
```

---

## 📊 Запити (my_select.py)

1. Топ-5 студентів за середнім балом.
2. Студент із найвищим середнім балом по предмету.
3. Середній бал у групах з предмета.
4. Середній бал по всій таблиці оцінок.
5. Курси, які читає викладач.
6. Студенти у певній групі.
7. Оцінки студентів у групі з предмета.
8. Середній бал, який ставить викладач.
9. Курси, які відвідує студент.
10. Курси, які певному студенту читає певний викладач.

**Додаткові:**

11. Середній бал, який певний викладач ставить певному студентові.
12. Оцінки студентів у групі з предмета на останньому занятті.

---

## ⚙️ Корисні команди Docker

Зупинити контейнер:

```bash
docker stop hw6-pg
```

Запустити контейнер знову:

```bash
docker start hw6-pg
```

Видалити контейнер:

```bash
docker rm -f hw6-pg
```

---

## 📦 Мінімальні вимоги

- Python 3.10+
- Docker
- PostgreSQL (через Docker)
- Бібліотеки: `SQLAlchemy`, `Alembic`, `Faker`
