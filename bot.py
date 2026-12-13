import csv
import math
import os

import telebot

FILE = "bot_expenses.csv"

token = input("Вставь токен бота: ").strip()
bot = telebot.TeleBot(token)


def read_totals(user_id):
    totals = {}
    if os.path.exists(FILE):
        with open(FILE, encoding="utf-8", newline="") as file:
            for user, category, amount in csv.reader(file):
                if user == str(user_id):
                    totals[category] = totals.get(category, 0) + float(amount)
    return totals


@bot.message_handler(commands=["start", "help"])
def start(message):
    bot.reply_to(message, "Напиши расход: еда 450\nИтоги: /report")


@bot.message_handler(commands=["report"])
def report(message):
    totals = read_totals(message.from_user.id)
    if not totals:
        bot.reply_to(message, "Расходов пока нет.")
        return
    lines = [f"{category}: {total:.2f}" for category, total in totals.items()]
    lines.append(f"ВСЕГО: {sum(totals.values()):.2f}")
    bot.reply_to(message, "\n".join(lines))


@bot.message_handler(content_types=["text"])
def add_expense(message):
    try:
        category, text = message.text.rsplit(maxsplit=1)
        amount = float(text.replace(",", "."))
        if not math.isfinite(amount) or amount <= 0:
            raise ValueError
    except ValueError:
        bot.reply_to(message, "Не понял. Пример: еда 450")
        return
    with open(FILE, "a", encoding="utf-8", newline="") as file:
        csv.writer(file).writerow([message.from_user.id, category.lower(), amount])
    bot.reply_to(message, f"Записал: {category.lower()} {amount:.2f}")


print("Бот запущен. Остановить: Ctrl+C")
bot.infinity_polling()
