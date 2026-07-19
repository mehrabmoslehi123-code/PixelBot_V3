# ==========================================
# PixelBot V3
# main.py
# Part 1
# ==========================================

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)

from config import BOT_TOKEN

from handlers import (
    start,
    button,
    admin_message,
)
# ==========================================
# Build Application
# Part 2
# ==========================================

app = Application.builder().token(BOT_TOKEN).build()

# Commands
app.add_handler(
    CommandHandler(
        "start",
        start
    )
)

# Buttons
app.add_handler(
    CallbackQueryHandler(
        button
    )
)

# Admin Messages
app.add_handler(
    MessageHandler(
        filters.TEXT |
        filters.VIDEO |
        filters.Document.ALL,
        admin_message
    )
)

print("✅ PixelBot Started...")

app.run_polling(
    drop_pending_updates=True
)