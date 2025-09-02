import os
import json
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, CommandHandler

# Nama file untuk menyimpan daftar kata terlarang
FORBIDDEN_FILE = "forbidden_words.json"

# ✅ Load daftar kata dari file
def load_forbidden_words():
    if os.path.exists(FORBIDDEN_FILE):
        with open(FORBIDDEN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return ["gacor", "porn", "slot", "togel", "bokep"]

# ✅ Simpan daftar kata ke file
def save_forbidden_words():
    with open(FORBIDDEN_FILE, "w", encoding="utf-8") as f:
        json.dump(FORBIDDEN_WORDS, f, ensure_ascii=False, indent=2)

# Kata-kata terlarang (awalnya dari file atau default)
FORBIDDEN_WORDS = load_forbidden_words()

# Token dari environment variable
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN tidak ditemukan! Set environment variable BOT_TOKEN dulu.")

# ✅ Cek apakah user admin grup
async def is_admin(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    chat = update.effective_chat
    user = update.effective_user
    member = await context.bot.get_chat_member(chat.id, user.id)
    return member.status in ["administrator", "creator"]

# ✅ Command untuk tambah kata terlarang
async def add_kata(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ Hanya admin yang bisa menambahkan kata terlarang.")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Gunakan format: /addkata <kata>")
        return

    new_word = context.args[0].lower()
    if new_word not in FORBIDDEN_WORDS:
        FORBIDDEN_WORDS.append(new_word)
        save_forbidden_words()
        await update.message.reply_text(f"✅ Kata '{new_word}' berhasil ditambahkan ke daftar terlarang.")
        print(f"Admin menambahkan kata terlarang: {new_word}")
    else:
        await update.message.reply_text(f"⚠️ Kata '{new_word}' sudah ada di daftar.")

# ✅ Command untuk melihat daftar kata terlarang
async def list_kata(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ Hanya admin yang bisa melihat daftar kata terlarang.")
        return

    if FORBIDDEN_WORDS:
        daftar = "\n".join(f"- {w}" for w in FORBIDDEN_WORDS)
        await update.message.reply_text(f"📜 Daftar kata terlarang:\n{daftar}")
    else:
        await update.message.reply_text("📭 Belum ada kata terlarang yang terdaftar.")

# ✅ Command untuk hapus kata terlarang
async def del_kata(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not await is_admin(update, context):
        await update.message.reply_text("❌ Hanya admin yang bisa menghapus kata terlarang.")
        return

    if not context.args:
        await update.message.reply_text("⚠️ Gunakan format: /delkata <kata>")
        return

    word = context.args[0].lower()
    if word in FORBIDDEN_WORDS:
        FORBIDDEN_WORDS.remove(word)
        save_forbidden_words()
        await update.message.reply_text(f"✅ Kata '{word}' berhasil dihapus dari daftar terlarang.")
        print(f"Admin menghapus kata terlarang: {word}")
    else:
        await update.message.reply_text(f"⚠️ Kata '{word}' tidak ditemukan di daftar.")

# ✅ Cek pesan dan ban user jika pakai kata terlarang
async def check_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message:
        text = update.message.text.lower()
        user = update.message.from_user
        chat = update.effective_chat

        if any(word in text for word in FORBIDDEN_WORDS):
            try:
                # Hapus pesan
                await update.message.delete()

                # Banned user
                await context.bot.ban_chat_member(chat.id, user.id)

                print(f"User {user.username} dibanned karena kata terlarang.")
            except Exception as e:
                print(f"Error saat membanned: {e}")

# ✅ Jalankan aplikasi
app = ApplicationBuilder().token(BOT_TOKEN).build()

# Handler command
app.add_handler(CommandHandler("addkata", add_kata))
app.add_handler(CommandHandler("listkata", list_kata))
app.add_handler(CommandHandler("delkata", del_kata))

# Handler pesan
app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), check_message))

print("Bot is running...")
app.run_polling()
