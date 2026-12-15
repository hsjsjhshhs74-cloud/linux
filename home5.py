import asyncio
import logging
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

load_dotenv()
logging.basicConfig(level=logging.INFO)

bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()


class CourseForm(StatesGroup):
    name = State()
    age = State()
    python_level = State()


@dp.message(Command("start", "restart"))
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Привет! Давай заполним заявку на курс.\nКак тебя зовут?")
    await state.set_state(CourseForm.name)


@dp.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Заявка отменена. Чтобы начать заново, напиши /start")


@dp.message(CourseForm.name)
async def process_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Сколько тебе лет?")
    await state.set_state(CourseForm.age)


@dp.message(CourseForm.age)
async def process_age(message: Message, state: FSMContext):
    await state.update_data(age=message.text)
    await message.answer("Какой у вас уровень Python: начинающий, средний или продвинутый?")
    await state.set_state(CourseForm.python_level)


@dp.message(CourseForm.python_level)
async def process_level(message: Message, state: FSMContext):
    level = message.text.lower().strip()
    valid_levels = ["начинающий", "средний", "продвинутый"]

    if level not in valid_levels:
        await message.answer(
            "Пожалуйста, выберите один из вариантов: начинающий, средний или продвинутый."
        )
        return

    await state.update_data(python_level=level)
    data = await state.get_data()

    await message.answer(
        f"✅ Заявка принята!\n\n"
        f"Имя: {data['name']}\n"
        f"Возраст: {data['age']}\n"
        f"Уровень Python: {data['python_level']}"
    )

    await state.clear()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
