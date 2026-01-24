import discord
from discord.ext import commands
import random
import json
import os
import asyncio
from datetime import datetime, timedelta
from flask import Flask
from threading import Thread

# ==========================================
# 1. نظام الحفاظ على تشغيل البوت (Keep Alive)
# ==========================================
app = Flask('')

@app.route('/')
def home():
    return "البوت يعمل بنجاح!"

def run_flask():
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run_flask)
    t.start()

# ==========================================
# 2. إعدادات البوت وقاعدة البيانات
# ==========================================
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents, help_command=None)

DB_FILE = "economy_data.json"

def load_db():
    if not os.path.exists(DB_FILE): return {}
    with open(DB_FILE, "r") as f: return json.load(f)

def save_db(data):
    with open(DB_FILE, "w") as f: json.dump(data, f, indent=4)

def get_acc(uid):
    data = load_db()
    uid = str(uid)
    if uid not in data:
        # حماية تلقائية لمدة 5 ساعات للمستخدم الجديد
        p_end = (datetime.now() + timedelta(hours=5)).isoformat()
        data[uid] = {"wallet": 1000, "bank": 0, "protection": p_end, "items": {}}
        save_db(data)
    return data

# ==========================================
# 3. أمر القائمة (تغيير الاسم إلى Boo)
# ==========================================
@bot.command(name="الاوامر")
async def commands_list(ctx):
    # تم تغيير العنوان هنا إلى Boo
    embed = discord.Embed(title="Boo | قائمة الألعاب", color=0x2b2d31)
    menu = (
        "💰 **راتب :** 🟢 جاهز للعب\n"
        "💸 **بخشيش :** 🟢 جاهز للعب\n"
        "🍀 **حظ :** 🟢 جاهز للعب\n"
        "🎡 **روليت :** 🟢 جاهز للعب\n"
        "🥷 **نهب :** 🟢 جاهز للعب\n"
        "⚔️ **رهان :** 🟢 جاهز للعب\n"
        "📈 **استثمار :** 🟢 جاهز للعب\n"
        "💹 **تداول :** 🟢 جاهز للعب\n"
        "🃏 **قمار :** 🟢 جاهز للعب\n"
        "🎲 **نرد :** 🟢 جاهز للعب\n"
        "🕹️ **لعبه :** 🟢 جاهز للعب\n"
        "🎨 **لون :** 🟢 جاهز للعب\n"
        "🍎 **فواكه :** 🟢 جاهز للعب\n"
        "🚀 **تسريع :** 🟢 جاهز للعد\n"
        "📦 **بيع :** 🟢 جاهز للعب\n"
        "🛒 **شراء :** 🟢 جاهز للعب"
    )
    embed.description = menu
    embed.set_footer(text=f"طلب بواسطة: {ctx.author.name}")
    await ctx.send(embed=embed)

# ==========================================
# 4. أوامر كسب المال واللعب
# ==========================================

@bot.command()
@commands.cooldown(1, 86400, commands.BucketType.user)
async def راتب(ctx):
    data = get_acc(ctx.author.id)
    gain = random.randint(1000, 3000)
    data[str(ctx.author.id)]["wallet"] += gain
    save_db(data)
    await ctx.send(f"✅ **راتب:** استلمت راتبك اليومي بقيمة `{gain:,}` عملة.")

@bot.command()
@commands.cooldown(1, 600, commands.BucketType.user)
async def بخشيش(ctx):
    data = get_acc(ctx.author.id)
    gain = random.randint(100, 500)
    data[str(ctx.author.id)]["wallet"] += gain
    save_db(data)
    await ctx.send(f"💸 **بخشيش:** حصلت على مكافأة `{gain:,}` عملة!")

@bot.command()
async def فواكه(ctx, amount: int = 100):
    data = get_acc(ctx.author.id)
    if amount > data[str(ctx.author.id)]["wallet"]: return await ctx.send("❌ محفظتك لا تكفي!")
    
    slots = ["🍎", "🍊", "🍇", "🍒", "💎"]
    res = [random.choice(slots) for _ in range(3)]
    data[str(ctx.author.id)]["wallet"] -= amount
    
    if res[0] == res[1] == res[2]:
        win = amount * 10
        data[str(ctx.author.id)]["wallet"] += win
        msg = f"🎰 | {' | '.join(res)} | **فوز ساحق!** ربحت `{win:,}`"
    else:
        msg = f"🎰 | {' | '.join(res)} | حظاً أوفر."
    save_db(data)
    await ctx.send(msg)

@bot.command()
async def نهب(ctx, member: discord.Member):
    if member == ctx.author: return
    data = get_acc(ctx.author.id)
    target = get_acc(member.id)
    
    p_str = target[str(member.id)].get("protection")
    if p_str and datetime.now() < datetime.fromisoformat(p_str):
        return await ctx.send("🛡️ هذا الشخص محمي حالياً، لا يمكنك نهبه!")

    if random.random() < 0.4:
        stolen = random.randint(100, int(target[str(member.id)]["wallet"] * 0.3 + 1))
        data[str(ctx.author.id)]["wallet"] += stolen
        target[str(member.id)]["wallet"] -= stolen
        save_db(data)
        await ctx.send(f"🥷 نجحت في نهب `{stolen:,}` عملة من {member.mention}!")
    else:
        await ctx.send(f"🚓 كبسة! حاولت سرقة {member.mention} وهربت قبل وصول الشرطة.")

# ==========================================
# 5. أوامر البنك والتجارة
# ==========================================

@bot.command()
async def بنك(ctx):
    data = get_acc(ctx.author.id)
    wallet = data[str(ctx.author.id)]["wallet"]
    bank = data[str(ctx.author.id)]["bank"]
    embed = discord.Embed(title=f"🏦 بنك {ctx.author.name}", color=0x3498db)
    embed.add_field(name="💵 المحفظة", value=f"`{wallet:,}`")
    embed.add_field(name="💳 البنك", value=f"`{bank:,}`")
    await ctx.send(embed=embed)

@bot.command()
async def ايداع(ctx, amount: str):
    data = get_acc(ctx.author.id)
    wallet = data[str(ctx.author.id)]["wallet"]
    if amount.lower() == "all": amount = wallet
    else:
        try:
            amount = int(amount)
        except ValueError:
            return await ctx.send("❌ يرجى إدخال مبلغ صحيح.")
    
    if amount > wallet: return await ctx.send("❌ رصيدك لا يكفي.")
    data[str(ctx.author.id)]["wallet"] -= amount
    data[str(ctx.author.id)]["bank"] += amount
    save_db(data)
    await ctx.send(f"🏦 تم إيداع `{amount:,}` عملة.")

# ==========================================
# 6. تشغيل البوت
# ==========================================

@bot.event
async def on_ready():
    print(f'✅ تم تسجيل الدخول باسم: {bot.user}')

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"⏳ انتظر `{round(error.retry_after)}` ثانية قبل المحاولة مجدداً.")

# تأكد من استدعاء keep_alive قبل bot.run
keep_alive() 

# تشغيل البوت باستخدام التوكن من البيئة
bot.run(os.environ.get('TOKEN'))
