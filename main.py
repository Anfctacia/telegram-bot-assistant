import logging
import os
from dotenv import load_dotenv
import json
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

load_dotenv()

# --- КОНФИГУРАЦИЯ ---
TELEGRAM_BOT_TOKEN = "8570865510:AAG3yaADr0akSzajJLg81XsYGAO31YvBB7I"
ADMIN_CHAT_ID = "1672949114"

# Папка для фото
REPORT_PHOTO_DIR = "report_photos"
if not os.path.exists(REPORT_PHOTO_DIR):
    os.makedirs(REPORT_PHOTO_DIR)

# --- ЛОГГИРОВАНИЕ ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- ДАННЫЕ ---

SHTATKA_DATA = """

🚂 1 отряд 10к
Юлия Петрова 8(916)*******
Полина Васильева 8(904)*******

🚂 2 отряд 2к
Роман Романов 8(985)*******
Леонид Сорокин 8(910)*******

🚂 3 отряд 3к
Лиза Рубинова 8(920)*******
Аня Климова 8(999)*******

🚂 4 отряд 4к
Аня Пителина 8(916)*******
Татьяна Никонова 8(920)*******

🚂 5 отряд 5к
Алёна Меньшина 8(910)*******
Ангелина Орлова 8(910)*******

🚂 6 отряд 6к
Александра Стрельцова 8(915)*******
София Ишутина 8(901)*******

🚂 7 отряд 1к
Дмитрий Зотов 8(999)*******
Анастасия Смирнова 8(910)*******

🚂 8 отряд БЛК1
Оля Яковлева 8(904)*******
Никита Ходькин 8(985)*******

🚂 9 отряд БПК2
Вася Львов 8(915)*******
Кристина Кузьмина 8(920)*******

🚂 10 отряд БПК1
Настя Волкова 8(916)*******
Лиза Карпова 8(916)*******

🚂 11 отряд 8к
Настя Петрова 8(985)*******
Вера Филатова 8(999)*******
Анфиса Климова 8(999)*******

🚂 12 отряд 9к2эт
Ульяна Прохорова 8(916)*******
Женя Фомина 8(910)*******


🎆 Внеотрядники 🎆

👑 Директор лагеря
Дарья Александровна 8(985)*******

👸🏼 Зам. директора лагеря
Виктория Олеговна 8(904)*******

🧝🏼‍♀ Начальница базы
Мария Игоревна 8(904)*******

👩🏻 Зам. начальницы базы
Вероника Сергеевна 8(916)*******

🦾 Инженер
Леонид Павлович 8(985)*******

🤍 Старший вожатый
Елизавета Воробьева 8(999)*******

👨‍🍳 Саршие воспитатели
Иван Иванов 8(910)*******
Даниил Берёзкин 8(920)*******

🤡 Культорги
Никита 8(916)*******
Ирина 8(904)*******
Саша 8(916)*******

👷‍♀ Стрелочники
Таня Александрова 8(910)*******
Настя Свиридова 8(916)*******

💪🏻 Физруки
Алёна 8(915)*******
Арина 8(910)*******
Алексей 8(916)*******
Даниил 8(920)*******
Антонина 8(999)*******

🚂 Игротехники
Алёна Банина 8(904)*******
Владимир Демидов 8(916)*******
Арина Еванова 8(904)*******

🪗 Техники
Александр Гусев 8(999)*******
Ксюша Зимина 8(910)*******
Светлана Карпина 8(920)*******

🔨 Старший кружковод
Мария Нестерова 8(916)*******

🪚 Кружководы
Даниил Королев 8(999)*******
Ульяна Мухина 8(916)*******

✍🏻 Фотограф
Виктория Тетерина 8(985)*******

🎨 Оформители
Александр Серов 8(916)*******
Диана Чистова 8(920)*******

🚨 МЕДКОРПУС
Дежурный номер мед.корпуса
8(910)*******
"""

# Рейтинг
RATING_DATA = {
    'last_updated': datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
    'platforms': {
        '1': 28.5, '2': 38, '3': 12.5, '4': 5.5, '5': 8, '6': 18,
        '7': 11, '8': 41, '9': 23, '10': 17.5, '11': 39.5, '12': 27
    }
}

