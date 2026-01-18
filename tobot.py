import os
import logging
from flask import Flask
from threading import Thread
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from pymongo import MongoClient

# --- إعداداتك الخاصة ---
TOKEN = "8201465123:AAEp12YER7yKfZ6Tk6iBGmDD1azw8T9V_ec" 
# رابط المونجو الخاص بك من صورك السابقة
MONGO_URL = "mongodb+srv://abdalrzagDB:10010207966##@cluster0.fighoyv.mongodb.net/?retryWrites=true&w=majority"
ADMIN_ID = 5524416062  # استبدله بالآيدي الحقيقي الخاص بك (أرقام فقط)

# --- إعداد Flask (للبقاء حياً 24/7) ---
server = Flask('')

@server.route('/')
def home():
    return "✅ البوت يعمل بنجاح 24/7!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    server.run(host='0.0.0.0', port=port)

# --- إعداد قاعدة البيانات ---
client = MongoClient(MONGO_URL)
db = client['FinalMegaBot']
users_col = db['users']

# إعداد السجلات (Logs)
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- وظائف البوت ---

# معالج الأخطاء لمنع توقف البوت
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logging.error(f"⚠️ خطأ غير متوقع: {context.error}")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    # تسجيل المستخدم في MongoDB
    if not users_col.find_one({"user_id": user.id}):
        users_col.insert_one({"user_id": user.id, "name": user.first_name, "username": user.username})
    
    keyboard = [
        [InlineKeyboardButton("🎬 أدوات التحميل", callback_data='dl'), 
         InlineKeyboardButton("🤖 ذكاء اصطناعي", callback_data='ai')],
        [InlineKeyboardButton("📊 إحصائياتي", callback_data='stats')],
        [InlineKeyboardButton("💬 الدعم الفني", url="https://t.me/your_username")]
    ]
    
    if user.id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("🔐 لوحة التحكم (مطور)", callback_data='admin')])

    await update.message.reply_text(
        f"🔥 أهلاً بك يا {user.first_name} في البوت الشامل!\nأرسل أي رابط لتحميله أو اختر من القائمة:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    await query.answer()

    if data == 'admin':
        total = users_col.count_documents({})
        await query.edit_message_text(f"🛠 لوحة تحكم المطور\n\n👥 عدد المستخدمين: {total}\n📢 اضغط لإرسال رسالة جماعية.",
                                    reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📢 إذاعة (Broadcast)", callback_data='bc')]]))
    elif data == 'stats':
        await query.edit_message_text("📊 إحصائياتك جاهزة.. (قريباً سيتم تفعيل النقاط)")

# معالج الرسائل النصية
async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("✨ استلمت رسالتك! جاري تطوير أدوات التحميل والذكاء الاصطناعي حالياً.")

# --- تشغيل البوت ---
def main():
    # 1. تشغيل سيرفر الويب في الخلفية
    Thread(target=run_flask).start()
    
    # 2. بناء تطبيق التلجرام
    application = Application.builder().token(TOKEN).build()
    
    # 3. إضافة معالجات الأوامر
    application.add_error_handler(error_handler)
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))
    
    # 4. تشغيل البوت وحذف التحديثات القديمة لتجنب الـ Conflict
    print("🚀 البوت انطلق!")
    application.run_polling(drop_pending_updates=True)

if __name__ == '__main__':
    main()
