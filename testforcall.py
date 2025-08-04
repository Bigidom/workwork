import sqlite3

# Подключение к базе
conn = sqlite3.connect("оригинал.sqlite3")
cursor = conn.cursor()

# Ввод категории
print("Выберите категорию:")
print("1 - Физическое лицо")
print("2 - Юридическое лицо")
choice = input("Введите 1 или 2: ")

# Значение категории
if choice == "1":
    category = "Физическое лицо"
elif choice == "2":
    category = "Юридическое лицо"
else:
    print("❌ Неверный выбор.")
    exit()

# Запрос данных (без поля name)
cursor.execute("""
    SELECT phone, email, address FROM contacts WHERE category_id = ?
""", (category,))
rows = cursor.fetchall()

# Вывод
if not rows:
    print("❌ Контакты не найдены.")
else:
    print(f"\nКонтакты ({category}):\n")
    for phone, email, address in rows:
        print(f"📞 Телефон: {phone}")
        print(f"✉️ Email: {email}")
        print(f"📍 Адрес: {address}")
        print("-" * 30)

conn.close()
