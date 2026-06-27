
from flask import Flask, render_template,request,redirect,url_for
import os
import pandas as pd
import threading
from telegram import Update
from telegram.ext import Updater, CommandHandler, MessageHandler, filters, Application
from dotenv import load_dotenv

app = Flask(__name__)
users = []

@app.route("/")
def home():
    return render_template("index.html",users=users)

@app.route("/add", methods=["GET","POST"])
def add():
    global users
    if request.method == "POST":
        file = request.files["file"]
        if file:
            filepath = os.path.join("uploads", file.filename)
            file.save(filepath)
            df = pd.read_excel(filepath)
            print(df)
            users = df.to_dict(orient="records")
    return redirect(url_for('home'))

@app.route("/clearUsers", methods=["POST"])
def clearUsers():
    global users
    users = []
    return redirect(url_for('home'))
    # return render_template("index.html",users=users)

load_dotenv()
token_bot = os.getenv("TOKEN_KEY") or os.getenv("token_key")
# hàm xử lý lệnh /start
async def start(update, context):
    await context.bot.send_message(chat_id=update.effective_chat.id, text="Xin chào! Tôi là Bot Quản lý Users của bạn. Hãy nhập /help để biết các lệnh có sẵn.")

# hàm xử lý lệnh /help xem danh sách các lệnh có sẵn
async def help_command(update, context):
    help_text = (
        "Dưới đây là các lệnh có sẵn:\n"
        "/start - Bắt đầu trò chuyện với Bot\n"
        "/help - Xem danh sách các lệnh có sẵn \n"
        "/list - Xem danh sách users có trong hệ thống \n"
        "/count - Đếm số lượng users có trong hệ thống\n"
        "/search <tên> - Tìm kiếm gần đúng tên người dùng trong hệ thống \n"
        "/info <tên> - Tìm kiếm chính xác tên và hiện thị thông tin người dùng trong hệ thống \n"

    )
    await context.bot.send_message(chat_id=update.effective_chat.id, text=help_text)

# Hàm xử lý lệnh /list xem danh sách users
async def list_users(update, context):
    if not users:
        await context.bot.send_message(chat_id=update.effective_chat.id, text="Danh sách users hiện tại trống.")
    else:
        response = ""
        for user in users:
            response += (f"ID: {user.get('ID','')}\n"
            f"Tên: {user.get('Tên','')}\n"
            f"Tuổi: {user.get('Tuổi','')}\n"
            f"Email: {user.get('Email','')}\n"
            "------------------------\n")
        await context.bot.send_message(chat_id=update.effective_chat.id, text=f"Danh sách user hiện tại:\n {response}")
        

#  hàm xử lý đếm số lượng users
async def count_users(update, context):
    count_users = len(users)
    await context.bot.send_message(chat_id=update.effective_chat.id, text=f"Số lượng users hiện tại là: {count_users}")

# hàm xử lý lệnh info tìm chính xác thông tin người dùng theo tên
async def info_user(update, context):
    if not context.args:
        await update.message.reply_text("Vui lòng nhập tên người dùng sau lệnh /info. Ví dụ: /info John Doe")
        return
    name_input = " ".join(context.args).strip().lower()
    matched_user = None
    for user in users:
        user_name = str(user['Tên']).strip().lower()
        if user_name == name_input:
            matched_user = user
            break
    if matched_user:
        response = (
            f"Thông tin người dùng:\n"
            f"ID: {matched_user.get('ID','')}\n"
            f"Tên: {matched_user.get('Tên','')}\n"
            f"Tuổi: {matched_user.get('Tuổi','')}\n"
            f"Email: {matched_user.get('Email','')}"
        )
        await update.message.reply_text(response)
    else:
        await update.message.reply_text(f"Không tìm thấy người dùng tên '{name_input}' trong hệ thống.")
    
# hàm xử lý lệnh search gần đúng tên người dùng
async def search_users(update, context):
    if not context.args:
        await update.message.reply_text("Vui lòng nhập tên người dùng sau lệnh /search. Ví dụ: /search John Doe")
        return
    name_input= " ".join(context.args).strip().lower()
    matched_users = []
    for user in users:
        user_name = str(user['Tên']).strip().lower()
        if name_input in user_name:
            matched_users.append(user)
    if matched_users:
        response = f"Danh sách người dùng có tên gần đúng với '{name_input}':\n"
        for user in matched_users:
            response += (
                f"ID: {user.get('ID','')}\n"
                f"Tên: {user.get('Tên','')}\n"
                f"Tuổi: {user.get('Tuổi','')}\n"
                f"Email: {user.get('Email', '')}\n"\
                "------------------------\n"
            )
        await update.message.reply_text(response)
    else:
        await update.message.reply_text(f"Không tìm thấy người dùng nào có tên '{name_input}' trong hệ thống.")


def main():
    if not token_bot:
        raise ValueError("TOKEN_KEY chưa được thiết lập trong biến môi trường")
    # tạo đối tượng
    application = Application.builder().token(token_bot).build()
    # tạo trình xử lý cho lệnh /start
    start_handler = CommandHandler('start', start)
    # tạo trình xử lý cho lệnh /help
    help_handler = CommandHandler('help', help_command)
    # tạo trình xử lý lấy danh sách users
    list_users_handler = CommandHandler('list', list_users)
    # tạo trình xử lý cho lệnh /count
    count_users_handler = CommandHandler('count', count_users)
    search_users_handler = CommandHandler('search', search_users)
   

    # tạo trình xử lý cho lệnh và tin nhắn
    bot_Tele_handler = CommandHandler("info", info_user)

    # đăng ký các handler với application
    application.add_handler(start_handler)
    application.add_handler(help_handler)
    application.add_handler(count_users_handler)
    application.add_handler(list_users_handler)
    application.add_handler(bot_Tele_handler)
    application.add_handler(search_users_handler)

    # chạy bot
    application.run_polling(stop_signals=None)

if __name__ =="__main__":
    if not token_bot:
        raise SystemExit("Chưa có TOKEN_KEY/token_key. Hãy tạo file .env ở thư mục gốc dự án.")
    bot_thread = threading.Thread(target=main, daemon=True)
    bot_thread.start()
    app.run(host="0.0.0.0",port=5000,debug=False,use_reloader=False)
