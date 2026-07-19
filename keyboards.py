from telegram import InlineKeyboardButton, InlineKeyboardMarkup


# ===========================
# منوی اصلی
# ===========================

def main_menu(is_admin=False):

    keyboard = [

        [
            InlineKeyboardButton("🎬 فیلم‌ها", callback_data="movies"),
            InlineKeyboardButton("🔍 جستجو", callback_data="search"),
        ],

        [
            InlineKeyboardButton("⭐ علاقه‌مندی‌ها", callback_data="favorites"),
            InlineKeyboardButton("🎲 فیلم تصادفی", callback_data="random_movie"),
        ],

        [
            InlineKeyboardButton("🆕 جدیدترین‌ها", callback_data="latest"),
            InlineKeyboardButton("🔥 محبوب‌ترین‌ها", callback_data="popular"),
        ]

    ]

    if is_admin:
        keyboard.append([
            InlineKeyboardButton("🛠 پنل مدیریت", callback_data="admin_panel")
        ])

    return InlineKeyboardMarkup(keyboard)


# ===========================
# پنل مدیریت
# ===========================

def admin_menu():

    keyboard = [

        [
            InlineKeyboardButton("➕ افزودن فیلم", callback_data="add_movie"),
            InlineKeyboardButton("✏ ویرایش فیلم", callback_data="edit_movie"),
        ],

        [
            InlineKeyboardButton("🗑 حذف فیلم", callback_data="delete_movie"),
            InlineKeyboardButton("📊 آمار", callback_data="stats"),
        ],

        [
            InlineKeyboardButton("📢 پیام همگانی", callback_data="broadcast"),
            InlineKeyboardButton("💾 بکاپ دیتابیس", callback_data="backup"),
        ],

        [
            InlineKeyboardButton("🏠 بازگشت", callback_data="home"),
        ]

    ]

    return InlineKeyboardMarkup(keyboard)