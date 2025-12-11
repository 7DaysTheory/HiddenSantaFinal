import asyncio
import json
import os
import random
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

TOKEN = "7974890900:AAHtsh2ktW9MFUABY_RS-EyKjsCvoqa-0YI"

# --- СПИСОК УЧАСТНИКОВ ---
# username или id + имя + телефон (для send_contact)
participants = [
    {"username": "SevenDaysTheory", "id": None,      "first_name": "Богдан",   "phone": "+79172606303"},
    {"username": "chebureno",    "id": None, "first_name": "Нурия",  "phone": "+79534036282"},
    {"username": "Din_133",     "id": None,      "first_name": "Дин",   "phone": "+79534080266"},
    {"username": "Ana_kiyamova",    "id": None, "first_name": "Настя",  "phone": "+79005209420"},
    {"username": "Ruslanlen1997", "id": None,      "first_name": "Руслан",  "phone": "+79534096582"},
    {"username": None, "id": 6609924179, "first_name": "Мама", "phone": "+79274809682"},
    {"username": None, "id": 5480072825, "first_name": "Папа", "phone": "+79375905410"}
]

ASSIGN_FILE = "assignments.json"


def normalize_id(participant):
    """Ключ в JSON: username:user1 или id:123."""
    return f"id:{participant['id']}" if participant["id"] else f"username:{participant['username']}"


def user_matches(user_id, username, participant):
    """Проверяет принадлежность к участникам."""
    if participant["id"] is not None and user_id == participant["id"]:
        return True
    if participant["username"] is not None and username == participant["username"]:
        return True
    return False


def generate_assignments():
    """Создаёт корректное распределение."""
    givers = participants.copy()
    receivers = participants.copy()

    while True:
        random.shuffle(receivers)
        if all(g != r for g, r in zip(givers, receivers)):
            break

    return {normalize_id(g): normalize_id(r) for g, r in zip(givers, receivers)}


def load_or_create_assignments():
    """Грузит существующий файл или создаёт новый."""
    if os.path.exists(ASSIGN_FILE):
        try:
            with open(ASSIGN_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)

            expected = {normalize_id(p) for p in participants}
            if set(data.keys()) == expected:
                print("✔ Загружено существующее распределение.")
                return data
        except:
            print("⚠ Ошибка чтения файла. Создаём новое распределение.")

    data = generate_assignments()
    with open(ASSIGN_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)
    print("✔ Создано новое распределение и сохранено.")

    return data


async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    global assignments
    assignments = load_or_create_assignments()

    @dp.message(Command("start"))
    async def start(message: types.Message):
        await message.answer(
            "🎅 Привет! Это бот Тайного Санты.\n"
            "Нажми /get — чтобы узнать, кому ты даришь подарок."
        )

    @dp.message(Command("get"))
    async def get_recipient(message: types.Message):
        user_id = message.from_user.id
        username = message.from_user.username

        # Ищем участника
        matched = None
        for p in participants:
            if user_matches(user_id, username, p):
                matched = p
                break

        if matched is None:
            await message.answer("❌ Тебя нет в списке участников.")
            return

        user_key = normalize_id(matched)
        recipient_key = assignments[user_key]

        # Находим объект получателя
        recipient = None
        for p in participants:
            if normalize_id(p) == recipient_key:
                recipient = p
                break

        if not recipient:
            await message.answer("⚠ Ошибка: получатель не найден.")
            return

        # Отправляем контакт
        await bot.send_contact(
            chat_id=message.chat.id,
            phone_number=recipient["phone"],
            first_name=recipient["first_name"]
        )

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())