import asyncio
import nest_asyncio
import random
import os
import json
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
import openai

nest_asyncio.apply()

TOKEN = os.getenv("TELEGRAM_TOKEN", "8474284398:AAEdx-xMgSZHYvsgyaDDcsukc_vl3XD_GWs")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if OPENAI_API_KEY:
    openai.api_key = OPENAI_API_KEY
CHATS_FILE = "bot_chats.json"

# =================== Списки фраз ===================

WORDS_BLOCK_1 = [
    "жертва аборта", "тварь конченая", "конченая дура", "ебаная уродка",
    "стерва с мозгами из говна", "тупая шлюха", "жалкая ублюдочная тварь",
    "охуевшая стерва", "развратная дура", "ублюдочная жопорукая",
    "мерзкая гадина", "гадкая тварь", "конченая идиотка", "тварь без мозгов",
    "жопорукая стерва", "мерзавка с больной психикой", "слюнявая идиотка",
    "конченая шлюха", "тварь ебаная", "ебаная дура", "тупая стерва",
    "мерзкая уродка", "тварь конченая с пустым лицом", "тупая дурашка",
    "конченая идиотка безмозглая", "тварь ебаная бездушная", "стерва конченая",
    "долбоёбка ебаная", "тварь мерзкая", "мерзкая идиотка", "конченая шлюха с проблемной головой",
    "мерзкая гадина с кривыми мыслями", "конченая дура с пустой душой", "тварь мерзкая с уродской рожей",
    "тупая идиотка", "мерзкая стерва с отвратительным характером", "тварь безмозглая",
    "конченая уродка", "тварь ебаная с пустой головой", "жалкая дура"
]

WORDS_BLOCK_2 = [
    "ебаная уродка", "мерзкая ублюдочная", "конченая дурашка", "тварь ублюдочная",
    "тупая дрянь", "конченая стерва с извращенным характером", "тварь больная",
    "идиотка уродливая", "конченая гадина", "тварь отвратительная и мерзкая",
    "тупая уродка без мозга", "мерзкая дрянь", "грязная идиотка", "тварь извращенная",
    "мерзавка без капли разума", "конченая шлюшка", "тварь отвратительная",
    "идиотка с пустым взглядом", "тварь глупая", "мерзкая тварь с извращенной душой",
    "тупая дура с больной психикой", "тварь мерзкая и злобная", "слюнявая шлюха",
    "конченая идиотка с уродской психикой", "мерзкая дурашка", "тварь ублюдочная",
    "тупая дрянь", "конченая стерва с извращенным характером", "мерзкая шлюха",
    "идиотская синеботка", "тварь переписанная", "дурашка с пустой болтовней",
    "стерва без совести", "мерзкая уродливая марионетка", "гадина с кривыми мозгами",
    "тварь безмозглая и злобная", "конченая дрянь", "ебаная гнида",
    "тупая кретинка", "мерзавка с больной головой"
]

WORDS_BLOCK_3 = [
    "идиотка-урод", "тварь мерзкая и глупая", "конченая пустоголовая",
    "долбоебка с больной психикой", "тварь извращенная до мозга костей",
    "гадкая дрянь", "тварь с уродливой рожей", "тупая гнилое дерьмо",
    "мерзкая скотина", "конченая ублюдочная", "тварь извращенная",
    "идиотка-грязнуля", "мерзкая шлюшенька", "тварь бездушная и уродливая",
    "конченая синеботка", "тупая идиотка с пустой душой",
    "мерзкая гнилая стерва", "тварь с извращенной психикой",
    "деревенская тупица с кривыми мыслями", "тварь из Твери с пустой головой",
    "стерва сосала за чекушку", "мерзкая деревенская шлюшка",
    "тварь Тверская с больной психикой", "идиотка деревенская с пустым взглядом",
    "тварь хуеблятская из деревни", "синеботка из Твери с кривой головой",
    "мерзкая гнилая сосала за чекушку"
]

WORDS = WORDS_BLOCK_1 + WORDS_BLOCK_2 + WORDS_BLOCK_3

FIXED_PHRASES_BLOCK_1 = [
    "Иди нахуй", "Завали ебало", "Пошла в залупу", "Отъебись",
    "Заткнись", "Пиздуй отсюда", "Отвали", "Не беси меня",
    "Ты меня задрал", "Исчезни", "Проваливай", "Не подходи",
    "Убирайся", "Отвали от меня", "Не трогай меня",
    "Исчезни нахуй", "Пошел ты в жопу", "Отъебись конченая",
    "Заткнись раз и навсегда", "Пиздуй отсюда уродина"
]

FIXED_PHRASES_BLOCK_2 = [
    "Отвали мразь", "Не беси меня идиотка", "Ты меня задрал своей тупостью",
    "Проваливай конченая дрянь", "Не подходи мерзкая", "Убирайся тварь",
    "Отвали от меня шлюшка", "Не трогай меня идиотка", "Пошла в пизду синеботка",
    "Исчезни уродка конченая", "Не лезь идиотка мерзкая",
    "Отвали тварь гнилое дерьмо", "Заткнись дрянь безмозглая",
    "Проваливай идиотка пустоголовая", "Исчезни деревенская тварь"
]

FIXED_PHRASES_BLOCK_3 = [
    "Отъебись сосала за чекушку", "Пошла в жопу Тверская мерзавка",
    "Заткнись конченая деревенская стерва", "Пиздуй отсюда Тверская идиотка"
]

