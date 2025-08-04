from sqlalchemy import text
from app.database.models import async_session

# Связь ключей фильтров с названиями колонок в таблице items
FEATURE_COLUMNS = {
    "type": "Вид",
    "color": "Цвет",
    "format": "Формат"
}

# 👤 Регистрация пользователя
async def set_user(tg_id: int):
    async with async_session() as session:
        result = await session.execute(
            text("SELECT * FROM users WHERE tg_id = :tg_id"),
            {"tg_id": tg_id}
        )
        user = result.first()
        if not user:
            await session.execute(
                text("INSERT INTO users (tg_id) VALUES (:tg_id)"),
                {"tg_id": tg_id}
            )
            await session.commit()

# 🔄 Получить доступные значения для фильтра (с учётом предыдущих)
async def get_feature_values(feature_key: str, prev_filters: dict = None):
    column = FEATURE_COLUMNS.get(feature_key)
    if not column:
        return []

    where_clause = ""
    values = {}

    if prev_filters:
        clauses = []
        for key, val in prev_filters.items():
            col = FEATURE_COLUMNS.get(key)
            if col:
                clauses.append(f'"{col}" = :{key}')
                values[key] = val
        if clauses:
            where_clause = "WHERE " + " AND ".join(clauses)

    query = text(f'SELECT DISTINCT "{column}" FROM items {where_clause}')
    async with async_session() as session:
        result = await session.execute(query, values)
        return [row[0] for row in result.fetchall()]

# 🔍 Получить товары по фильтрам
async def get_items_by_filters(filters: dict):
    conditions = []
    values = {}

    for key, val in filters.items():
        column = FEATURE_COLUMNS.get(key)
        if column:
            conditions.append(f'"{column}" = :{key}')
            values[key] = val

    if not conditions:
        return []

    where_clause = " AND ".join(conditions)
    query = text(f'SELECT rowid, * FROM items WHERE {where_clause}')

    async with async_session() as session:
        result = await session.execute(query, values)
        return result.fetchall()

# 📋 Получить товар по rowid
async def get_item_by_rowid(rowid: int):
    async with async_session() as session:
        result = await session.execute(
            text("SELECT * FROM items WHERE rowid = :rid"),
            {"rid": rowid}
        )
        return result.first()

# 🔍 Найти товар по коду
async def get_item_by_code(code: str):
    async with async_session() as session:
        result = await session.execute(
            text('SELECT rowid, * FROM items WHERE "Код" = :code'),
            {"code": code}
        )
        return result.first()

from sqlalchemy import text
from app.database.models import async_session

async def get_item_by_code(code: str):
    async with async_session() as session:
        result = await session.execute(
            text('SELECT rowid, * FROM items WHERE "Код" = :code'),
            {"code": code}
        )
        return result.first()

# 📇 Получить контакты по строковому значению category_id (Физическое/Юридическое лицо)
async def get_contacts_by_category_string(category: str):
    async with async_session() as session:
        result = await session.execute(
            text('SELECT phone, email, address FROM contacts WHERE category_id = :cat'),
            {"cat": category}
        )
        return result.fetchall()
