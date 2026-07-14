import discord
from discord.ext import commands
import logging
import json
import os
from dotenv import load_dotenv
import asyncio

# استيراد Database Manager
from utils.db import db

# تحميل متغيرات البيئة
load_dotenv()

# إعداد Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(name)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler('logs/audit.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# تحميل الإعدادات
with open('config.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

# إنشاء البوت
intents = discord.Intents.default()
intents.message_content = True

class ROXDBot(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.config = config
        self.db = db  # إضافة قاعدة البيانات

bot = ROXDBot(
    command_prefix=config['bot']['prefix'],
    intents=intents
)

# حدث البدء - تهيئة قاعدة البيانات
@bot.event
async def on_ready():
    logger.info(f"✅ Bot logged in as {bot.user} (ID: {bot.user.id})")
    
    # تهيئة قاعدة البيانات (مرة واحدة فقط)
    if not bot.db.db:
        await bot.db.initialize()
    
    try:
        synced = await bot.tree.sync()
        logger.info(f"✅ Synced {len(synced)} command(s)")
    except Exception as e:
        logger.error(f"❌ Failed to sync commands: {e}")

# معالج الأخطاء العام
@bot.event
async def on_command_error(ctx, error):
    """معالجة الأخطاء العامة"""
    
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("❌ أمر غير معروف. استخدم `!help` للمساعدة")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ ليس لديك الصلاحيات اللازمة")
    else:
        logger.error(f"Unhandled command error: {error}")
        await ctx.send("❌ حدث خطأ غير متوقع")

# تحميل Cogs
async def load_cogs():
    """تحميل جميع Cogs من مجلد cogs"""
    cogs_path = 'cogs'
    
    if not os.path.exists(cogs_path):
        logger.warning(f"⚠️ مجلد {cogs_path} غير موجود")
        return
    
    for filename in os.listdir(cogs_path):
        if filename.endswith('.py') and filename != '__init__.py':
            try:
                cog_name = filename[:-3]
                await bot.load_extension(f'cogs.{cog_name}')
                logger.info(f"✅ تم تحميل Cog: {cog_name}")
            except Exception as e:
                logger.error(f"❌ فشل تحميل {filename}: {e}")

# تشغيل البوت
async def main():
    await load_cogs()
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        logger.error("❌ DISCORD_TOKEN غير موجود في .env")
        return
    
    async with bot:
        await bot.start(token)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("🛑 البوت توقف بواسطة المستخدم")
    except Exception as e:
        logger.critical(f"💥 خطأ حرج: {e}")