PLAN_DAY_FILE = "plan_day.jpg"

def get_rating_message():
    """Формирует сообщение с рейтингом."""
    message = f"🏆 Рейтинг отрядов (актуально на {RATING_DATA['last_updated']}):\n\n"
    for platform, value in RATING_DATA['platforms'].items():
        message += f"🔹 {platform} отряд - {value} баллов\n"
    return message

def get_main_keyboard():
    """Создает основную клавиатуру меню."""
    keyboard = [
        [InlineKeyboardButton("📋 Штатка", callback_data='shtatka')],
        [InlineKeyboardButton("🏆 Рейтинг", callback_data='rating')],
        [InlineKeyboardButton("📅 План дня", callback_data='plan_day')],
        [InlineKeyboardButton("📸 Отчёт (фото)", callback_data='report_photo')],
    ]
    return InlineKeyboardMarkup(keyboard)

async def show_menu_after_command(message, text="Выберите раздел:"):
    """Показывает меню после выполнения команды."""
    await message.reply_text(text, reply_markup=get_main_keyboard())

# --- ОСНОВНЫЕ КОМАНДЫ ---

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик команды /start."""
    await update.message.reply_text(
        '🚂 Добро пожаловать в AtmoBot!\n\nВыберите раздел:', 
        reply_markup=get_main_keyboard()
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик нажатий на кнопки."""
    query = update.callback_query
    await query.answer()

    if query.data == 'shtatka':
        await query.message.reply_text(SHTATKA_DATA)
        await show_menu_after_command(query.message)
    elif query.data == 'rating':
        await query.message.reply_text(get_rating_message())
        await show_menu_after_command(query.message)
    elif query.data == 'plan_day':
        if os.path.exists(PLAN_DAY_FILE):
            with open(PLAN_DAY_FILE, 'rb') as photo:
                await query.message.reply_photo(photo, caption="📅 План дня")
        else:
            await query.message.reply_text("❌ Файл с планом дня не найден.")
        await show_menu_after_command(query.message)
    elif query.data == 'report_photo':
        # ТОЛЬКО запрос на отправку фото, меню НЕ показываем
        await query.message.reply_text("📸 Отправьте фотографию для отчёта. Она будет сохранена.")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Обработчик для сохранения фотографий."""
    try:
        if update.message.photo:
            # Получаем файл фото
            photo_file = await update.message.photo[-1].get_file()
            
            # Создаем имя файла
            filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
            filepath = os.path.join(REPORT_PHOTO_DIR, filename)
            
            # Скачиваем фото используя download
            await photo_file.download_to_drive(filepath)
            
            await update.message.reply_text("✅ Фото отчёта успешно сохранено!")
            # ТЕПЕРЬ показываем меню после успешного сохранения
            await show_menu_after_command(update.message)
        else:
            await update.message.reply_text("❌ Пожалуйста, отправьте фото.")
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка при сохранении фото: {str(e)}")

# --- КОМАНДЫ АДМИНИСТРАТОРА ---

def is_admin(user_id: int) -> bool:
    return str(user_id) == ADMIN_CHAT_ID

async def admin_upload_plan_day(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Загрузка плана дня."""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ У вас нет прав.")
        return
    
    if update.message.photo:
        try:
            # Получаем файл фото
            photo_file = await update.message.photo[-1].get_file()
            
            # Скачиваем фото как план дня
            await photo_file.download_to_drive(PLAN_DAY_FILE)
            
            await update.message.reply_text("✅ План дня успешно загружен!")
            await show_menu_after_command(update.message)
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка при сохранении плана дня: {str(e)}")
    else:
        await update.message.reply_text("❌ Отправьте фото с командой.")

# --- ЗАПУСК БОТА ---

def main() -> None:
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    # Команды
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin_upload_plan_day", admin_upload_plan_day))

    # Кнопки
    application.add_handler(CallbackQueryHandler(button_callback))

    # Фото
    application.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, handle_photo))

    logger.info("Бот запущен...")
    application.run_polling()

if __name__ == "__main__":
    main()
