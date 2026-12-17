import asyncio
import os
import sqlite3
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def init_db():
    with sqlite3.connect("shopping.db") as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                quantity TEXT NOT NULL
            )
        """)


def add_item(user_id: int, name: str, quantity: str):
    with sqlite3.connect("shopping.db") as conn:
        conn.execute(
            "INSERT INTO items (user_id, name, quantity) VALUES (?, ?, ?)",
            (user_id, name, quantity),
        )


def get_items(user_id: int):
    with sqlite3.connect("shopping.db") as conn:
        cursor = conn.execute(
            "SELECT id, name, quantity FROM items WHERE user_id = ?", (user_id,)
        )
        return cursor.fetchall()


def delete_item(item_id: int, user_id: int):
    with sqlite3.connect("shopping.db") as conn:
        conn.execute(
            "DELETE FROM items WHERE id = ? AND user_id = ?",
            (item_id, user_id),
        )


class AddPurchase(StatesGroup):
    waiting_for_name = State()
    waiting_for_quantity = State()




@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я помогу вести список покупок.\n\n"
        "Доступные команды:\n"
        "/add — добавить покупку\n"
        "/list — показать список\n"
        "/cancel — отменить текущее действие"
    )


@dp.message(Command("cancel"))
async def cmd_cancel(message: types.Message, state: FSMContext):
    current_state = await state.get_state()
    if current_state is None:
        await message.answer("Сейчас нечего отменять.")
        return

    await state.clear()
    await message.answer("Добавление отменено.")


@dp.message(Command("add"))
async def cmd_add(message: types.Message, state: FSMContext):
    await state.set_state(AddPurchase.waiting_for_name)
    await message.answer(
        "Что нужно купить? Напишите название товара (или /cancel для отмены):"
    )


@dp.message(AddPurchase.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(AddPurchase.waiting_for_quantity)
    await message.answer("Сколько? (например: 2 кг, 1 шт, 500 г):")


@dp.message(AddPurchase.waiting_for_quantity)
async def process_quantity(message: types.Message, state: FSMContext):
    data = await state.get_data()
    item_name = data["name"]
    item_quantity = message.text

    add_item(message.from_user.id, item_name, item_quantity)
    await state.clear()
    await message.answer(f"✅ Добавлено: {item_name} ({item_quantity})")



@dp.message(Command("list"))
async def cmd_list(message: types.Message):
    items = get_items(message.from_user.id)

    if not items:
        await message.answer("Ваш список покупок пуст.")
        return

    await message.answer("🛒 **Ваш список покупок:**", parse_mode="Markdown")

    for item_id, name, quantity in items:
        kb = InlineKeyboardMarkup(
            inline_keyboard=[
                [
                    InlineKeyboardButton(
                        text="❌ Удалить", callback_data=f"del_{item_id}"
                    )
                ]
            ]
        )
        await message.answer(f"• {name} — {quantity}", reply_markup=kb)


@dp.callback_query(F.data.startswith("del_"))
async def process_delete(callback: types.CallbackQuery):
    item_id = int(callback.data.split("_")[1])
    delete_item(item_id, callback.from_user.id)

    await callback.message.delete()
    await callback.answer("Товар удален")


async def main():
    init_db()
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

