# ==========================================
# PixelBot V3
# handlers.py
# Part 1
# ==========================================

import random
import secrets

from telegram import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

from telegram.ext import (
    ContextTypes,
)

from telegram.constants import ChatMemberStatus

from config import (
    OWNER_ID,
    CHANNEL_USERNAME,
    BOT_USERNAME,
)

from database import (
    create_tables,
    add_user,
    add_movie,
    get_movie,
    get_movies,
    search_movies,
    delete_movie,
    update_movie,
    update_downloads,
    add_favorite,
    get_favorites,
    get_random_movie,
    get_stats,
    get_db,
)

from keyboards import (
    main_menu,
    admin_menu,
)

# ==========================================
# Admin State
# ==========================================

ADMIN_STATE = {}

# ==========================================
# Helpers
# ==========================================

async def is_member(bot, user_id):

    try:

        member = await bot.get_chat_member(
            CHANNEL_USERNAME,
            user_id
        )

        return member.status in (

            ChatMemberStatus.MEMBER,

            ChatMemberStatus.ADMINISTRATOR,

            ChatMemberStatus.OWNER,

        )

    except Exception:

        return False


def generate_start_code():

    return secrets.token_hex(5)


def movie_link(code):

    return f"https://t.me/{BOT_USERNAME}?start={code}"
# ==========================================
# /start
# Part 2
# ==========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    create_tables()

    user = update.effective_user

    add_user(
        user.id,
        user.first_name,
        user.username
    )

    # ==========================
    # لینک اختصاصی
    # ==========================

    if context.args:

        start_code = context.args[0]

        conn = get_db()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM movies WHERE start_code=?",
            (start_code,)
        )

        movie = cur.fetchone()

        conn.close()

        if movie:

            if not await is_member(
                context.bot,
                user.id
            ):

                keyboard = InlineKeyboardMarkup([
                    [
                        InlineKeyboardButton(
                            "📢 عضویت در کانال",
                            url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}"
                        )
                    ]
                ])

                await update.message.reply_text(
                    "❌ ابتدا عضو کانال شوید.",
                    reply_markup=keyboard
                )

                return

            update_downloads(movie["id"])

            await context.bot.send_video(
                chat_id=update.effective_chat.id,
                video=movie["file_id"],
                caption=f"🎬 {movie['title']}"
            )

            return

    # ==========================
    # بررسی عضویت
    # ==========================

    if not await is_member(
        context.bot,
        user.id
    ):

        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton(
                    "📢 عضویت در کانال",
                    url=f"https://t.me/{CHANNEL_USERNAME.replace('@','')}"
                )
            ]
        ])

        await update.message.reply_text(
            "برای استفاده از ربات ابتدا عضو کانال شوید.",
            reply_markup=keyboard
        )

        return

    # ==========================
    # منوی اصلی
    # ==========================

    await update.message.reply_text(
        "🎬 به PixelBot خوش آمدید.",
        reply_markup=main_menu(
            user.id == OWNER_ID
        )
    )
