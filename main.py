#!/usr/bin/env python3
"""
Основной файл бота для Render.com deployment
"""

import os
import datetime
import logging
import threading
import time
import schedule
import pytz
import telebot
from telebot import types

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

logger = logging.getLogger(__name__)

# Получение токена
token = os.getenv("TELEGRAM_BOT_TOKEN")
if not token:
    print("❌ TELEGRAM_BOT_TOKEN не найден!")
    exit(1)

# Создание бота
bot = telebot.TeleBot(token)

# План берпи на 30 дней
burpee_plan = [10 + i * 4 for i in range(30)]  # День 1: 10, День 2: 14, ..., День 30: 130

# Хранилище данных пользователей
user_data = {}

# Админ настройки
ADMIN_USERNAME = "veryluckyluciano"  # Админ @veryluckyluciano

def is_admin(message):
    """Проверяет, является ли пользователь администратором"""
    return message.from_user.username == ADMIN_USERNAME

def save_user_info(message):
    """Сохраняет информацию о пользователе"""
    user = message.from_user
    user_id = user.id
    
    # Создаем запись пользователя, если её нет
    if user_id not in user_data:
        user_data[user_id] = {}
    
    # Сохраняем/обновляем информацию о пользователе
    if "user_info" not in user_data[user_id]:
        user_data[user_id]["user_info"] = {
            "name": user.first_name or "Без имени",
            "full_name": f"{user.first_name or ''} {user.last_name or ''}".strip(),
            "username": user.username,
            "joined": datetime.date.today(),
            "last_seen": datetime.date.today()
        }
    else:
        # Обновляем дату последнего посещения
        user_data[user_id]["user_info"]["last_seen"] = datetime.date.today()

def get_progress_bar(completed_days, total_days=30):
    """Создает визуальную полоску прогресса"""
    percentage = (len(completed_days) / total_days) * 100
    filled = int(percentage // 10)
    empty = 10 - filled
    bar = "🟢" * filled + "⚪" * empty
    return f"{bar} {len(completed_days)}/{total_days} дней ({percentage:.0f}%)"

def get_total_reps_completed(completed_days):
    """Подсчитывает общее количество выполненных берпи"""
    total = sum(burpee_plan[day] for day in completed_days)
    return total

def get_total_reps_in_challenge():
    """Подсчитывает общее количество берпи в челлендже"""
    return sum(burpee_plan)

@bot.message_handler(commands=['start'])
def start(message):
    """Команда /start — показ описания челленджа"""
    save_user_info(message)
    keyboard = types.InlineKeyboardMarkup()
    keyboard.add(types.InlineKeyboardButton("🚀 Начать челлендж!", callback_data="start_challenge"))
    
    total_reps = get_total_reps_in_challenge()
    bot.reply_to(message,
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        "🔥 **30-ДНЕВНЫЙ ЧЕЛЛЕНДЖ БЕРПИ** 💪\n\n"
        "🎯 **Что это такое?**\n"
        "Берпи — это супер упражнение, которое прокачивает всё тело! "
        "Ты будешь делать их каждый день, постепенно увеличивая количество.\n\n"
        "📈 **План тренировок:**\n"
        "• День 1: 10 берпи\n"
        "• День 15: 66 берпи\n"
        "• День 30: 130 берпи\n"
        f"• **Всего за челлендж: {total_reps} берпи!**\n\n"
        "⏰ **Напоминания:**\n"
        "Каждый день в 18:00 МСК я буду напоминать тебе о тренировке!\n\n"
        "📊 **Прогресс:**\n"
        "Отслеживай свой прогресс с визуальной шкалой выполнения.\n\n"
        "💡 **Польза берпи:**\n"
        "• Кардио и силовая нагрузка\n"
        "• Работают все группы мышц\n"
        "• Улучшается выносливость\n"
        "• Сжигается много калорий\n\n"
        "Готов принять вызов? 🔥",
        reply_markup=keyboard, parse_mode='Markdown'
    )

@bot.message_handler(commands=['today'])
def today(message):
    """Команда /today — напоминание на сегодня"""
    save_user_info(message)
    user_id = message.from_user.id
    if user_id not in user_data:
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("🚀 Начать челлендж!", callback_data="start_challenge"))
        bot.reply_to(message, "❗ Сначала запусти челлендж!", reply_markup=keyboard)
        return

    start_date = user_data[user_id]["start_date"]
    today = datetime.date.today()
    day_index = (today - start_date).days

    if 0 <= day_index < len(burpee_plan):
        reps = burpee_plan[day_index]
        completed_days = user_data[user_id]["completed_days"]
        progress_bar = get_progress_bar(completed_days)
        total_completed = get_total_reps_completed(completed_days)
        
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("✅ Сделано!", callback_data=f"done_{day_index}"))
        
        if day_index in completed_days:
            bot.reply_to(message,
                f"✅ **День {day_index + 1}: {reps} берпи уже выполнены!**\n\n"
                f"📊 **Прогресс челленджа:**\n{progress_bar}\n\n"
                f"🔥 **Всего берпи выполнено: {total_completed}**\n"
                f"💪 Отличная работа! Продолжай в том же духе!",
                parse_mode='Markdown'
            )
        else:
            bot.reply_to(message,
                f"🏃‍♂️ **День {day_index + 1}: сделай {reps} берпи!**\n\n"
                f"📊 **Текущий прогресс:**\n{progress_bar}\n\n"
                f"🔥 **Берпи выполнено: {total_completed}**\n"
                f"💪 Нажми кнопку ниже, когда закончишь:",
                reply_markup=keyboard, parse_mode='Markdown'
            )
    elif day_index >= len(burpee_plan):
        completed_days = user_data[user_id]["completed_days"]
        total_completed = get_total_reps_completed(completed_days)
        total_possible = get_total_reps_in_challenge()
        
        bot.reply_to(message,
            f"🎉 **Поздравляю! Ты завершил 30-дневный челлендж берпи!**\n\n"
            f"🏆 **Финальная статистика:**\n"
            f"📅 Дней выполнено: {len(completed_days)}/30\n"
            f"💪 Берпи выполнено: {total_completed}/{total_possible}\n\n"
            f"🔥 **Ты молодец! Теперь ты можешь гордиться собой!**",
            parse_mode='Markdown'
        )
    else:
        keyboard = types.InlineKeyboardMarkup()
        keyboard.add(types.InlineKeyboardButton("🚀 Начать челлендж!", callback_data="start_challenge"))
        bot.reply_to(message, "🔮 Челлендж ещё не начался. Используй кнопку ниже!", reply_markup=keyboard)

