from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application, 
    CommandHandler, 
    CallbackQueryHandler, 
    ContextTypes, 
    MessageHandler, 
    filters, 
    ConversationHandler
)
import asyncio
import logging

# Включаем логирование - ИСПРАВЛЕНО asime -> asctime
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Определяем состояние ожидания комментария
WAITING_FOR_COMMENT = 1

# URL изображения из Imgur
PHOTO_URL = "https://i.postimg.cc/sD2yN9cK/photo-2025-12-14-18-56-17.jpg"

# ID группы для отправки уведомлений
GROUP_CHAT_ID = -1003729458577  # Убедитесь, что этот ID правильный

async def send_welcome_with_photo(chat_id, context, reply_markup):
    """Отправляет приветственное сообщение с фото и меню"""
    try:
        # Отправляем фото по URL с подписью
        await context.bot.send_photo(
            chat_id=chat_id,
            photo=PHOTO_URL,
            caption="🏮 *Добро пожаловать в RoofTop!* 🏮\n\n"
                   "Мы рады видеть вас в наших лофтах.\n"
                   "Выберите нужную опцию из меню ниже:",
            parse_mode="Markdown",
            reply_markup=reply_markup
        )
        logger.info(f"Фото отправлено пользователю {chat_id}")
    except Exception as e:
        logger.error(f"Ошибка при отправке фото: {e}")
        # Если не удалось отправить фото, отправляем только текст
        await context.bot.send_message(
            chat_id=chat_id,
            text="🏮 *Добро пожаловать в RoofTop!* 🏮\n\n"
                 "Мы рады видеть вас в наших лофтах.\n"
                 "Выберите нужную опцию из меню ниже:",
            parse_mode="Markdown",
            reply_markup=reply_markup
        )

