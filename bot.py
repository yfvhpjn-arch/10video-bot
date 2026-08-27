import os
import subprocess
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    filters,
)

MY_ADMIN_ID = 5778201441
MAIN_CHANNEL_ID = -1004474293643


async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
  user_id = update.effective_user.id
  if user_id != MY_ADMIN_ID:
    return

  url = update.message.text
  if ".m3u8" in url:
    status_msg = await update.message.reply_text(
        "⏳ جاري معالجة الفيديو وسحبه عبر السيرفر..."
    )

    output_file = "video.mp4"
    cmd = ["ffmpeg", "-i", url, "-c", "copy", output_file]

    process = subprocess.run(
        cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )

    if process.returncode == 0:
      await status_msg.edit_text("📤 جاري رفع الفيديو إلى قناتك الرئيسية...")
      with open(output_file, "rb") as video_file:
        await context.bot.send_video(
            chat_id=MAIN_CHANNEL_ID,
            video=video_file,
            supports_streaming=True,
        )
      await status_msg.edit_text(
          "✅ تم السحب والرفع للقناة الرئيسية! قم بتحويله للقناة المطلوبة."
      )

      if os.path.exists(output_file):
        os.remove(output_file)
    else:
      await status_msg.edit_text("❌ حدث خطأ في الرابط أو معالجة الـ m3u8.")
  else:
    await status_msg.reply_text("الرجاء إرسال رابط m3u8 صالح.")


if name == "main":
  TOKEN = "8870300853:AAEuEmoZzbrS4CGweNh2Ya_m9MpvaLXNlGc"

  app = ApplicationBuilder().token(TOKEN).build()
  app.add_handler(
      MessageHandler(filters.TEXT & (~filters.COMMAND), handle_link)
  )

  print("Bot is running...")
  app.run_polling()
