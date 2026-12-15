import os
from dotenv import load_dotenv
import telebot
from telebot import types

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

COMMANDS_DB = {
    "ls": "ls — показать список файлов и папок в текущей директории.",
    "cd": "cd [папка] — перейти в указанную директорию.",
    "pwd": "pwd — показать полный путь к текущей папке.",
    "mkdir": "mkdir [имя] — создать новую папку.",
    "rm": "rm [файл] — удалить файл (rm -r для удаления папки).",
    "cp": "cp [откуда] [куда] — скопировать файл или папку.",
    "mv": "mv [откуда] [куда] — переместить или переименовать файл.",
    "cat": "cat [файл] — вывести содержимое файла в терминал.",
    "sudo": "sudo [команда] — выполнить команду от имени администратора (root).",
    "top": "top — показать запущенные процессы и нагрузку на систему в реальном времени."
}

def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("Команды Linux")
    btn2 = types.KeyboardButton("О боте")
    markup.add(btn1, btn2)
    return markup

def back_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_back = types.KeyboardButton("Назад")
    markup.add(btn_back)
    return markup

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.clear_step_handler_by_chat_id(chat_id=message.chat.id)
    bot.send_message(
        message.chat.id,
        "Привет! 👋 Я бот-справочник по командам Linux.\nВыберите нужный раздел в меню ниже:",
        reply_markup=main_menu()
    )

@bot.message_handler(commands=['cancel'])
def cancel_action(message):
    bot.clear_step_handler_by_chat_id(chat_id=message.chat.id)
    bot.send_message(
        message.chat.id,
        "Действие отменено. Вы вернулись в главное меню.",
        reply_markup=main_menu()
    )

@bot.message_handler(func=lambda message: True)
def handle_buttons(message):
    if message.text == "Команды Linux":
        text = (
            "🐧 **Популярные команды Linux:**\n\n"
            "• `ls` — список файлов\n"
            "• `cd` — сменить папку\n"
            "• `pwd` — текущий путь\n"
            "• `mkdir` — создать папку\n"
            "• `rm` — удалить файл\n"
            "• `cp` — копировать\n"
            "• `mv` — переместить/переименовать\n"
            "• `cat` — прочитать файл\n"
            "• `sudo` — права суперпользователя\n"
            "• `top` — диспетчер задач\n\n"
            "🔎 *Напишите название любой команды из списка, чтобы узнать подробности, или нажмите «Назад» (либо введите /cancel).*"
        )
        msg = bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=back_menu())
        bot.register_next_step_handler(msg, search_command)

    elif message.text == "О боте":
        text = (
            "ℹ️ **О боте:**\n\n"
            "Это простой учебный справочник, который помогает быстро вспомнить базовые команды терминала Linux."
        )
        bot.send_message(message.chat.id, text, parse_mode="Markdown", reply_markup=back_menu())

    elif message.text == "Назад":
        bot.send_message(message.chat.id, "Вы в главном меню:", reply_markup=main_menu())

    else:
        bot.send_message(message.chat.id, "Пожалуйста, используйте кнопки меню.", reply_markup=main_menu())

def search_command(message):
    if message.text == "/cancel":
        cancel_action(message)
        return
    elif message.text == "/start":
        send_welcome(message)
        return
    elif message.text == "Назад":
        bot.send_message(message.chat.id, "Вы вернулись в главное меню:", reply_markup=main_menu())
        return

    query = message.text.strip().lower()
    
    if query in COMMANDS_DB:
        response = f"✅ **Описание:**\n`{COMMANDS_DB[query]}`\n\nВведите ещё одну команду или нажмите «Назад» (/cancel):"
    else:
        response = "❌ Команда не найдена в базе. Попробуйте другую (например, `ls` или `sudo`) или нажмите «Назад» (/cancel):"

    msg = bot.send_message(message.chat.id, response, parse_mode="Markdown", reply_markup=back_menu())
    bot.register_next_step_handler(msg, search_command)

print("Бот запущен...")
bot.infinity_polling()