# ==========================================
# Callback Buttons
# Part 3
# ==========================================

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()

    data = query.data

    # ==========================
    # منوی اصلی
    # ==========================

    if data == "home":

        await query.edit_message_text(
            "🏠 منوی اصلی",
            reply_markup=main_menu(
                query.from_user.id == OWNER_ID
            )
        )

        return

    # ==========================
    # پنل مدیریت
    # ==========================

    if data == "admin_panel":

        if query.from_user.id != OWNER_ID:
            return

        await query.edit_message_text(
            "🛠 پنل مدیریت",
            reply_markup=admin_menu()
        )

        return

    # ==========================
    # لیست فیلم‌ها
    # ==========================

    if data == "movies":

        movies = get_movies()

        if not movies:

            await query.edit_message_text(
                "❌ هنوز فیلمی ثبت نشده است."
            )

            return

        keyboard = []

        for movie in movies:

            keyboard.append([
                InlineKeyboardButton(
                    movie["title"],
                    callback_data=f"movie_{movie['id']}"
                )
            ])

        keyboard.append([
            InlineKeyboardButton(
                "⬅ بازگشت",
                callback_data="home"
            )
        ])

        await query.edit_message_text(
            "🎬 لیست فیلم‌ها",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return
# ==========================
    # اطلاعات فیلم
    # ==========================

    if data.startswith("movie_"):

        movie_id = int(data.split("_")[1])

        movie = get_movie(movie_id)

        if not movie:

            await query.edit_message_text(
                "❌ فیلم پیدا نشد."
            )

            return

        text = f"""
🎬 {movie["title"]}

🎭 ژانر: {movie["genre"] or "-"}
📅 سال: {movie["year"] or "-"}
🎥 کیفیت: {movie["quality"] or "-"}
⏱ مدت: {movie["duration"] or "-"}
🌍 کشور: {movie["country"] or "-"}
🎙 زبان: {movie["language"] or "-"}
📥 دانلودها: {movie["downloads"]}

📝 توضیحات:

{movie["description"] or "ثبت نشده"}
"""

        keyboard = InlineKeyboardMarkup([

            [
                InlineKeyboardButton(
                    "📥 دانلود",
                    callback_data=f"download_{movie_id}"
                )
            ],

            [
                InlineKeyboardButton(
                    "⭐ علاقه‌مندی",
                    callback_data=f"fav_{movie_id}"
                ),

                InlineKeyboardButton(
                    "🔗 لینک اختصاصی",
                    callback_data=f"link_{movie_id}"
                )

            ],

            [
                InlineKeyboardButton(
                    "⬅ بازگشت",
                    callback_data="movies"
                )
            ]

        ])

        await query.edit_message_text(
            text,
            reply_markup=keyboard
        )

        return


    # ==========================
    # دانلود
    # ==========================

    if data.startswith("download_"):

        movie_id = int(data.split("_")[1])

        movie = get_movie(movie_id)

        if not movie:
            return

        update_downloads(movie_id)

        await context.bot.send_video(

            chat_id=query.message.chat.id,

            video=movie["file_id"],

            caption=f"🎬 {movie['title']}"

        )

        return
# ==========================
    # لینک اختصاصی
    # ==========================

    if data.startswith("link_"):

        movie_id = int(data.split("_")[1])

        movie = get_movie(movie_id)

        if not movie:
            return

        await query.message.reply_text(

            "🔗 لینک اختصاصی فیلم:\n\n"

            f"{movie_link(movie['start_code'])}"

        )

        return


    # ==========================
    # علاقه‌مندی
    # ==========================

    if data.startswith("fav_"):

        movie_id = int(data.split("_")[1])

        add_favorite(
            query.from_user.id,
            movie_id
        )

        await query.answer(
            "⭐ به علاقه‌مندی‌ها اضافه شد.",
            show_alert=True
        )

        return


    # ==========================
    # فیلم تصادفی
    # ==========================

    if data == "random_movie":

        movie = get_random_movie()

        if not movie:

            await query.answer(
                "❌ هنوز فیلمی ثبت نشده.",
                show_alert=True
            )

            return

        await query.edit_message_text(

            f"🎲 فیلم پیشنهادی:\n\n{movie['title']}",

            reply_markup=InlineKeyboardMarkup([

                [
                    InlineKeyboardButton(
                        "📂 مشاهده",
                        callback_data=f"movie_{movie['id']}"
                    )
                ],

                [
                    InlineKeyboardButton(
                        "🏠 منوی اصلی",
                        callback_data="home"
                    )
                ]

            ])

        )

        return


    # ==========================
    # جستجو
    # ==========================

    if data == "search":

        ADMIN_STATE[query.from_user.id] = {
            "step": "search"
        }

        await query.message.reply_text(
            "🔍 نام فیلم را ارسال کن."
        )

        return
# ==========================
    # جدیدترین فیلم‌ها
    # ==========================

    if data == "latest":

        movies = get_movies()

        if not movies:

            await query.edit_message_text(
                "❌ هنوز فیلمی ثبت نشده است."
            )

            return

        keyboard = []

        for movie in movies[:15]:

            keyboard.append([
                InlineKeyboardButton(
                    f"🆕 {movie['title']}",
                    callback_data=f"movie_{movie['id']}"
                )
            ])

        keyboard.append([
            InlineKeyboardButton(
                "⬅ بازگشت",
                callback_data="home"
            )
        ])

        await query.edit_message_text(
            "🆕 جدیدترین فیلم‌ها",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return

    # ==========================
    # محبوب‌ترین فیلم‌ها
    # ==========================

    if data == "popular":

        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
            SELECT *
            FROM movies
            ORDER BY downloads DESC
            LIMIT 15
        """)

        movies = cur.fetchall()

        conn.close()

        if not movies:

            await query.edit_message_text(
                "❌ هنوز فیلمی ثبت نشده است."
            )

            return

        keyboard = []

        for movie in movies:

            keyboard.append([
                InlineKeyboardButton(
                    f"🔥 {movie['title']}",
                    callback_data=f"movie_{movie['id']}"
                )
            ])

        keyboard.append([
            InlineKeyboardButton(
                "⬅ بازگشت",
                callback_data="home"
            )
        ])

        await query.edit_message_text(
            "🔥 محبوب‌ترین فیلم‌ها",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return

    # ==========================
    # پنل مدیریت
    # ==========================

    if data == "add_movie":

        if query.from_user.id != OWNER_ID:
            return

        ADMIN_STATE[query.from_user.id] = {
            "step": "title"
        }

        await query.message.reply_text(
            "🎬 نام فیلم را ارسال کن."
        )

        return

    if data == "delete_movie":

        if query.from_user.id != OWNER_ID:
            return

        ADMIN_STATE[query.from_user.id] = {
            "step": "delete"
        }

        await query.message.reply_text(
            "🗑 شناسه فیلم را ارسال کن."
        )

        return

    if data == "broadcast":

        if query.from_user.id != OWNER_ID:
            return

        ADMIN_STATE[query.from_user.id] = {
            "step": "broadcast"
        }

        await query.message.reply_text(
            "📢 متن پیام همگانی را ارسال کن."
        )

        return
# ==========================
    # آمار
    # ==========================

    if data == "stats":

        if query.from_user.id != OWNER_ID:
            return

        stats = get_stats()

        text = f"""
📊 آمار ربات

👥 کاربران: {stats["users"]}

🎬 فیلم‌ها: {stats["movies"]}

📥 دانلودها: {stats["downloads"]}
"""

        await query.edit_message_text(
            text,
            reply_markup=admin_menu()
        )

        return

    # ==========================
    # پایان button()
    # ==========================

    await query.answer(
        "❌ دستور نامعتبر.",
        show_alert=True
    )
# ==========================================
# Admin Messages
# Part 8
# ==========================================

async def admin_message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    if user.id != OWNER_ID:
        return

    if user.id not in ADMIN_STATE:
        return

    state = ADMIN_STATE[user.id]

    # -----------------------
    # جستجو
    # -----------------------

    if state["step"] == "search":

        movies = search_movies(update.message.text)

        del ADMIN_STATE[user.id]

        if not movies:

            await update.message.reply_text(
                "❌ فیلمی پیدا نشد."
            )

            return

        keyboard = []

        for movie in movies:

            keyboard.append([
                InlineKeyboardButton(
                    movie["title"],
                    callback_data=f"movie_{movie['id']}"
                )
            ])

        await update.message.reply_text(
            "🔍 نتیجه جستجو:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return

    # -----------------------
    # افزودن فیلم
    # -----------------------

    if state["step"] == "title":

        state["title"] = update.message.text

        state["step"] = "video"

        await update.message.reply_text(
            "🎥 حالا فایل ویدیو را ارسال کن."
        )

        return

    if state["step"] == "video":

        if update.message.video:
            file_id = update.message.video.file_id

        elif update.message.document:
            file_id = update.message.document.file_id

        else:
            await update.message.reply_text(
                "❌ لطفاً فایل ویدیو ارسال کن."
            )
            return

        code = generate_start_code()

        add_movie(
            title=state["title"],
            genre="",
            year="",
            quality="",
            duration="",
            language="",
            country="",
            description="",
            poster="",
            file_id=file_id,
            start_code=code
        )

        del ADMIN_STATE[user.id]

        await update.message.reply_text(
            f"✅ فیلم ثبت شد.\n\n{movie_link(code)}"
        )

        return

    # -----------------------
    # حذف فیلم
    # -----------------------

    if state["step"] == "delete":

        try:
            delete_movie(int(update.message.text))
        except:
            await update.message.reply_text("❌ شناسه نامعتبر است.")
            return

        del ADMIN_STATE[user.id]

        await update.message.reply_text(
            "🗑 فیلم حذف شد."
        )

        return

    # -----------------------
    # پیام همگانی
    # -----------------------

    if state["step"] == "broadcast":

        conn = get_db()
        cur = conn.cursor()

        cur.execute("SELECT user_id FROM users")

        users = cur.fetchall()

        conn.close()

        sent = 0

        for member in users:

            try:
                await context.bot.send_message(
                    member["user_id"],
                    update.message.text
                )
                sent += 1
            except:
                pass

        del ADMIN_STATE[user.id]

        await update.message.reply_text(
            f"✅ پیام برای {sent} نفر ارسال شد."
        )