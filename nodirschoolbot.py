import telebot
from flask import Flask, request
import schedule
import time
from telebot import types

# Token va Admin ID
TOKEN = "8349271843:AAFgM21xNnFnlWJ0FrkyXmpVjPFAK0i8x18"
ADMIN_ID = 8306564112  # O'zingizning Telegram ID

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# Foydalanuvchi ma'lumotlarini saqlash (faqat misol uchun)
user_course = {}

# Foydalanuvchilar ro'yxati (IDlar)
user_ids = []  # Foydalanuvchilar IDlarining ro'yxati


# /start komanda
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📢 Yangiliklar", "📚 Kurslar")
    markup.add("📞 Aloqa")

    bot.send_message(
        message.chat.id,
        "Assalomu alaykum!\n"
        "O‘quv markazimiz botiga xush kelibsiz 👋\n\n"
        "Kerakli bo‘limni tanlang:",
        reply_markup=markup
    )

    # Foydalanuvchini user_ids ro'yxatiga qo'shish
    if message.chat.id not in user_ids:
        user_ids.append(message.chat.id)


# Kurslar tanlash
@bot.message_handler(func=lambda m: m.text == "📚 Kurslar")
def courses(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("🧪 Kimyo", "🧫 Biologiya")
    markup.add("🔢 Matematika", "⏳ Tarix")
    markup.add("📖 Ona tili", "🇬🇧 Ingliz tili /+IELTS")
    markup.add("🔙 Orqaga")

    bot.send_message(
        message.chat.id,
        "📚 Kurslardan birini tanlang:",
        reply_markup=markup
    )


# Kursni tanlaganda
@bot.message_handler(func=lambda m: m.text in ["🧪 Kimyo", "🧫 Biologiya", "🔢 Matematika", "⏳ Tarix", "📖 Ona tili", "🇬🇧 Ingliz tili /+IELTS"])
def choose_course(message):
    user_course[message.chat.id] = message.text  # Kursni saqlab qo'yamiz

    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📝 Yozilish")
    markup.add("🔙 Orqaga")

    bot.send_message(
        message.chat.id,
        f"Siz *{message.text}* kursini tanladingiz. Endi «Yozilish» tugmasini bosing.",
        reply_markup=markup
    )


# Orqaga tugmasi
@bot.message_handler(func=lambda m: m.text == "🔙 Orqaga")
def back_to_main_menu(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📢 Yangiliklar", "📚 Kurslar")
    markup.add("📞 Aloqa")

    bot.send_message(
        message.chat.id,
        "Kerakli bo‘limni tanlang:",
        reply_markup=markup
    )


# Har ikki kunda xabar yuborish funksiyasi
def send_message_to_all_users():
    message_text = (
        "👋 Salom!\n"
        "Siz o‘quv kurslarimiz bilan qiziqqandingiz.\n"
        "Agar savolingiz bo‘lsa, hozir yozishingiz mumkin 😊"
    )

    for user_id in user_ids:
        try:
            bot.send_message(user_id, message_text)
        except:
            pass


# Schedule: har 2 kunda bir marta xabar yuborish
schedule.every(2).days.at("10:00").do(send_message_to_all_users)


# Flask Webhook: Telegram API'dan kelgan so'rovlarni qabul qilish
@app.route('/webhook', methods=['POST'])
def webhook():
    json_str = request.get_data().decode('UTF-8')
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return "OK", 200


# Flask serverni ishga tushirish
if __name__ == "__main__":
    # Webhook URL'ni Telegram botiga sozlash
    WEBHOOK_URL = 'https://yourdomain.com/webhook'  # Bu URL-ni o'zingizning serverga moslashtiring
    bot.remove_webhook()
    bot.set_webhook(url=WEBHOOK_URL)

    app.run(host='0.0.0.0', port=5000)  # Flask serverini ishga tushirish