@bot.message_handler(commands=['help'])
def help_command(message):
    """Команда /help"""
    save_user_info(message)
    bot.reply_to(message,
        "🤖 Справка по боту 30-дневного челленджа берпи\n\n"
        "🔥 Этот бот поможет тебе:\n"
        "• Провести 30-дневный челлендж берпи\n"
        "• Отслеживать прогресс тренировок\n"
        "• Получать ежедневные напоминания\n\n"
        "📋 Команды:\n"
        "/start - Запустить челлендж\n"
        "/today - Задание на сегодня\n"
        "/commands - Список всех команд\n"
        "/help - Эта справка\n\n"
        "💪 Помни: главное — постоянство, а не скорость!"
    )

@bot.message_handler(commands=['users'])
def users_command(message):
    """Команда /users — только для администратора"""
    save_user_info(message)
    
    if not is_admin(message):
        bot.reply_to(message, "⛔ У тебя нет доступа к этой команде.")
        return
    
    if not user_data:
        bot.reply_to(message, "📭 Пока никто не запустил бота.")
        return
    
    # Формируем список пользователей
    text = "👥 **ПОЛЬЗОВАТЕЛИ БОТА:**\n\n"
    
    active_users = 0
    challenge_users = 0
    
    for user_id, data in user_data.items():
        user_info = data.get("user_info", {})
        name = user_info.get("full_name", "Неизвестный")
        username = f"@{user_info.get('username')}" if user_info.get('username') else "(нет username)"
        joined = user_info.get("joined", "неизвестно")
        last_seen = user_info.get("last_seen", "неизвестно")
        
        # Проверяем, начинал ли пользователь челлендж
        has_challenge = "start_date" in data
        completed_days = len(data.get("completed_days", []))
        
        status = "🟢 Активен" if has_challenge else "⚪ Не начинал"
        if has_challenge:
            challenge_users += 1
            if completed_days > 0:
                active_users += 1
        
        text += f"• **{name}** {username}\n"
        text += f"  └ Статус: {status}\n"
        text += f"  └ Регистрация: {joined}\n"
        text += f"  └ Последний визит: {last_seen}\n"
        
        if has_challenge:
            start_date = data.get("start_date", "неизвестно")
            total_reps = get_total_reps_completed(data.get("completed_days", []))
            text += f"  └ Начал челлендж: {start_date}\n"
            text += f"  └ Прогресс: {completed_days}/30 дней, {total_reps} берпи\n"
            text += f"  └ Username: {username}\n"
        text += "\n"
    
    # Статистика
    total_users = len(user_data)
    text += f"📊 **СТАТИСТИКА:**\n"
    text += f"👥 Всего пользователей: {total_users}\n"
    text += f"🚀 Начали челлендж: {challenge_users}\n"
    text += f"💪 Активные (выполняют): {active_users}\n"
    
    bot.reply_to(message, text, parse_mode='Markdown')

