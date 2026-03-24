import sqlite3
import secrets
import string
import re
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes

# Токен из переменных окружения (настройте в Render)
BOT_TOKEN = os.environ.get("BOT_TOKEN", "8612183343:AAH_8hTxDS5qzHR3gulLh32OSHQRk1MaGTc")
ADMIN_IDS = [8612183343]  # Ваш Telegram ID

# ============================================
# БАЗА ДАННЫХ
# ============================================

def init_db():
    conn = sqlite3.connect('keys.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS keys
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  key TEXT UNIQUE,
                  status TEXT DEFAULT 'active',
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                  activated_by INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY,
                  username TEXT,
                  key_count INTEGER DEFAULT 0,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

def generate_key():
    chars = string.ascii_uppercase + string.digits
    chars = chars.replace('0', '').replace('O', '').replace('1', '').replace('I', '')
    while True:
        part1 = ''.join(secrets.choice(chars) for _ in range(4))
        part2 = ''.join(secrets.choice(chars) for _ in range(4))
        part3 = ''.join(secrets.choice(chars) for _ in range(4))
        new_key = f"AKS-{part1}-{part2}-{part3}"
        conn = sqlite3.connect('keys.db')
        c = conn.cursor()
        c.execute('SELECT id FROM keys WHERE key = ?', (new_key,))
        if not c.fetchone():
            conn.close()
            return new_key
        conn.close()

def activate_key(key, user_id, username):
    conn = sqlite3.connect('keys.db')
    c = conn.cursor()
    c.execute('SELECT key, status FROM keys WHERE key = ?', (key,))
    result = c.fetchone()
    if not result:
        conn.close()
        return False, "❌ Ключ не найден"
    if result[1] == 'used':
        conn.close()
        return False, "❌ Ключ уже использован"
    c.execute('UPDATE keys SET status = "used", activated_by = ? WHERE key = ?', (user_id, key))
    c.execute('INSERT INTO users (id, username, key_count) VALUES (?, ?, 1) ON CONFLICT(id) DO UPDATE SET key_count = key_count + 1', (user_id, username))
    conn.commit()
    conn.close()
    return True, "✅ Ключ активирован!"

init_db()

# ============================================
# КЛАВИАТУРЫ
# ============================================

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💰 Купить лицензию", callback_data="buy")],
        [InlineKeyboardButton("🔑 Активировать ключ", callback_data="activate")],
        [InlineKeyboardButton("❓ Помощь", callback_data="help")],
    ])

def back_keyboard():
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Назад", callback_data="back")]])

# ============================================
# ОБРАБОТЧИКИ
# ============================================

async def start(update: Update, context):
    user = update.effective_user
    await update.message.reply_text(
        f"🎮 *AKS Оптимизатор*\n\n"
        f"👤 Пользователь: {user.first_name}\n\n"
        f"⚡ Профессиональная оптимизация Windows\n"
        f"💰 PRO лицензия: 100 руб / 1 евро\n\n"
        f"👇 Выберите действие:",
        reply_markup=main_menu(),
        parse_mode='Markdown'
    )

