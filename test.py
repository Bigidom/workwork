import sqlite3

# Подключение
db_path = "оригинал.sqlite3"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Получаем все уникальные цвета
cursor.execute("SELECT DISTINCT Цвет FROM items WHERE Цвет IS NOT NULL AND Цвет != ''")
colors = [row[0] for row in cursor.fetchall()]

# Получаем все уникальные виды
cursor.execute("SELECT DISTINCT Вид FROM items WHERE Вид IS NOT NULL AND Вид != ''")
types = [row[0] for row in cursor.fetchall()]

# Выбор цвета
print("Выберите цвет:")
for i, color in enumerate(colors, 1):
    print(f"{i}. {color}")
color_index = input("Введите номер цвета: ")

# Выбор вида
print("\nВыберите вид:")
for i, t in enumerate(types, 1):
    print(f"{i}. {t}")
type_index = input("Введите номер вида: ")

# Обработка ввода
try:
    selected_color = colors[int(color_index) - 1]
    selected_type = types[int(type_index) - 1]
except (ValueError, IndexError):
    print("Неверный ввод!")
    conn.close()
    exit()

# Запрос: название фактически в колонке "Цена"
cursor.execute("""
    SELECT Цена FROM items
    WHERE Цвет = ? AND Вид = ?
""", (selected_color, selected_type))

results = cursor.fetchall()

# Вывод
print(f"\nТовары с цветом '{selected_color}' и видом '{selected_type}':")
if results:
    for row in results:
        print("-", row[0])
else:
    print("Ничего не найдено.")

conn.close()
