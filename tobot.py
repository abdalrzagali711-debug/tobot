import os
import logging
from flask import Flask
from threading import Thread
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from pymongo import MongoClient

# --- إعداداتك الجديدة ---
TOKEN = "8201465123:AAEp12YER7yKfZ6Tk6iBGmDD1azw8T9V_ec" 
MONGO_URL = "mongodb+srv://abdalrzagDB:10010207966##@cluster0.fighoyv.mongodb.net/?retryWrites=true&w=majority"
ADMIN_ID = 5524416062  # ضع الآيدي الخاص بك هنا

# --- نظام الحفاظ على البوت حياً (Flask) ---
app = Flask('')

@app.route('/')
def home():
    return "البوت يعمل بنجاح 24/7!"

def run():
    # Render يطلب الاستماع لمنفذ معين، عادة 10000 أو ما يحدده هو
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

# --- الاتصال بقاعدة البيانات ---
client = MongoClient(MONGO_URL)
db = client['NewMegaBot']
users_col = db['users']

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- وظائف البوت ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not users_col.find_one({"user_id": user.id}):
        users_col.insert_one({"user_id": user.id, "name": user.first_name})
    
    keyboard = [
        [InlineKeyboardButton("🎬 تحميل", callback_data='dl'), InlineKeyboardButton("🤖 ذكاء اصطناعي", callback_data='ai')],
        [InlineKeyboardButton("🔐 لوحة التحكم", callback_data='admin')]
    ]
    await update.message.reply_text(f"🚀 تم تشغيل البوت بنجاح يا {user.first_name}!", 
                                  reply_markup=InlineKeyboardMarkup(keyboard))

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    if query.from_user.id != ADMIN_ID:
        await query.answer("عذراً، هذا القسم للمطور فقط.", show_alert=True)
        return
    
    total = users_col.count_documents({})
    await query.edit_message_text(f"📊 لوحة التحكم\n\nعدد المستخدمين: {total}", 
                                  reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("📢 إذاعة", callback_data='bc')]]))

# --- تشغيل البوت ---
def main():
    # تشغيل Flask في خيط منفصل
    t = Thread(target=run)
    t.start()
    
    # تشغيل تطبيق التلجرام
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(admin_panel, pattern='admin'))
    
    print("✅ السيرفر والبوت قيد التشغيل...")
    application.run_polling(drop_pending_updates=True) # حذف الرسائل القديمة لتجنب التضارب

if __name__ == '__main__':
    main()