@bot.message_handler(commands=['commands', 'menu'])
def commands_list(message):
    """Команда /commands или /menu — список доступных команд"""
    save_user_info(message)
    
    commands_text = (
        "🤖 **ДОСТУПНЫЕ КОМАНДЫ:**\n\n"
        
        "🚀 **/start** - Запустить челлендж берпи\n"
        "└ Показывает описание и запускает 30-дневный челлендж\n\n"
        
        "📅 **/today** - Задание на сегодня\n"
        "└ Показывает текущее задание и прогресс\n\n"
        
        "📋 **/commands** или **/menu** - Этот список команд\n"
        "└ Показывает все доступные команды\n\n"
        
        "❓ **/help** - Справка по боту\n"
        "└ Подробная информация о челлендже\n\n"
        
        "💡 **КАК ПОЛЬЗОВАТЬСЯ:**\n"
        "1️⃣ Напиши /start и нажми кнопку запуска\n"
        "2️⃣ Каждый день используй /today для получения задания\n"
        "3️⃣ Выполняй берпи и нажимай кнопку \"✅ Сделано!\"\n"
        "4️⃣ Получай напоминания в 18:00 МСК\n"
        "5️⃣ Отслеживай свой прогресс в реальном времени\n\n"
        
        "🔥 **ЦЕЛЬ:** Выполнить 30-дневный челлендж берпи!\n"
        "💪 **РЕЗУЛЬТАТ:** Улучшение физической формы и выносливости!"
    )
    
    bot.reply_to(message, commands_text, parse_mode='Markdown')

@bot.callback_query_handler(func=lambda call: True)
def button(call):
    """Обработка inline кнопок"""
    bot.answer_callback_query(call.id)
    user_id = call.from_user.id
    
    if call.data == "start_challenge":
        # Начало челленджа
        if user_id not in user_data:
            user_data[user_id] = {}
        user_data[user_id].update({
            "start_date": datetime.date.today(),
            "completed_days": []
        })
        progress_bar = get_progress_bar([])
        total_reps = get_total_reps_in_challenge()
        
        bot.edit_message_text(
            f"🚀 **Челлендж запущен!** 🔥\n\n"
            f"📅 **Дата старта:** {datetime.date.today().strftime('%d.%m.%Y')}\n\n"
            f"📊 **Твой прогресс:**\n{progress_bar}\n\n"
            f"💪 **Всего берпи в челлендже:** {total_reps}\n\n"
            f"⏰ **Напоминания:** каждый день в 18:00 МСК\n\n"
            f"🏃‍♂️ Используй /today чтобы узнать задание на сегодня!\n"
            f"Удачи в челлендже! 💪",
            call.message.chat.id, call.message.message_id, parse_mode='Markdown'
        )
        return
    
    # Обработка кнопки "Сделано"
    if call.data.startswith("done_"):
        day_index = int(call.data.split("_")[1])

        if user_id not in user_data:
            keyboard = types.InlineKeyboardMarkup()
            keyboard.add(types.InlineKeyboardButton("🚀 Начать челлендж!", callback_data="start_challenge"))
            bot.edit_message_text("❗ Сначала запусти челлендж!", 
                                 call.message.chat.id, call.message.message_id, reply_markup=keyboard)
            return

        if day_index not in user_data[user_id]["completed_days"]:
            user_data[user_id]["completed_days"].append(day_index)
            reps = burpee_plan[day_index]
            completed_days = user_data[user_id]["completed_days"]
            progress_bar = get_progress_bar(completed_days)
            total_completed = get_total_reps_completed(completed_days)
            
            # Проверка завершения челленджа
            if len(completed_days) == 30:
                total_possible = get_total_reps_in_challenge()
                bot.edit_message_text(
                    f"🎉 **ЧЕЛЛЕНДЖ ЗАВЕРШЕН!** 🏆\n\n"
                    f"✅ **День {day_index + 1} выполнен!** ({reps} берпи)\n\n"
                    f"🏅 **ФИНАЛЬНАЯ СТАТИСТИКА:**\n"
                    f"📅 Дней выполнено: 30/30\n"
                    f"💪 Берпи выполнено: {total_completed}/{total_possible}\n\n"
                    f"🔥 **Поздравляю! Ты прошел весь 30-дневный челлендж!**\n"
                    f"💎 Теперь ты настоящий воин берпи!",
                    call.message.chat.id, call.message.message_id, parse_mode='Markdown'
                )
            else:
                bot.edit_message_text(
                    f"✅ **День {day_index + 1} выполнен!** ({reps} берпи)\n\n"
                    f"📊 **Прогресс челленджа:**\n{progress_bar}\n\n"
                    f"🔥 **Всего берпи выполнено: {total_completed}**\n"
                    f"💪 Отличная работа! Продолжай в том же духе!\n\n"
                    f"🚀 Завтра используй /today для нового задания!",
                    call.message.chat.id, call.message.message_id, parse_mode='Markdown'
                )
        else:
            completed_days = user_data[user_id]["completed_days"]
            progress_bar = get_progress_bar(completed_days)
            bot.edit_message_text(
                f"✅ **Ты уже отметил день {day_index + 1} как выполненный!**\n\n"
                f"📊 **Текущий прогресс:**\n{progress_bar}\n\n"
                f"💪 Продолжай в том же духе!",
                call.message.chat.id, call.message.message_id, parse_mode='Markdown'
            )

