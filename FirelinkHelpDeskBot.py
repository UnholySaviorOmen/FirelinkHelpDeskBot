import logging
import time
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    CallbackQueryHandler,
)
from telegram.constants import ParseMode

TOKEN = '8173888062:AAFstHKkVeDbVOL0wYhHUQV2mZ88W9EKzYc'
GROUP_USERNAME = 'firelink_software'

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

responses = {
    '/масштаб': '\nПроблема с обрезанным окном игры часто возникает из-за неправильных настроек масштабирования системы. Для исправления проверьте настройки масштабирования Windows следующим образом: нажмите сочетание клавиш Win + I (клавиша с логотипом Windows + I) или зайдите через меню «Пуск» → «Параметры», затем перейдите в раздел «Система» и откройте пункт «Дисплей». В разделе «Масштаб и макет» найдите опцию «Масштаб» и выберите подходящий процент - используйте значения 100%. При необходимости используйте «Дополнительные настройки масштаба» для более точной регулировки.',
    '/вылетает-при-запуске': '\n1. Перезагрузите ПК и попробуйте повторный запуск.\n\n2. Убедитесь, что сборка установлена по пути без содержания недопустимых символов: кириллица (русские буквы в пути), спецсимволы (!, @, №, % и т.п.). А так же убедитесь, что установили сборку не в системную директорию (ProgramData, Program Files, Users, Windows, рабочий стол, папка Steam и т.д.)\n\n3. Проверьте, установлены или обновлены все требуемые для работы программы, и повторно перезагрузите ПК. Необходимые компоненты: .NET Desktop Runtime, Microsoft Visual C++ Redistributable, RuntimePack Lite, DirectX Runtime и Java. После установки или обновления каждого из этих компонентов рекомендуется выполнить перезагрузку компьютера для корректного применения изменений и обеспечения стабильной работы системы.\n\n4. Если установили NSFW-патч, не забудьте сверить его версию с версией сборки.\n\n5. Проверьте наличие файла S33BUR5CH.asi в папке мода [System] - Upscaler.\n\n6. Напишите нам, приложив лог вылета (при наличии).',
    '/раздеть': '\nДля раздевания персонажей необходимо установить NSFW-пакет с Boosty. В текущей версии бодислайды отключены, однако все требуемые морфы уже включены в сборку. Смена пресета тела производится через OBody (клавиша O в игре).',
    '/приватка': '\nШаг 1. Перейдите в настройки Boosty, открыв страницу настроек и выбрав вкладку «Подключенные приложения» (https://boosty.to/app/settings/external-apps)\n\nШаг 2. Нажмите кнопку «Подключить», после чего система автоматически перенаправит вас в Telegram, где нужно открыть чат с официальным ботом @boosty_to_bot.\n\nШаг 3. Активируйте доступ, введя команду /start в чате с ботом. После этого вы получите подтверждение о привязке аккаунта Boosty к Telegram в формате «Вы привязали к Telegram аккаунт Boosty [имя аккаунта]». При наличии активной подписки на соответствующий уровень вы получите ссылку-приглашение в закрытый канал.\n\n⚠️ Важно отметить, что если ссылка-приглашение не приходит, следует проверить настройки приватности вашего аккаунта. Ссылка на Boosty: https://boosty.to/championoftragedy',
    '/патч-18': '\nОткрывается при подписке на базовый тариф Boosty: https://boosty.to/championoftragedy',
    '/бусти': '\nhttps://boosty.to/championoftragedy',
    '/длсс': '\nПри использовании DLSS может возникнуть проблема с масштабированием. Решение: отключите шейдер RadiantGI.fx в ReShade (нажмите Del в игре).',
    '/вопрос': '\nПожалуйста, внимательно изучите содержимое файла «Вопрос-ответ», поскольку в нём содержится вся необходимая информация. Ссылку на сам файл можно найти в закрепленных сообщениях.',
    '/подкачка': '\nSkyrim демонстрирует непредсказуемое поведение при работе с оперативной памятью. Игра может использовать как 2 ГБ, так и 32 ГБ виртуальной памяти, что делает стандартные рекомендации по размеру файла подкачки неприменимыми.\n\nПри загрузке локаций, особенно между крупными пространствами, Skyrim может записывать в файл подкачки больше данных, чем объём установленной оперативной памяти. При этом игра не использует более 80% доступной ОЗУ, что создаёт дополнительные сложности при управлении памятью.\n\nРассмотрим ситуацию с 16 ГБ ОЗУ и 4 ГБ файла подкачки. При запуске игра занимает весь своп. При входе в новую локацию происходит попытка вытеснения данных из свопа в ОЗУ и загрузка новых ассетов. В результате возникает нехватка места для выгрузки, что приводит к переполнению стека и вылету игры с ошибкой 0x000000000020.\n\nДля стабильной работы Skyrim рекомендуется установить файл подкачки размером 20480–40960 МБ. Только при наличии 64 ГБ оперативной памяти можно снизить размер свопа до 16–24 ГБ. Важно понимать, что данная проблема сохраняется независимо от объёма установленной ОЗУ.',
    '/антивирус': '\nОсобое внимание заостряем на файле S33BUR5CH.asi, который находится в папке мода [System] - Upscaler. Данный файл (S33BUR5CH.asi) необходим для работы технологий масштабирования изображения, но он часто помечается многими антивирусами как вредоносный. Это не так. Файл имеет специфичное шифрование, которое не поддаётся анализу антивирусами, поэтому они паникуют. Добавляйте S33BUR5CH.asi в исключения своего антивируса.',
    '/список-модов': '\nhttps://loadorderlibrary.com/lists/omenrim-remastered-2',
}

