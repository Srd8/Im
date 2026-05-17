import os
import logging
import asyncio
from yt_dlp import YoutubeDL
from mutagen.mp3 import MP3
from mutagen.oggopus import OggOpus
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# إعدادات المراقبة
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = "7231249347:AAG8-y0C1lQ2Opx2Spxj-9Y3drIbsgOdEGs"

DOWNLOAD_DIR = "temp_audio"
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🎶 مرحباً بك في بوت الموسيقى العربي المتصل بـ SoundCloud! 🎶\n\n"
        "أرسل اسم الأغنية والفنان الآن، وسأجلبها لك كبصمة صوتية فورية."
    )

def get_audio_duration(file_path):
    try:
        if file_path.endswith('.mp3'):
            audio = MP3(file_path)
            total_seconds = int(audio.info.length)
        else:
            audio = OggOpus(file_path)
            total_seconds = int(audio.info.length)
        
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes}:{seconds:02d}"
    except Exception:
        return "غير محدد"

async def handle_search(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.message.text.strip()
    status_message = await update.message.reply_text(f"🔍 جاري البحث عن '{query}' في SoundCloud... ⏳")

    out_template = os.path.join(DOWNLOAD_DIR, '%(id)s.%(ext)s')
    
    # هنا التعديل: جعلنا البحث الافتراضي يتوجه لـ SoundCloud عبر scsearch1
    ydl_opts = {
        'format': 'bestaudio/best',
        'default_search': 'scsearch1',  # البحث في ساوند كلاود وجلب النتيجة الأولى
        'outtmpl': out_template,
        'noplaylist': True,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'opus',  # التحويل لصيغة البصمة الصوتية
            'preferredquality': '192',
        }],
        'quiet': True,
    }

    loop = asyncio.get_event_loop()
    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = await loop.run_in_executor(None, lambda: ydl.extract_info(query, download=True))
            
            if not info or 'entries' not in info or len(info['entries']) == 0:
                await status_message.edit_text("❌ لم أجد الأغنية في SoundCloud، جاري محاولة البحث العام...")
                return
            
            video_data = info['entries'][0]
            file_id = video_data['id']
            expected_file_path = os.path.join(DOWNLOAD_DIR, f"{file_id}.opus")
            
            title = video_data.get('title', 'أغنية غير معروفة')
            uploader = video_data.get('uploader', 'فنان غير معروف')
            duration_str = get_audio_duration(expected_file_path)

            await status_message.edit_text("⚡ جاري إرسال البصمة الصوتية الآن...")

            caption_text = f"🎤 الفنان: {uploader}\n🎵 الأغنية: {title}\n⏱ المدة: {duration_str} دقائق"

            with open(expected_file_path, 'rb') as voice_file:
                await update.message.reply_voice(
                    voice=voice_file,
                    caption=caption_text
                )
            
            await status_message.delete()

            if os.path.exists(expected_file_path):
                os.remove(expected_file_path)

    except Exception as e:
        logger.error(f"Error: {e}")
        await status_message.edit_text("❌ واجهت مشكلة في معالجة الصوت. تأكد من تثبيت FFmpeg على السيرفر.")

def main() -> None:
    application = Application.builder().token(BOT_TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_search))
    
    print("🚀 البوت يعمل الآن ويبحث عبر SoundCloud...")
    application.run_polling()

if __name__ == '__main__':
    main()
