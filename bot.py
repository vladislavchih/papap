# Создайте файл bot.py для Telegram бота:
import telebot
from telebot import types

bot = telebot.TeleBot("8269057710:AAH18YuHJu28N_eL6uOz98moGfGw0xupGlE")

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton(
        "📱 Открыть мини-приложение",
        web_app=types.WebAppInfo(url="https://telegram-app-sasha29.amvera.io")
    )
    markup.add(btn)
    
    bot.send_message(
        message.chat.id,
        "✨ Добро пожаловать в мини-приложение!\n\n"
        "Нажмите кнопку ниже, чтобы открыть:",
        reply_markup=markup
    )

bot.polling()