user_last_command_time = {}
START_COMMAND_COOLDOWN = 1 * 60  # 1 минута для /start
OTHER_COMMAND_COOLDOWN = 1 * 30  # 30 секунд для остальных команд

async def is_user_admin(update: Update, user_id: int) -> bool:
    try:
        chat_member = await update.effective_chat.get_member(user_id)
        return chat_member.status in ['administrator', 'creator']
    except Exception as e:
        logger.error(f"Ошибка при проверке администратора: {e}", exc_info=True)
        return False

async def check_and_update_cooldown(user_id: int, update: Update, reply_target, first_name: str, command_type: str) -> bool:
    if await is_user_admin(update, user_id):
        return True

    now = time.time()
    user_times = user_last_command_time.setdefault(user_id, {'start': 0, 'other': 0})

    cooldown = START_COMMAND_COOLDOWN if command_type == 'start' else OTHER_COMMAND_COOLDOWN
    last_time = user_times[command_type]

    if now - last_time < cooldown:
        seconds_left = int(cooldown - (now - last_time))
        mention = f'<a href="tg://user?id={user_id}">{first_name}</a>'
        await reply_target.reply_text(
            f"{mention}, подождите {seconds_left} секунд перед повторным вызовом команды.",
            parse_mode=ParseMode.HTML
        )
        return False

    user_times[command_type] = now
    return True

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    user = update.effective_user
    text = update.message.text.lower()
    logger.info(f"echo called by user {user.id} ({user.username}): {text}")

    if text not in responses:
        return

    command_type = 'start' if text == '/start' else 'other'

    if not await check_and_update_cooldown(user.id, update, update.message, user.first_name, command_type):
        return

    mention = f'<a href="tg://user?id={user.id}">{user.first_name}</a>'
    await update.message.reply_text(
        f"{mention}, {responses[text]}",
        parse_mode=ParseMode.HTML
    )

async def commands_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    logger.info(f"commands_list called by user {user.id} ({user.username})")

    if not await check_and_update_cooldown(user.id, update, update.message, user.first_name, 'start'):
        return

    # Формируем клавиатуру в виде таблицы (например, 3 кнопки в ряд)
    buttons_per_row = 3
    commands = list(responses.keys())
    keyboard = []
    for i in range(0, len(commands), buttons_per_row):
        row_buttons = [
            InlineKeyboardButton(text=cmd, callback_data=cmd[1:])
            for cmd in commands[i:i + buttons_per_row]
        ]
        keyboard.append(row_buttons)

    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "Выберите команду из списка:",
        reply_markup=reply_markup
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user
    command = f'/{query.data}'
    logger.info(f"button_callback called by user {user.id} ({user.username}): {command}")

    if not await check_and_update_cooldown(user.id, update, query.message, user.first_name, 'other'):
        await query.answer()
        return

    await query.answer()
    if command in responses:
        mention = f'<a href="tg://user?id={user.id}">{user.first_name}</a>'
        await query.message.reply_text(
            f"{mention}, {responses[command]}",
            parse_mode=ParseMode.HTML
        )

async def error(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.error(f'Update {update} caused error {context.error}', exc_info=True)

async def send_periodic_message(context: ContextTypes.DEFAULT_TYPE):
    logger.info("send_periodic_message called")
    try:
        await context.bot.send_message(
            chat_id=f"@{GROUP_USERNAME}",
            text="Если у вас возникли трудности, ознакомьтесь с командами бота, используя /start"
        )
    except Exception as e:
        logger.error(f"Ошибка при отправке периодического сообщения в группу: {e}", exc_info=True)

def main():
    logger.info("Starting bot")
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", commands_list))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_error_handler(error)

    job_queue = app.job_queue
    job_queue.run_repeating(send_periodic_message, interval=14*60, first=0)

    app.run_polling()

if __name__ == '__main__':
    main()
