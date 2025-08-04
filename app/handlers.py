from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from app.states import FilterState
import app.keyboards as kb
from app.database.requests import (
    set_user,
    get_feature_values,
    get_items_by_filters,
    get_item_by_rowid,
    get_item_by_code,
    get_contacts_by_category_string
)
from app.utils import paginate_items

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await set_user(message.from_user.id)
    await message.answer("\U0001F44B Добро пожаловать!\nВыберите действие:", reply_markup=kb.menu())

@router.callback_query(F.data == "catalog")
async def start_type(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    await state.set_state(FilterState.choosing_type)

    types = await get_feature_values("type")
    await state.update_data(type_options=types)
    await callback.message.edit_text("\U0001F9F1 Выберите вид:", reply_markup=kb.feature_values("type", types))

@router.callback_query(F.data.startswith("value_type_"))
async def choose_color(callback: CallbackQuery, state: FSMContext):
    index = int(callback.data.split("_")[-1])
    data = await state.get_data()
    type_ = data["type_options"][index]

    await state.update_data(type=type_)
    await state.set_state(FilterState.choosing_color)

    colors = await get_feature_values("color", prev_filters={"type": type_})
    await state.update_data(color_options=colors)
    await callback.message.edit_text(f"\U0001F9F1 Вид: {type_}\n\n\U0001F3A8 Выберите цвет:", reply_markup=kb.feature_values("color", colors))

@router.callback_query(F.data.startswith("value_color_"))
async def choose_format(callback: CallbackQuery, state: FSMContext):
    index = int(callback.data.split("_")[-1])
    data = await state.get_data()
    color = data["color_options"][index]
    type_ = data["type"]

    await state.update_data(color=color)
    await state.set_state(FilterState.choosing_format)

    formats = await get_feature_values("format", prev_filters={"type": type_, "color": color})
    await state.update_data(format_options=formats)
    await callback.message.edit_text(f"\U0001F3A8 Цвет: {color}\n\n\U0001F4D0 Выберите формат:", reply_markup=kb.feature_values("format", formats))

@router.callback_query(F.data.startswith("value_format_"))
async def show_items(callback: CallbackQuery, state: FSMContext):
    index = int(callback.data.split("_")[-1])
    data = await state.get_data()
    format_ = data["format_options"][index]

    await state.update_data(format=format_)
    filters = {
        "type": data["type"],
        "color": data["color"],
        "format": format_
    }

    items = await get_items_by_filters(filters)
    await state.update_data(all_items=items, page=0)

    if not items:
        await state.clear()
        await callback.message.edit_text("\u274C Ничего не найдено.")
        return

    page_data = paginate_items(items, page=0, per_page=15)

    await callback.message.edit_text(
        f"\U0001F4E6 Найдено товаров: {len(items)} (стр. 1 из {page_data['total_pages']})",
        reply_markup=kb.feature_items_from_fsm(
            page_data["items"],
            page_data["current_page"],
            page_data["has_prev"],
            page_data["has_next"]
        )
    )

@router.callback_query(F.data.in_(["page_next", "page_prev"]))
async def turn_page(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    items = data.get("all_items", [])
    page = data.get("page", 0)

    page += 1 if callback.data == "page_next" else -1
    page_data = paginate_items(items, page=page, per_page=15)
    await state.update_data(page=page)

    await callback.message.edit_text(
        f"\U0001F4E6 Найдено товаров: {len(items)} (стр. {page + 1} из {page_data['total_pages']})",
        reply_markup=kb.feature_items_from_fsm(
            page_data["items"],
            page_data["current_page"],
            page_data["has_prev"],
            page_data["has_next"]
        )
    )

@router.callback_query(F.data.startswith("item_"))
async def show_item_details(callback: CallbackQuery):
    rowid = int(callback.data.split("_")[-1])
    row = await get_item_by_rowid(rowid)

    if not row:
        await callback.message.answer("\u274C Товар не найден.")
        return

    item = row._mapping

    text = f"""\U0001F4B0 Цена: <b>{item.get('Цена', '—')}</b>
\U0001F194 Код: <b>{item.get('Код', '—')}</b>
\U0001F539 Вид: <b>{item.get('Вид', '—')}</b>
\U0001F53A Пустотность: <b>{item.get('Пустотность', '—')}</b>
\U0001F3A8 Цвет: <b>{item.get('Цвет', '—')}</b>
\U0001F9F1 Фактура: <b>{item.get('Фактура', '—')}</b>
\U0001F4D0 Формат: <b>{item.get('Формат', '—')}</b>
\U0001F4CF Размер ДxШxВ, мм: <b>{item.get('Размер ДхШхВ, мм', '—')}</b>
❄️ Морозостойкость: <b>{item.get('Морозостойкость', '—')}</b>
\U0001F4AA Марка прочности: <b>{item.get('Марка прочности', '—')}</b>
\U0001F4A7 Водопоглощение: <b>{item.get('Водопоглощение', '—')}</b>
\U0001F4E6 Кол-во в поддоне: <b>{item.get('Количество в поддоне', '—')}</b>
\U0001F525 Теплотехнические хар-ки: <b>{item.get('Теплотехнические характеристики', '—')}</b>
\U0001F3E2 Компания: <b>{item.get('Компания', '—')}</b>

\U0001F3F7️ Наименование: <b>{item.get('Наименование', '—')}</b>"""

    buttons = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back")],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    ])

    await callback.message.answer(text, parse_mode="HTML", reply_markup=buttons)

@router.callback_query(F.data == "main_menu")
async def go_main_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("🏠 Главное меню", reply_markup=kb.menu())

@router.callback_query(F.data == "back")
async def go_back(callback: CallbackQuery, state: FSMContext):
    current = await state.get_state()
    data = await state.get_data()

    if current == FilterState.choosing_color:
        types = data.get("type_options") or await get_feature_values("type")
        await state.set_state(FilterState.choosing_type)
        await callback.message.edit_text("🧱 Выберите вид:", reply_markup=kb.feature_values("type", types))

    elif current == FilterState.choosing_format:
        type_ = data.get("type")
        colors = data.get("color_options") or await get_feature_values("color", prev_filters={"type": type_})
        await state.set_state(FilterState.choosing_color)
        await callback.message.edit_text(f"🧱 Вид: {type_}\n\n🎨 Выберите цвет:", reply_markup=kb.feature_values("color", colors))

    else:
        await state.clear()
        await callback.message.edit_text("🏠 Главное меню", reply_markup=kb.menu())

@router.callback_query(F.data == "search_by_code")
async def prompt_code(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(FilterState.awaiting_code)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    ])
    await callback.message.edit_text("🔎 Введите код товара:", reply_markup=keyboard)

@router.message()
async def handle_code_search(message: Message, state: FSMContext):
    if await state.get_state() != FilterState.awaiting_code:
        return

    code = message.text.strip()
    row = await get_item_by_code(code)

    if not row:
        await state.clear()
        await message.answer("❌ Товар с таким кодом не найден.", reply_markup=kb.menu())
        return

    item = row._mapping
    text = f"""💰 Цена: <b>{item.get('Цена', '—')}</b>
🆔 Код: <b>{item.get('Код', '—')}</b>
🔹 Вид: <b>{item.get('Вид', '—')}</b>
🔸 Пустотность: <b>{item.get('Пустотность', '—')}</b>
🎨 Цвет: <b>{item.get('Цвет', '—')}</b>
🧱 Фактура: <b>{item.get('Фактура', '—')}</b>
📐 Формат: <b>{item.get('Формат', '—')}</b>
📏 Размер ДxШxВ, мм: <b>{item.get('Размер ДхШхВ, мм', '—')}</b>
❄️ Морозостойкость: <b>{item.get('Морозостойкость', '—')}</b>
💪 Марка прочности: <b>{item.get('Марка прочности', '—')}</b>
💧 Водопоглощение: <b>{item.get('Водопоглощение', '—')}</b>
📦 Кол-во в поддоне: <b>{item.get('Количество в поддоне', '—')}</b>
🔥 Теплотехнические хар-ки: <b>{item.get('Теплотехнические характеристики', '—')}</b>
🏢 Компания: <b>{item.get('Компания', '—')}</b>

🏷️ Наименование: <b>{item.get('Наименование', '—')}</b>"""

    buttons = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    ])

    await state.clear()
    await message.answer(text, parse_mode="HTML", reply_markup=buttons)

# Контакты
@router.callback_query(F.data == "contacts")
async def choose_contact_category(callback: CallbackQuery):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Физическое лицо", callback_data="contact_physical")],
        [InlineKeyboardButton(text="🏢 Юридическое лицо", callback_data="contact_legal")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="main_menu")]
    ])
    await callback.message.edit_text("Выберите категорию контактов:", reply_markup=keyboard)

@router.callback_query(F.data.in_(["contact_physical", "contact_legal"]))
async def show_contacts(callback: CallbackQuery):
    category = "Физическое лицо" if callback.data == "contact_physical" else "Юридическое лицо"
    rows = await get_contacts_by_category_string(category)

    if not rows:
        await callback.message.edit_text(f"❌ Контакты для категории {category} не найдены.")
        return

    text = f"<b>Контакты ({category}):</b>\n\n"
    for row in rows:
        data = row._mapping
        phone = data.get('phone', '—')
        email = data.get('email', '—')
        address = data.get('address', '—')
        text += f"📞 Телефон: {phone}\n✉️ Email: {email}\n📍 Адрес: {address}\n\n"

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="contacts")],
        [InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")]
    ])

    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=keyboard)
