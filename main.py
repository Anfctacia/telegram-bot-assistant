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
Юля Петрова 89713354421
Полина Васильева 892866925010

🚂 2 отряд 2к
Рома Романов 89519986413
Лёля Сорокина 89274101233

🚂 3 отряд 3к
Лиза Рубцова 89529058171
Аня Климова 89864544620

🚂 4 отряд 4к
Амалия Петижева 89320941297
Таня Никозова 89818657939

🚂 5 отряд 5к
Алёна Мильшина 89022187452
Ангелина Орлова 89519680213

🚂 6 отряд 6к
Александра Стрельник 89894751206
Софа Ивочкина 899361111861

🚂 7 отряд 1к
Дима Зотов 89919241726
Настя Воротилина 89017035415

🚂 8 отряд БЛК1
Аня Яковлева 89176391111
Никита Хонькин 89119991027

🚂 9 отряд БПК2
Аня Кушнаревa 89113194528
Вася Львов 89096794111
Кристина Куркина 89711847003

🚂 10 отряд БПК1
Настя Волкова 89294541411
Настя Буданцева 89004294098

🚂 11 отряд 8к
Настя Похил 89990482501
Вера Петрова 89029973036
Анфиса Филатова 89671738381

🚂 12 отряд 9к2эт
Ульяна Магаляс 89360071181
Ира Фомина 89483560664


🎆 Станционщики 🎆

👑 Директор Рузии
Дарья Александровна 89079190427

👸🏼 Зам. директора Рузии
Виктория Олеговна 89582258896

🧝🏼‍♀Начальница Рузии
Мэри Игоревна 89553444815

👩🏻 Зам. начальницы Рузии
Вероника 89583572290

🦾 Инженер
Леонид 89098335980

🤍 Регулировщик
Лиза Волобуева 89112869714

👨‍🍳 Производители
Ваня 89883567322
Даня (березки) 89052456122

🤡 Диспетчеры
Никита Яковлев 89414663245
Ира Зимина 89823538919
Саша Малахов 89465356323

👷‍♀Стрелочники
Таня Ожигина 89699495439
Настя Марчук 89170997553

💪🏻 Мотиваторы
Алёна Кияшова 89581788309
Арина Родькина 89098851254
Лёша Свидо 89926568275
Даня Лучкин 89019102755
Тоня Лучкина 89580821707

🚂 Схемотехники
Алёна Смирнова 89613721250
Вадук 89885755319
Арева 89558511370

🪗 Музыкальный проводник
Саша Гром 89616956898
Ксюша Стрелецкая 89584112889
Света Соловьева 89520472129

🔨 Старший кружовник
Маша Нестерова 89115698228

🪚 Кружовник
Дэн 89075836795
Умуля 89302445548

✍🏻 Оператор
Вета 89110338244

🎨Макетчики
Саша Кущук 89373154820
Диана Скрыпина 89367878701

🚨 МЕДКОРПУС
Дежурный номер мед.корпуса
+7 (951) 076-73-27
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
