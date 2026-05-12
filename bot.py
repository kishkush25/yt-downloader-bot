from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

import yt_dlp
import os

BOT_TOKEN = os.getenv("8690697201:AAHC7Ohv7PSZMqNzSvcwdl0M5i41VTOfl_Y")

# START COMMAND
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎥 Send me a YouTube video link"
    )


# HANDLE YOUTUBE LINK
async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text

    await update.message.reply_text("🔍 Fetching available qualities...")

    ydl_opts = {
        'quiet': True
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        formats = info.get("formats", [])

        qualities = set()

        for f in formats:
            height = f.get("height")
            ext = f.get("ext")

            if height and ext == "mp4":
                qualities.add(height)

        qualities = sorted(qualities)

        keyboard = []

        # MP3 Button
        keyboard.append([
            InlineKeyboardButton(
                "🎵 MP3",
                callback_data=f"mp3|{url}"
            )
        ])

        # QUALITY BUTTONS
        row = []

        for q in qualities:
            row.append(
                InlineKeyboardButton(
                    f"📹 {q}p",
                    callback_data=f"{q}|{url}"
                )
            )

            if len(row) == 2:
                keyboard.append(row)
                row = []

        if row:
            keyboard.append(row)

        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text(
            "📥 Choose quality:",
            reply_markup=reply_markup
        )

    except Exception as e:
        await update.message.reply_text(f"❌ Error:\n{e}")


# BUTTON CLICK
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data.split("|")
    quality = data[0]
    url = data[1]

    msg = await query.message.reply_text("⏳ Downloading...")

    try:

        # MP3 DOWNLOAD
        if quality == "mp3":

            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': '%(title)s.%(ext)s',
                'ffmpeg_location': '/data/data/com.termux/files/usr/bin/ffmpeg',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)

                filename = ydl.prepare_filename(info)

                filename = os.path.splitext(filename)[0] + ".mp3"

            await query.message.reply_audio(
                audio=open(filename, 'rb'),
                title=info.get("title")
            )

            os.remove(filename)

        # VIDEO DOWNLOAD
        else:

            ydl_opts = {
                'format': f'bestvideo[height<={quality}]+bestaudio/best',
                'outtmpl': '%(title)s.%(ext)s',
                'merge_output_format': 'mp4',
                'ffmpeg_location': '/data/data/com.termux/files/usr/bin/ffmpeg',
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)

                filename = ydl.prepare_filename(info)

                filename = os.path.splitext(filename)[0] + ".mp4"

            await query.message.reply_video(
                video=open(filename, 'rb'),
                caption=info.get("title")
            )

            os.remove(filename)

        await msg.delete()

    except Exception as e:
        await query.message.reply_text(f"❌ Download Failed:\n{e}")


# MAIN FUNCTION
def main():

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_link
        )
    )

    app.add_handler(
        CallbackQueryHandler(button_click)
    )

    print("🤖 Bot Running...")

    app.run_polling()


if __name__ == "__main__":
    main()