# Функция, которая отправляет панель выбора
async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, is_new_message: bool = True) -> None:
    """Универсальная функция для показа меню с фото"""
    keyboard = [
            [InlineKeyboardButton("👨‍💼 Позвать Администратора", callback_data="panel_1")],
            [InlineKeyboardButton("💨 Позвать Кальянного Мастера", callback_data="panel_2")],
            [InlineKeyboardButton("📋 Меню", callback_data="panel_3")],
            [InlineKeyboardButton("✨ Дополнительные Услуги", callback_data="panel_4")],
            [InlineKeyboardButton("📞 Связь с Администратором", callback_data="support")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    try:
        if is_new_message:
            # Для новых сообщений отправляем фото с меню
            if update.message:
                chat_id = update.message.chat_id
                await send_welcome_with_photo(chat_id, context, reply_markup)
            elif update.callback_query:
                chat_id = update.callback_query.message.chat_id
                # Удаляем старое сообщение и отправляем новое с фото
                try:
                    await update.callback_query.message.delete()
                except:
                    pass
                await send_welcome_with_photo(chat_id, context, reply_markup)
        else:
            # Для редактирования существующих сообщений - ИСПРАВЛЕНО
            if update.callback_query and update.callback_query.message.text:
                await update.callback_query.edit_message_text(
                    text="🏮 *RoofTop - Главное меню* 🏮\n\n"
                         "Выберите нужную опцию:",
                    parse_mode="Markdown",
                    reply_markup=reply_markup
                )
    except Exception as e:
        logger.error(f"Ошибка в show_menu: {e}")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Обработчик команды /start"""
    logger.info(f"Пользователь {update.effective_user.id} запустил бота")
    await show_menu(update, context, is_new_message=True)
    return ConversationHandler.END

async def auto_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Автоматически отправляет меню при любом сообщении"""
    logger.info(f"Автоматическое меню для пользователя {update.effective_user.id}")
    await show_menu(update, context, is_new_message=True)

# Функция обработки нажатий на кнопки
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    
    logger.info(f"Нажата кнопка: {query.data} от пользователя {query.from_user.id}")
    
    try:
        # Очищаем предыдущие данные пользователя при новом действии
        if query.data in ["panel_1", "panel_2"]:
            context.user_data['request_type'] = "Администратора" if query.data == "panel_1" else "Кальянного мастера"
            # ИСПРАВЛЕНО: проверяем, можно ли редактировать сообщение
            if query.message.text:
                await query.edit_message_text(
                    text=f"👤 Вы вызываете {context.user_data['request_type']}.\n\n"
                         f"📝 Пожалуйста, напишите номер вашей беседки или лофта и комментарий:"
                )
            else:
                await query.message.reply_text(
                    text=f"👤 Вы вызываете {context.user_data['request_type']}.\n\n"
                         f"📝 Пожалуйста, напишите номер вашей беседки или лофта и комментарий:"
                )
            return WAITING_FOR_COMMENT
            
        elif query.data == "panel_3":
            # ИСПРАВЛЕНО: проверяем, можно ли редактировать сообщение
            if query.message.text:
                await query.edit_message_text(
                    text="🍽 *Меню RoofTop*\n\n"
                         "Вы выбрали раздел Меню.\n"
                         "Ознакомьтесь с нашим меню по ссылке ниже:\n"
                         "🔗 https://menu.restik.com/rooftop#chajkofevoda",
                    parse_mode="Markdown"
                )
            else:
                await query.message.reply_text(
                    text="🍽 *Меню RoofTop*\n\n"
                         "Вы выбрали раздел Меню.\n"
                         "Ознакомьтесь с нашим меню по ссылке ниже:\n"
                         "🔗 https://menu.restik.com/rooftop#chajkofevoda",
                    parse_mode="Markdown"
                )
            # Показываем меню снова через 3 секунды
            await asyncio.sleep(3)
            await show_menu(update, context, is_new_message=True)
            return ConversationHandler.END

        elif query.data == "panel_4":
            # ИСПРАВЛЕНО: проверяем, можно ли редактировать сообщение
            if query.message.text:
                await query.edit_message_text(
                    text="🎯 *Дополнительные услуги*\n\n"
                         "✨ Ведро льда / Безлимитный лёд\n"
                         "🎮 Поздравление от Мишки\n"
                         "🎤 Продление времени\n"
                         "🎩 Официант\n"
                         "🕵️‍♂️ Мафия\n"
                         "🎲 Настольные игры\n\n"
                         "Для заказа дополнительных услуг обратитесь к администратору.",
                    parse_mode="Markdown"
                )
            else:
                await query.message.reply_text(
                    text="🎯 *Дополнительные услуги*\n\n"
                         "✨ Ведро льда / Безлимитный лёд\n"
                         "🎮 Поздравление от Мишки\n"
                         "🎤 Продление времени\n"
                         "🎩 Официант\n"
                         "🕵️‍♂️ Мафия\n"
                         "🎲 Настольные игры\n\n"
                         "Для заказа дополнительных услуг обратитесь к администратору.",
                    parse_mode="Markdown"
                )
            # Показываем меню снова через 3 секунды
            await asyncio.sleep(3)
            await show_menu(update, context, is_new_message=True)
            return ConversationHandler.END

        elif query.data == "support":
            # ИСПРАВЛЕНО: проверяем, можно ли редактировать сообщение
            if query.message.text:
                await query.edit_message_text(
                    text="📞 *Связь с администрацией*\n\n"
                         "💬 По всем вопросам обращайтесь:\n"
                         "👤 @rooftopvdnx\n\n",
                    parse_mode="Markdown"
                )
            else:
                await query.message.reply_text(
                    text="📞 *Связь с администрацией*\n\n"
                         "💬 По всем вопросам обращайтесь:\n"
                         "👤 @rooftopvdnx\n\n",
                    parse_mode="Markdown"
                )
            # Показываем меню снова через 3 секунды
            await asyncio.sleep(3)
            await show_menu(update, context, is_new_message=True)
            return ConversationHandler.END

        elif query.data == "back_to_menu":
            await show_menu(update, context, is_new_message=False)
            return ConversationHandler.END
            
    except Exception as e:
        logger.error(f"Ошибка в button_handler: {e}")
        return ConversationHandler.END

# Функция для получения комментария и отправки в чат
async def get_comment(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    try:
        user_comment = update.message.text
        request_type = context.user_data.get('request_type', 'Сотрудника')
        user = update.effective_user
        username = f"@{user.username}" if user.username else f"{user.first_name} {user.last_name or ''}".strip()
        
        logger.info(f"Получен комментарий от {username}: {user_comment}")
        
        # Формируем текст сообщения
        message_text = (
            f"🔔 НОВЫЙ ВЫЗОВ 🔔\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"👤 От кого: {username}\n"
            f"🛠 Тип: Вызвал {request_type}\n"
            f"💬 Комментарий: {user_comment}\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"#вызов_{request_type.lower().replace(' ', '_')}"
        )

        # Отправка в общий чат
        try:
            await context.bot.send_message(
                chat_id=GROUP_CHAT_ID, 
                text=message_text
            )
            logger.info(f"Сообщение отправлено в группу {GROUP_CHAT_ID}")
        except Exception as e:
            logger.error(f"Ошибка при отправке в группу: {e}")
            await update.message.reply_text("❌ Не удалось отправить заявку в группу. Попробуйте позже.")
            await show_menu(update, context, is_new_message=True)
            return ConversationHandler.END

        # Отправляем подтверждение пользователю
        await update.message.reply_text(
            "✅ Заявка отправлена!\n\n"
            "Ожидайте, к вам скоро подойдут.\n"
            "Спасибо, что выбрали RoofTop! 🏮"
        )
        
        # Показываем меню снова после отправки заявки
        await asyncio.sleep(1)
        await show_menu(update, context, is_new_message=True)
        
    except Exception as e:
        logger.error(f"Ошибка в get_comment: {e}")
        await update.message.reply_text("❌ Произошла ошибка при отправке заявки. Попробуйте еще раз.")
        await show_menu(update, context, is_new_message=True)
    
    return ConversationHandler.END

# Функция для отмены действия
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    logger.info(f"Пользователь {update.effective_user.id} отменил действие")
    await show_menu(update, context, is_new_message=True)
    return ConversationHandler.END

# Функция для проверки работы бота в группе
async def test_group(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Тестовая команда для проверки отправки в группу"""
    try:
        await context.bot.send_message(
            chat_id=GROUP_CHAT_ID,
            text="🔄 Тестовое сообщение\nБот работает корректно!"
        )
        await update.message.reply_text("✅ Тестовое сообщение отправлено в группу!")
        logger.info("Тестовое сообщение отправлено в группу")
    except Exception as e:
        logger.error(f"Ошибка при отправке тестового сообщения: {e}")
        await update.message.reply_text(f"❌ Ошибка: {e}")

def main():
    # Используйте ваш токен
    application = Application.builder().token("8282660976:AAHiEYb8mynd8F7SQGtXzk83ghxUCD7hYDo").build()

    # Убираем отдельный обработчик callback_query - ConversationHandler будет обрабатывать все
    
    # Настройка ConversationHandler для всех кнопок
    conv_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(button_handler, pattern="^(panel_1|panel_2|panel_3|panel_4|support|back_to_menu)$")
        ],
        states={
            WAITING_FOR_COMMENT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_comment),
            ],
        },
        fallbacks=[
            CommandHandler("start", start),
            CommandHandler("cancel", cancel),
            CommandHandler("menu", start),
        ],
        name="main_conversation",
        persistent=False,
        allow_reentry=True
    )
    
    application.add_handler(conv_handler)

    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("menu", start))
    application.add_handler(CommandHandler("testgroup", test_group))
    application.add_handler(CommandHandler("cancel", cancel))
    
    # Обработчик для обычных сообщений (вне состояния ожидания)
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, auto_start))

    logger.info("Бот RoofTop запущен и готов к работе! 🏮")
    logger.info(f"ID группы для уведомлений: {GROUP_CHAT_ID}")
    logger.info(f"Используется фото по URL: {PHOTO_URL}")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()