def send_daily_reminder():
    """Отправляет ежедневные напоминания всем активным пользователям"""
    moscow_tz = pytz.timezone('Europe/Moscow')
    today = datetime.date.today()
    
    for user_id, user_info in user_data.items():
        try:
            start_date = user_info["start_date"]
            day_index = (today - start_date).days
            
            # Проверяем, что челлендж активен (не завершен)
            if 0 <= day_index < len(burpee_plan):
                completed_days = user_info["completed_days"]
                
                # Если день еще не выполнен
                if day_index not in completed_days:
                    reps = burpee_plan[day_index]
                    progress_bar = get_progress_bar(completed_days)
                    total_completed = get_total_reps_completed(completed_days)
                    
                    keyboard = types.InlineKeyboardMarkup()
                    keyboard.add(types.InlineKeyboardButton("✅ Сделано!", callback_data=f"done_{day_index}"))
                    
                    reminder_text = (
                        f"⏰ **Время тренировки!** 🔥\n\n"
                        f"🏃‍♂️ **День {day_index + 1}: сделай {reps} берпи!**\n\n"
                        f"📊 **Текущий прогресс:**\n{progress_bar}\n\n"
                        f"🔥 **Берпи выполнено: {total_completed}**\n\n"
                        f"💪 Время показать, на что ты способен!\n"
                        f"Нажми кнопку, когда закончишь:"
                    )
                    
                    bot.send_message(
                        user_id, 
                        reminder_text, 
                        reply_markup=keyboard, 
                        parse_mode='Markdown'
                    )
                    logger.info(f"Отправлено напоминание пользователю {user_id} на день {day_index + 1}")
        except Exception as e:
            logger.error(f"Ошибка отправки напоминания пользователю {user_id}: {e}")

def run_scheduler():
    """Запуск планировщика в отдельном потоке с обработкой ошибок"""
    # Настройка времени для московской зоны (18:00 МСК)
    schedule.every().day.at("15:00").do(send_daily_reminder)  # 18:00 МСК = 15:00 UTC
    
    logger.info("Планировщик напоминаний запущен (18:00 МСК)")
    
    while True:
        try:
            schedule.run_pending()
            time.sleep(60)  # Проверка каждую минуту
        except Exception as e:
            logger.error(f"Ошибка в планировщике: {e}")
            time.sleep(60)  # Ждем минуту перед следующей попыткой

def main():
    """
    Основная функция запуска приложения
    """
    try:
        # Запуск планировщика напоминаний в отдельном потоке
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()
        
        # Удаление webhook перед запуском polling
        bot.remove_webhook()
        
        # Запуск бота
        logger.info("🤖 Бот челленджа берпи запущен!")
        logger.info("⏰ Ежедневные напоминания настроены на 18:00 МСК")
        bot.polling(none_stop=True, interval=1, timeout=20)
        
    except Exception as e:
        logger.error(f"Критическая ошибка при запуске бота: {e}")
        raise

if __name__ == "__main__":
    main()

    from flask import Flask
    import os

    app = Flask(__name__)


    @app.route('/')
    def home():
        return "👋 Привет от Flask-сервера на Render!"


    if __name__ == '__main__':
        port = int(os.environ.get('PORT', 5000))  # Render передаёт порт через переменную окружения
        app.run(host='0.0.0.0', port=port)R