async def handle_callback(update: Update, context):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "back":
        await query.edit_message_text("🏠 Главное меню:", reply_markup=main_menu())

    elif data == "buy":
        keyboard = [
            [InlineKeyboardButton("🇷🇺 100 руб (СБП)", callback_data="pay_rub_sbp")],
            [InlineKeyboardButton("🇷🇺 100 руб (Tinkoff)", callback_data="pay_rub_tinkoff")],
            [InlineKeyboardButton("🌍 1 евро (PayPal)", callback_data="pay_eur")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back")]
        ]
        await query.edit_message_text(
            "💰 *Покупка лицензии*\n\n"
            "💵 Стоимость: 100 руб / 1 евро\n\n"
            "👇 Выберите способ оплаты:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )

    elif data == "pay_rub_sbp":
        new_key = generate_key()
        context.user_data['pending_key'] = new_key
        text = (
            f"💳 *Оплата 100 руб (СБП)*\n\n"
            f"🔑 *Реквизиты:*\n"
            f"📱 Номер телефона: +7 999 123-45-67\n\n"
            f"🔑 *Ваш ключ:* `{new_key}`\n\n"
            f"📝 *Инструкция:*\n"
            f"1️⃣ Переведите 100 руб\n"
            f"2️⃣ В комментарии укажите ID: `{update.effective_user.id}`\n"
            f"3️⃣ Нажмите '✅ Я оплатил'\n\n"
            f"💬 Вопросы: @AKS_Optimizer_support"
        )
        keyboard = [[InlineKeyboardButton("✅ Я оплатил", callback_data="confirm")], [InlineKeyboardButton("🔙 Назад", callback_data="buy")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

    elif data == "pay_rub_tinkoff":
        new_key = generate_key()
        context.user_data['pending_key'] = new_key
        text = (
            f"💳 *Оплата 100 руб (Tinkoff)*\n\n"
            f"🔑 *Реквизиты:*\n"
            f"💳 Карта: 5536 9134 5678 9012\n"
            f"📱 Телефон: +7 999 123-45-67\n\n"
            f"🔑 *Ваш ключ:* `{new_key}`\n\n"
            f"📝 *Инструкция:*\n"
            f"1️⃣ Переведите 100 руб\n"
            f"2️⃣ В комментарии укажите ID: `{update.effective_user.id}`\n"
            f"3️⃣ Нажмите '✅ Я оплатил'\n\n"
            f"💬 Вопросы: @AKS_Optimizer_support"
        )
        keyboard = [[InlineKeyboardButton("✅ Я оплатил", callback_data="confirm")], [InlineKeyboardButton("🔙 Назад", callback_data="buy")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

    elif data == "pay_eur":
        new_key = generate_key()
        context.user_data['pending_key'] = new_key
        text = (
            f"💳 *Оплата 1 евро (PayPal)*\n\n"
            f"🔑 *Реквизиты:*\n"
            f"💸 paypal.me/aks_optimizer\n\n"
            f"🔑 *Ваш ключ:* `{new_key}`\n\n"
            f"📝 *Инструкция:*\n"
            f"1️⃣ Переведите 1 евро\n"
            f"2️⃣ В комментарии укажите ID: `{update.effective_user.id}`\n"
            f"3️⃣ Нажмите '✅ Я оплатил'\n\n"
            f"💬 Вопросы: @AKS_Optimizer_support"
        )
        keyboard = [[InlineKeyboardButton("✅ Я оплатил", callback_data="confirm")], [InlineKeyboardButton("🔙 Назад", callback_data="buy")]]
        await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')

    elif data == "confirm":
        user = update.effective_user
        pending_key = context.user_data.get('pending_key')
        if not pending_key:
            await query.edit_message_text("❌ Ошибка", reply_markup=back_keyboard())
            return
        
        for admin_id in ADMIN_IDS:
            try:
                await context.bot.send_message(
                    admin_id,
                    f"💰 *НОВАЯ ЗАЯВКА!*\n\n"
                    f"👤 {user.first_name}\n"
                    f"🆔 ID: {user.id}\n"
                    f"🔑 Ключ: `{pending_key}`\n\n"
                    f"Активируйте: `/activate {pending_key} {user.id}`",
                    parse_mode='Markdown'
                )
            except:
                pass
        
        await query.edit_message_text(
            f"✅ *Заявка отправлена!*\n\n"
            f"🔑 Ваш ключ: `{pending_key}`\n\n"
            f"⏱️ После проверки оплаты ключ активируют\n"
            f"💬 Вопросы: @AKS_Optimizer_support",
            reply_markup=back_keyboard(),
            parse_mode='Markdown'
        )

    elif data == "activate":
        await query.edit_message_text(
            "🔑 *Активация лицензии*\n\n"
            "Отправьте ключ в формате: `AKS-XXXX-XXXX-XXXX`\n\n"
            "Пример: `AKS-8K9M-2N7P-4R5T`",
            reply_markup=back_keyboard(),
            parse_mode='Markdown'
        )
        context.user_data['waiting_for_key'] = True

    elif data == "help":
        help_text = (
            f"❓ *Помощь*\n\n"
            f"🔑 *Как активировать ключ?*\n"
            f"1. Нажмите 'Активировать ключ'\n"
            f"2. Введите ключ в формате AKS-XXXX-XXXX-XXXX\n\n"
            f"💰 *Как купить?*\n"
            f"1. Нажмите 'Купить лицензию'\n"
            f"2. Выберите способ оплаты\n"
            f"3. Переведите сумму по реквизитам\n"
            f"4. Нажмите 'Я оплатил'\n\n"
            f"💬 *Поддержка:* @AKS_Optimizer_support"
        )
        await query.edit_message_text(help_text, reply_markup=back_keyboard(), parse_mode='Markdown')

async def handle_message(update: Update, context):
    if context.user_data.get('waiting_for_key'):
        key = update.message.text.strip().upper()
        if not re.match(r'^AKS-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$', key):
            await update.message.reply_text("❌ Неверный формат", reply_markup=back_keyboard())
            return
        
        user = update.effective_user
        success, msg = activate_key(key, user.id, user.username or user.first_name)
        
        if success:
            await update.message.reply_text(
                f"{msg}\n\n🎉 Поздравляем! Вы активировали PRO версию!",
                reply_markup=back_keyboard()
            )
        else:
            await update.message.reply_text(msg, reply_markup=back_keyboard())
        
        context.user_data['waiting_for_key'] = False

# ============================================
# АДМИН-КОМАНДЫ
# ============================================

async def admin_activate(update: Update, context):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Нет доступа")
        return
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Использование: /activate КЛЮЧ ID")
        return
    key = args[0].upper()
    user_id = int(args[1])
    success, msg = activate_key(key, user_id, f"user_{user_id}")
    await update.message.reply_text(msg)
    if success:
        try:
            await context.bot.send_message(user_id, f"✅ {msg}")
        except:
            pass

async def admin_gen(update: Update, context):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("⛔ Нет доступа")
        return
    new_key = generate_key()
    await update.message.reply_text(f"✅ Ключ: `{new_key}`", parse_mode='Markdown')

# ============================================
# ЗАПУСК
# ============================================

def main():
    print("🤖 Запуск AKS Optimizer Bot...")
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("activate", admin_activate))
    app.add_handler(CommandHandler("gen", admin_gen))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("✅ Бот запущен!")
    app.run_polling()

if __name__ == "__main__":
    main()