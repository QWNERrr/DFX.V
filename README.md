# 🤠 ROX-D Bot

> **بوت Discord متقدم لمجتمع ROX-D Gaming Community**

خادم مركزي لإدارة، أتمتة، وتحسين تجربة أعضاء مجتمع ROX-D على Discord. مع دعم كامل لأوامر النظام الآمنة، إدارة قاعدة البيانات، وتكاملات Red Dead Online.

---

## ✨ المميزات

- 🔐 **أمان عالي الجودة**
  - معالجة آمنة للأوامر مع منع Command Injection
  - نظام أذونات متقدم (Owner-only)
  - Audit logging شامل لكل العمليات

- ⚡ **أداء محسّن**
  - Async/Await بالكامل (Non-blocking)
  - Connection pooling لقاعدة البيانات
  - معالجة أخطاء مركزية

- 📊 **قاعدة بيانات قوية**
  - SQLite مع aiosqlite
  - Automatic migrations
  - CRUD operations جاهزة

- 🎮 **دعم Red Dead Online**
  - إدارة بيانات اللاعبين
  - Webhook integration
  - تتبع الأحداث والإحصائيات

- 📦 **معمارية احترافية**
  - Cogs-based architecture
  - Config management منفصل
  - Utils مركزية وقابلة لإعادة الاستخدام

---

## 🚀 التثبيت السريع

### المتطلبات
- Python 3.10+
- pip (مدير المكتبات)
- Git

### الخطوات

1. **انسخ المستودع:**
```bash
git clone https://github.com/QWNERrr/DFX.V.git
cd DFX.V
```

2. **أنشئ بيئة افتراضية:**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **ثبّت المكتبات:**
```bash
pip install -r requirements.txt
```

4. **أنشئ ملف `.env`:**
```bash
# Windows
copy .env.example .env

# macOS/Linux
cp .env.example .env
```

5. **أضف توكن البوت في `.env`:**
```env
DISCORD_TOKEN=your_bot_token_here
```

6. **حدّث `config.json` بمعرف Discord الخاص بك:**
```json
{
  "bot": {
    "owner_ids": [YOUR_DISCORD_ID_HERE]
  }
}
```

7. **شغّل البوت:**
```bash
python bot.py
```

---

## 📋 هيكل المشروع

```
DFX.V/
├── 📄 bot.py                    # ملف التشغيل الرئيسي
├── 📄 config.json              # إعدادات البوت
├── 📄 requirements.txt          # المكتبات المطلوبة
├── 📄 README.md               # هذا الملف
├── 📄 .gitignore              # ملفات مُستثناة من Git
├── .env.example               # مثال لملف البيئة
│
├── 📁 cogs/                    # الأوامر والميزات
│   ├── __init__.py
│   ├── admin.py               # أوامر النظام
│   ├── game_tools.py          # أدوات Red Dead Online
│   └── webhooks.py            # معالجات Webhook
│
├── 📁 utils/                   # أدوات مساعدة
│   ├── __init__.py
│   ├── db.py                  # إدارة قاعدة البيانات
│   ├── security.py            # دوال الأمان والتحقق
│   └── config_loader.py       # تحميل الإعدادات
│
├── 📁 logs/                    # سجلات الأمان
│   └── audit.log
│
└── 📁 data/                    # بيانات المشروع
    └── rox-d.db              # قاعدة البيانات
```

---

## 💬 الأوامر المتاحة

### أوامر الإدارة (Admin Only)

| الأمر | الوصف | الاستخدام |
|-------|-------|----------|
| `!exec` | تنفيذ أوامر النظام | `!exec status` |
| `!ping` | التحقق من اتصال البوت | `!ping` |
| `!history` | عرض سجل الأوامر | `!history` |

### أوامر اللعبة (قريباً 🎮)

```
!set_level <number>      - تعيين مستوى اللاعب
!player_stats            - عرض إحصائيات اللاعب
!rdo_events              - آخر أحداث Red Dead Online
```

---

## 🔒 الأمان

هذا البوت يتبع أفضل الممارسات الأمنية:

✅ **منع Command Injection** - استخدام subprocess بدون shell=True
✅ **Whitelist للأوامر** - فقط الأوامر المصرحة يمكن تنفيذها
✅ **Owner-only access** - فقط صاحب البوت يمكنه تنفيذ أوامر حساسة
✅ **Audit Logging** - كل العمليات يتم تسجيلها
✅ **Secrets Management** - Tokens في .env وليس في الكود
✅ **Input Validation** - كل المدخلات يتم التحقق منها

---

## 🛠️ التطوير والمساهمة

### إضافة ميزة جديدة

1. **أنشئ Cog جديد** في `cogs/`:
```python
from discord.ext import commands

class MyFeatureCog(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.db = bot.db
    
    @commands.command()
    async def my_command(self, ctx):
        await ctx.send("Hello!")

async def setup(bot):
    await bot.add_cog(MyFeatureCog(bot))
```

2. **البوت سيحمله تلقائياً** عند البدء ✨

### معايير الكود

- استخدم **Type hints** في جميع الدوال
- اكتب **Docstrings** واضحة
- استخدم **async/await** في العمليات الطويلة
- سجل الأخطاء باستخدام `logger`

---

## 📚 المكتبات المستخدمة

- **discord.py** - مكتبة Discord الرسمية
- **aiosqlite** - قاعدة بيانات غير متزامنة
- **python-dotenv** - إدارة متغيرات البيئة

---

## 📞 الدعم والتواصل

- **صاحب المشروع:** QWNERrr
- **مجتمع ROX-D:** [رابط السيرفر]
- **Bug Reports:** فتح issue جديد
- **اقتراحات:** Discussions في GitHub

---

## 📜 الترخيص

هذا المشروع مرخص تحت **Boost Software License 1.0** - راجع ملف LICENSE للتفاصيل.

---

## 🙏 شكر خاص

شكر لـ:
- مجتمع **discord.py**
- مجتمع **Red Dead Redemption Online**
- جميع المساهمين في هذا المشروع

---

**صُنع بـ ❤️ لمجتمع ROX-D Gaming**