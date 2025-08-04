import asyncio
import os
from aiogram import Bot, Dispatcher
from app.handlers import router
from app.database.models import async_main
from dotenv import load_dotenv

# Загрузка переменных из .env
load_dotenv()

async def main():
    # Инициализация БД
    try:
        print("Инициализация БД...")
        await async_main()
        print("✅ База данных успешно инициализирована")
    except Exception as e:
        print(f"❌ Ошибка инициализации БД: {e}")
        return

    # Получение токена
    token = os.getenv('TG_TOKEN')
    if not token:
        raise RuntimeError("❌ TG_TOKEN не найден. Убедись, что он прописан в .env файле.")

    # Инициализация бота
    bot = Bot(token=token)
    dp = Dispatcher()
    dp.include_router(router)

    print("🤖 Бот запущен")
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("⏹️ Бот остановлен пользователем")
