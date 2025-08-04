from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

# Главное меню с поиском по коду
def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Каталог", callback_data="catalog")],
        [InlineKeyboardButton(text="Поиск по коду", callback_data="search_by_code")],
        [InlineKeyboardButton(text="Контакты", callback_data="contacts")]
    ])

# Клавиатура выбора значений фильтра (вид, цвет, формат)
def feature_values(feature: str, values: list[str]):
    keyboard = InlineKeyboardBuilder()
    for i, val in enumerate(values):
        if not val or not isinstance(val, str):
            continue
        keyboard.row(
            InlineKeyboardButton(
                text=val,
                callback_data=f"value_{feature}_{i}"
            )
        )

    # Добавляем универсальные кнопки в конец
    keyboard.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data="back"),
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )

    return keyboard.as_markup()

# Клавиатура с найденными товарами (с постраничным отображением)
def feature_items_from_fsm(items, page: int, has_prev: bool, has_next: bool):
    keyboard = InlineKeyboardBuilder()
    for item in items:
        rowid = item[0]
        name = item[1]
        if not name or not isinstance(name, str):
            continue
        keyboard.row(
            InlineKeyboardButton(
                text=name,
                callback_data=f"item_{rowid}"
            )
        )

    # Кнопки пагинации
    pagination_buttons = []
    if has_prev:
        pagination_buttons.append(InlineKeyboardButton(text="⏪ Назад", callback_data="page_prev"))
    if has_next:
        pagination_buttons.append(InlineKeyboardButton(text="⏩ Вперёд", callback_data="page_next"))
    if pagination_buttons:
        keyboard.row(*pagination_buttons)

    # Универсальные кнопки внизу
    keyboard.row(
        InlineKeyboardButton(text="⬅️ Назад", callback_data="back"),
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )

    return keyboard.as_markup()