FIXED_PHRASES = FIXED_PHRASES_BLOCK_1 + FIXED_PHRASES_BLOCK_2 + FIXED_PHRASES_BLOCK_3

# Дополнительные фразы для спама при /zalupa
SPAM_PHRASES = [
    "идиот тебе заняться нечем, эта шлюха сдохнет ты то нахуя меня вызываешь даун",
    "нахуй, опять ты с этой хуйнёй",
    "тварь конченая, займись делом",
    "снова пиздишься со мной, даун?",
    "ещё раз – получишь по жопе словами",
    "не знаю, что с тобой делать, идиот",
    "перестань спамить, конченая дрянь",
    "иди займись своей жизнью, уродина",
    "давай, попробуй меня вызвать ещё раз, наркоша",
    "тупая шлюха, хватит ебать мой бот",
    "даун, тебе заняться нечем кроме как спамить",
    "урод, остановись, пока не поздно"
]

async def generate_insult():
    if OPENAI_API_KEY:
        try:
            response = await openai.ChatCompletion.acreate(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": "Generate a creative, funny insult in Russian, short and witty."}],
                max_tokens=50
            )
            insult = response.choices[0].message.content.strip()
            return insult
        except Exception as e:
            print(f"OpenAI error: {e}")
    # Fallback to random
    fixed_phrase = random.choice(FIXED_PHRASES)
    word = random.choice(WORDS)
    return f"{fixed_phrase} {word}"

# =================== Работа с чатами ===================

def load_chat_ids():
    if os.path.exists(CHATS_FILE):
        try:
            with open(CHATS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

def save_chat_id(chat_id):
    chat_ids = load_chat_ids()
    if chat_id not in chat_ids:
        chat_ids.append(chat_id)
        with open(CHATS_FILE, 'w', encoding='utf-8') as f:
            json.dump(chat_ids, f, ensure_ascii=False)

RESTART_PHRASES = [
    "СУКИ ПОШЛИ НАХУЙ Я ПЕРЕРАБАТЫВАЛСЯ ДЛЯ ВАС УРОДОВ",
    "ЕБАНЫЕ УРОДЫ, Я СНОВА РАБОТАЮ, ПОШЛИ ВЫ НАХУЙ",
    "КОНЧЕНЫЕ ДРЯНИ, БОТ ЗАПУЩЕН, ВАЛИТЕ ОТСЮДА",
    "ТВАРИ ЕБАНЫЕ, Я ВЕРНУЛСЯ, ЧТОБЫ ВАС ДОСТАТЬ"
]

async def send_restart_message(application):
    chat_ids = load_chat_ids()
    phrase = random.choice(RESTART_PHRASES) + " | Сделан господином MRZST"
    for chat_id in chat_ids:
        try:
            await application.bot.send_message(chat_id=chat_id, text=phrase)
        except:
            pass

# =================== Команды ===================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        await update.message.reply_text("Шалом суки | Сделан господином MRZST")

async def zalupa_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    save_chat_id(chat_id)

    if not hasattr(context.chat_data, "zalupa_count"):
        context.chat_data["zalupa_count"] = 0
    context.chat_data["zalupa_count"] += 1

    if context.chat_data["zalupa_count"] >= 5:
        phrase = random.choice(SPAM_PHRASES)
    else:
        insult = await generate_insult()
        phrase = f"{insult} @vipshyzi"

    if update.message:
        await update.message.reply_text(phrase + " | Сделан господином MRZST")

async def say_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    save_chat_id(chat_id)
    insult = await generate_insult()
    phrase = insult
    if update.message:
        await update.message.reply_text(phrase + " | Сделан господином MRZST")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    save_chat_id(chat_id)
    if update.message and update.message.text and not update.message.text.startswith('/'):
        # Смешные ответы для «наркоманов/алкашей»
        low_text = update.message.text.lower()
        if any(x in low_text for x in ["нарко", "алкаш", "пьяный"]):
            response = random.choice([
                "Слышь наркоша, отвали пока я тебя не пнул",
                "Алкаш, ты опять бухой на бота гонишь?",
                "Наркоша, займись чем-то кроме меня",
                "Эй, пьяный урод, хватит трындеть в мой чат"
            ])
            await update.message.reply_text(response + " | Сделан господином MRZST")
        else:
            insult = await generate_insult()
            phrase = f"{insult} @vipshyzi"
            await update.message.reply_text(phrase + " | Сделан господином MRZST")

async def info_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_type = "группе" if update.message.chat.type in ['group', 'supergroup'] else "личном чате"
    info_text = (
        "🤖 Бот для генерации случайных фраз\n"
        f"💬 Работает в {chat_type}\n"
        "📋 Доступные команды:\n"
        "/hi - приветствие\n"
        "/zalupa - случайная фраза с упоминанием\n"
        "/say - случайная фраза\n"
        "/info - информация о боте"
    )
    if update.message:
        await update.message.reply_text(info_text + "\n\nСделан господином MRZST")

# =================== Главная функция ===================
async def main():
    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(CommandHandler("hi", start))
    application.add_handler(CommandHandler("zalupa", zalupa_command))
    application.add_handler(CommandHandler("say", say_command))
    application.add_handler(CommandHandler("info", info_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    await send_restart_message(application)
    await application.run_polling()

if __name__ == "__main__":
    asyncio.run(main())
