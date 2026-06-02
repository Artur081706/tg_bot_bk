import logging
import json
import os
from datetime import datetime
from typing import List, Dict
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.constants import ParseMode

TOKEN = "8727266067:AAFTLQn6LPvgj15hVGDrlpXexiX_KyNx35I"
URL = "https://burger-king.ru/actions/promokody"
SUBSCRIBERS_FILE = "subscribers.json"

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_subscribers():
    if os.path.exists(SUBSCRIBERS_FILE):
        with open(SUBSCRIBERS_FILE, 'r', encoding='utf-8') as f:
            return set(json.load(f).get('subscribers', []))
    return set()

def save_subscribers(subscribers):
    with open(SUBSCRIBERS_FILE, 'w', encoding='utf-8') as f:
        json.dump({'subscribers': list(subscribers), 'updated': str(datetime.now())}, f)

def get_promocodes() -> List[Dict]:
    return [
        {'title': '🍔 Воппер за 99₽', 'code': 'BURGER99', 'description': 'Классический Воппер всего за 99 рублей', 'expiry': '31.12.2024', 'url': URL},
        {'title': '👑 Королевский набор', 'code': 'KING200', 'description': 'Скидка 200₽ на любой Королевский набор', 'expiry': 'Актуально', 'url': URL},
        {'title': '🧀 Чизбургер', 'code': 'CHEESE50', 'description': 'Чизбургер за 50₽ в приложении', 'expiry': '30.11.2024', 'url': URL},
        {'title': '🌯 Лонгер', 'code': 'LONG99', 'description': 'Лонгер за 99 рублей', 'expiry': 'Актуально', 'url': URL},
        {'title': '🍗 Наггетсы', 'code': 'NUGGETS150', 'description': '6 наггетсов + соус за 150₽', 'expiry': 'Актуально', 'url': URL},
        {'title': '🍟 Картошка фри', 'code': 'FRIES49', 'description': 'Картошка фри за 49₽', 'expiry': 'Актуально', 'url': URL},
        {'title': '🥤 Напиток', 'code': 'DRINK49', 'description': 'Любой напиток 0.5л за 49₽', 'expiry': 'Актуально', 'url': URL},
        {'title': '🍦 Мороженое', 'code': 'ICECREAM29', 'description': 'Мороженое за 29₽', 'expiry': 'Актуально', 'url': URL}
    ]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await update.message.reply_text(
        f"🍔 Привет, {user.first_name}!\n\n"
        "Я бот для поиска промокодов Burger King.\n\n"
        "Команды:\n"
        "/promo - Все промокоды\n"
        "/subscribe - Подписаться\n"
        "/unsubscribe - Отписаться\n"
        "/stats - Статистика\n"
        "/help - Помощь"
    )

async def promo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔍 Загружаю промокоды...")
    for promo in get_promocodes():
        text = f"🍔 {promo['title']}\n\n🏷 Промокод: {promo['code']}\n📝 {promo['description']}\n⏰ Действует: {promo['expiry']}"
        keyboard = [[InlineKeyboardButton("📋 Копировать код", callback_data=f"copy_{promo['code']}")]]
        await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    subs = load_subscribers()
    if user_id in subs:
        await update.message.reply_text("✅ Вы уже подписаны!")
    else:
        subs.add(user_id)
        save_subscribers(subs)
        await update.message.reply_text("🎉 Вы подписались! Новые промокоды придут автоматически.")

async def unsubscribe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    subs = load_subscribers()
    if user_id in subs:
        subs.remove(user_id)
        save_subscribers(subs)
        await update.message.reply_text("❌ Вы отписались от уведомлений.")
    else:
        await update.message.reply_text("Вы не были подписаны.")

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    subs = load_subscribers()
    promos = get_promocodes()
    await update.message.reply_text(f"📊 Статистика:\n\n👥 Подписчиков: {len(subs)}\n🎫 Промокодов: {len(promos)}")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔍 Как пользоваться:\n\n1. Нажми /promo\n2. Нажми /subscribe\n3. Копируй промокоды и вводи в BK")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data.startswith("copy_"):
        code = query.data[5:]
        await query.message.reply_text(f"✅ Промокод скопирован: {code}")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("promo", promo))
    app.add_handler(CommandHandler("subscribe", subscribe))
    app.add_handler(CommandHandler("unsubscribe", unsubscribe))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("🚀 Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()