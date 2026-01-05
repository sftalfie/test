import discord
from discord.ext import commands
import json
import random
import os
import time
import asyncio
from dotenv import load_dotenv

# --- 1. CONFIGURATION ---

# Load variables from .env
load_dotenv() 

# Get the token
TOKEN = os.getenv('DISCORD_TOKEN')

# 🔍 DEBUG CHECK:
if TOKEN is None:
    print("❌ ERROR: The token is not loading!")
    print("Make sure you created a file named '.env' (not .env.txt)")
    print("And inside it wrote: DISCORD_TOKEN=your_token_here")
    exit() # Stop the bot so it doesn't crash with a confusing error later
else:
    print("✅ Token loaded successfully.")

# ... Rest of your code below ...p # ⚠️ REGENERATE YOUR TOKEN!
ADMIN_IDS = [
    324620865704558592, 
    228586807921475584,
    1351110606266171537
]
def get_prefix(bot, message):
    return commands.when_mentioned_or('i ', 'I ', 'i', 'I', '/', '!', '')(bot, message)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix=get_prefix, intents=intents, help_command=None, case_insensitive=True)

DATA_FILE = 'players.json'

# --- 2. GAME DATA ---

def get_req_xp(level):
    return int(50 * (level ** 3.1))

# --- NEW DROPS SYSTEM ---
# Weight = Chance to drop (Higher = Common, Lower = Rare)
WOOD_DROPS = [
    {"name": "log",          "price": 5,    "weight": 60, "xp": 5,  "emoji": "🪵", "rarity": "Common"},
    {"name": "oak wood",     "price": 25,   "weight": 25, "xp": 10, "emoji": "🌳", "rarity": "Uncommon"},
    {"name": "willow wood",  "price": 100,  "weight": 10, "xp": 25, "emoji": "🌿", "rarity": "Rare"},
    {"name": "golden wood",  "price": 1000, "weight": 1,  "xp": 100, "emoji": "✨", "rarity": "LEGENDARY"}
]

FISH_DROPS = [
    {"name": "fish",         "price": 15,   "weight": 60, "xp": 5,  "emoji": "🐟", "rarity": "Common"},
    {"name": "salmon",       "price": 40,   "weight": 25, "xp": 10, "emoji": "🍣", "rarity": "Uncommon"},
    {"name": "pufferfish",   "price": 150,  "weight": 10, "xp": 30, "emoji": "🐡", "rarity": "Rare"},
    {"name": "shark",        "price": 2500, "weight": 1,  "xp": 150, "emoji": "🦈", "rarity": "LEGENDARY"}
]

MOBS = {
    1: {"name": "Rat", "atk": 5, "hp": 20, "xp": 10, "coin": 20, "emoji": "🐀"},
    2: {"name": "Goblin", "atk": 15, "hp": 50, "xp": 30, "coin": 50, "emoji": "👺"},
    3: {"name": "Wolf", "atk": 30, "hp": 120, "xp": 80, "coin": 100, "emoji": "🐺"},
    4: {"name": "Zombie", "atk": 50, "hp": 250, "xp": 150, "coin": 200, "emoji": "🧟"},
    5: {"name": "Skeleton", "atk": 80, "hp": 500, "xp": 300, "coin": 400, "emoji": "💀"},
    6: {"name": "Ghost", "atk": 120, "hp": 1000, "xp": 600, "coin": 800, "emoji": "👻"},
    7: {"name": "Gargoyle", "atk": 180, "hp": 2500, "xp": 1200, "coin": 1500, "emoji": "🦇"},
    8: {"name": "Vampire", "atk": 250, "hp": 5000, "xp": 2500, "coin": 3000, "emoji": "🧛"},
    9: {"name": "Golem", "atk": 400, "hp": 10000, "xp": 5000, "coin": 6000, "emoji": "🗿"},
    10: {"name": "Dragon", "atk": 600, "hp": 25000, "xp": 10000, "coin": 12000, "emoji": "🐉"},
}

BOSSES = {
    1: {"name": "Slime King", "atk": 40, "hp": 300, "xp": 500, "coin": 1000, "emoji": "🦠", "req_lvl": 3},
    2: {"name": "Orc Chief", "atk": 80, "hp": 800, "xp": 2000, "coin": 3000, "emoji": "👹", "req_lvl": 10},
    3: {"name": "Werewolf", "atk": 150, "hp": 2000, "xp": 5000, "coin": 8000, "emoji": "🐕", "req_lvl": 15},
    4: {"name": "Lich", "atk": 300, "hp": 5000, "xp": 15000, "coin": 20000, "emoji": "🧙", "req_lvl": 20},
    5: {"name": "Giant", "atk": 500, "hp": 12000, "xp": 40000, "coin": 50000, "emoji": "👣", "req_lvl": 25},
    6: {"name": "Demon", "atk": 800, "hp": 30000, "xp": 100000, "coin": 100000, "emoji": "😈", "req_lvl": 30},
    7: {"name": "Hydra", "atk": 1200, "hp": 80000, "xp": 250000, "coin": 250000, "emoji": "🐍", "req_lvl": 35},
    8: {"name": "Kraken", "atk": 2000, "hp": 200000, "xp": 600000, "coin": 600000, "emoji": "🦑", "req_lvl": 40},
    9: {"name": "Titan", "atk": 3500, "hp": 500000, "xp": 1500000, "coin": 1500000, "emoji": "🌋", "req_lvl": 45},
    10: {"name": "VOID GOD", "atk": 9999, "hp": 999999, "xp": 9999999, "coin": 9999999, "emoji": "🌌", "req_lvl": 50},
}

RECIPES = {
    "wooden sword":   {"type": "sword", "stat": 10,   "cost": {"log": 5}, "req": "Fist", "emoji": "🪵"},
    "stone sword":    {"type": "sword", "stat": 25,   "cost": {"stone": 10}, "req": "Wooden Sword", "emoji": "🪨"},
    "copper sword":   {"type": "sword", "stat": 40,   "cost": {"copper": 15}, "req": "Stone Sword", "emoji": "🥉"},
    "iron sword":     {"type": "sword", "stat": 60,   "cost": {"iron": 20}, "req": "Copper Sword", "emoji": "⚔️"},
    "steel sword":    {"type": "sword", "stat": 90,   "cost": {"iron": 50}, "req": "Iron Sword", "emoji": "🔩"},
    "golden sword":   {"type": "sword", "stat": 120,  "cost": {"gold": 20}, "req": "Steel Sword", "emoji": "🟡"},
    "diamond sword":  {"type": "sword", "stat": 200,  "cost": {"diamond": 10}, "req": "Golden Sword", "emoji": "💎"},
    "emerald sword":  {"type": "sword", "stat": 350,  "cost": {"emerald": 10}, "req": "Diamond Sword", "emoji": "💚"},
    "obsidian sword": {"type": "sword", "stat": 600,  "cost": {"obsidian": 15}, "req": "Emerald Sword", "emoji": "🟣"},
    "god sword":      {"type": "sword", "stat": 1000, "cost": {"diamond": 50, "obsidian": 50}, "req": "Obsidian Sword", "emoji": "⚡"},
    
    "wooden armor":   {"type": "armor", "stat": 5,    "cost": {"log": 10}, "req": "Cloth", "emoji": "🟤"},
    "stone armor":    {"type": "armor", "stat": 15,   "cost": {"stone": 20}, "req": "Wooden Armor", "emoji": "🌑"},
    "copper armor":   {"type": "armor", "stat": 25,   "cost": {"copper": 25}, "req": "Stone Armor", "emoji": "🥉"},
    "iron armor":     {"type": "armor", "stat": 40,   "cost": {"iron": 40}, "req": "Copper Armor", "emoji": "🛡️"},
    "steel armor":    {"type": "armor", "stat": 65,   "cost": {"iron": 100}, "req": "Iron Armor", "emoji": "🔩"},
    "golden armor":   {"type": "armor", "stat": 90,   "cost": {"gold": 40}, "req": "Steel Armor", "emoji": "🟡"},
    "diamond armor":  {"type": "armor", "stat": 150,  "cost": {"diamond": 20}, "req": "Golden Armor", "emoji": "💠"},
    "emerald armor":  {"type": "armor", "stat": 250,  "cost": {"emerald": 20}, "req": "Diamond Armor", "emoji": "💚"},
    "obsidian armor": {"type": "armor", "stat": 450,  "cost": {"obsidian": 30}, "req": "Emerald Armor", "emoji": "🟣"},
    "god armor":      {"type": "armor", "stat": 800,  "cost": {"diamond": 100, "obsidian": 100}, "req": "Obsidian Armor", "emoji": "⚡"},
}

# Added the new fish and wood types to sell prices
SELL_PRICES = {
    "log": 5, "oak wood": 25, "willow wood": 100, "golden wood": 1000,
    "fish": 15, "salmon": 40, "pufferfish": 150, "shark": 2500, "cooked fish": 30,
    "stone": 10, "carrot": 20, 
    "copper": 40, "iron": 80, "gold": 200, "diamond": 500, "emerald": 800, "obsidian": 1000
}

PET_TYPES = {
    "Slime": {"bonus_hp": 20, "bonus_atk": 2, "emoji": "💧"},
    "Wolf": {"bonus_hp": 10, "bonus_atk": 8, "emoji": "🐕"},
    "Dragon": {"bonus_hp": 50, "bonus_atk": 15, "emoji": "🐉"}
}

# --- 3. DATABASE ---

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r') as f: return json.load(f)
        except: return {}
    return {}

def save_data(data):
    with open(DATA_FILE, 'w') as f: json.dump(data, f, indent=4)

players = load_data()

def get_player(user_id, name="Unknown"):
    str_id = str(user_id)
    if str_id not in players:
        players[str_id] = {
            "name": name, "tt": 0, "area": 1, "level": 1, "xp": 0, "hp": 100, "max_hp": 100,
            "coins": 0, "capsules": 0, "atk": 5, "def": 0,
            "sword": "Fist", "armor": "Cloth", "pet": None,
            "inventory": {"life potion": 0, "dungeon key": 0, "log": 0, "fish": 0},
            "multipliers": {"xp": 1.0, "coin": 1.0},
            "cooldowns": {"daily": 0, "weekly": 0}
        }
        save_data(players)
    
    p = players[str_id]
    p['name'] = name
    if "pet" not in p: p["pet"] = None
    if "multipliers" not in p: p["multipliers"] = {"xp": 1.0, "coin": 1.0}
    if "tt" not in p: p["tt"] = 0
    if "capsules" not in p: p["capsules"] = 0
    return p

def check_level_up(p):
    scale = 1 + (p['tt'] * 0.5)
    req = int(get_req_xp(p["level"]) * scale)
    if p["xp"] >= req:
        p["level"] += 1; p["xp"] -= req
        p["max_hp"] += 10 + (p['tt'] * 5)
        p["atk"] += 2 + p['tt']
        p["def"] += 1 + p['tt']
        return True
    return False

# --- 4. ADVANCED ANIMATION HELPER ---
async def animate_action(ctx, action_type):
    animations = {
        "craft": ["🛠️ `[🔨      ]` 🛡️ *Aligning materials...*", "🛠️ `[  🔨    ]` 🛡️ *Forging shape...*", "🛠️ `[    🔨  ]` 💥 *Striking hot iron!*", "✨ `[======✅]` ⚔️ *Polishing...*"],
        "hunt": ["⚔️ `[🏃      ]` 👹 *Tracking enemy...*", "⚔️ `[  🤺    ]` 👹 *Engaging combat!*", "⚔️ `[    ⚔️  ]` 💥 *Clash of steel!*", "🩸 `[======💀]` 🗡️ *Enemy fallen!*"],
        "chop": ["🪓 `[🚶      ]` 🌲 *Finding a tree...*", "🪓 `[  🪓    ]` 🌲 *Swinging axe...*", "🪓 `[    💥  ]` 🪵 *TIMBER!*", "🍂 `[======✅]` 🪵 *Collecting logs...*"],
        "mine": ["⛏️ `[🔦      ]` 🌑 *Searching cave...*", "⛏️ `[  ⛏️    ]` 🌑 *Striking rock...*", "⛏️ `[    💥  ]` 💎 *CRACK!*", "✨ `[======✅]` 💎 *Inspecting loot...*"],
        "fish": ["🎣 `[🎣      ]` 🌊 *Casting line...*", "🎣 `[  🐟    ]` 🌊 *Fish approaching...*", "🎣 `[    ❗  ]` 💦 *The line tugs!*", "🐟 `[======✅]` 🎣 *Reeling it in!*"],
        "farm": ["🌾 `[💧      ]` 🌱 *Watering crops...*", "🌾 `[  ☀️    ]` 🌿 *Sunlight hits...*", "🌾 `[    🥕  ]` ✨ *Growth spurt!*", "🥕 `[======✅]` 🧺 *Harvest time!*"],
        "cook": ["🍳 `[🔥      ]` 🐟 *Heating pan...*", "🍳 `[  🍳    ]` 🐟 *Sizzling...*", "🍳 `[    ♨️  ]` 🍲 *Smells good!*", "🍽️ `[======✅]` 😋 *Plating up!*"],
        "hatch": ["🥚 `[🥚      ]` ❓ *Warming egg...*", "🥚 `[  🐣    ]` ❓ *It's cracking...*", "🥚 `[    ✨  ]` 🐉 *Something is emerging!*"],
        "unbox": ["📦 `[🔐      ]` 📦 *Breaking seal...*", "📦 `[  🔓    ]` 📦 *Lid opening...*", "📦 `[    ✨  ]` 🎁 *Revealing loot...*"]
    }
    frames = animations.get(action_type, ["⌛ Loading..."])
    msg = await ctx.send(frames[0])
    for frame in frames[1:]:
        await asyncio.sleep(0.7)
        await msg.edit(content=frame)
    await asyncio.sleep(0.5)
    return msg

# --- 5. CORE COMMANDS ---

@bot.event
async def on_ready():
    print(f'✅ Logged in as {bot.user.name}')

@bot.command()
async def help(ctx):
    embed = discord.Embed(title="Game Manual", color=discord.Color.dark_theme())
    embed.add_field(name="🗡️ Combat", value="`hunt`, `dungeon`, `heal`, `duel @user` ", inline=False)
    embed.add_field(name="🎒 Progress", value="`profile`, `inventory`, `shop`, `recipes`, `craft`, `hatch`, `unbox`, `top` ", inline=False)
    embed.add_field(name="🛠️ Work", value="`chop`, `mine`, `fish`, `farm`, `cook` ", inline=False)
    embed.add_field(name="🌀 Prestige", value="`time travel`", inline=False)
    await ctx.send(embed=embed)

@bot.command(aliases=['p'])
async def profile(ctx):
    p = get_player(ctx.author.id, ctx.author.name)
    pet_display = f"{PET_TYPES[p['pet']]['emoji']} {p['pet']}" if p['pet'] else "None"
    embed = discord.Embed(title=f"👤 {p['name']}", color=discord.Color.blue())
    embed.add_field(name="Stats", value=f"❤️ {p['hp']}/{p['max_hp']}\n⚔️ {p['atk']} | 🛡️ {p['def']}")
    embed.add_field(name="Gear", value=f"🗡️ {p['sword']}\n🛡️ {p['armor']}\n🐾 {pet_display}")
    embed.add_field(name="Progress", value=f"⭐ Lvl: {p['level']}\n📍 Area: {p['area']}\n🌀 TT: {p['tt']}")
    embed.add_field(name="Wallet", value=f"💰 {p['coins']:,} Coins")
    await ctx.send(embed=embed)

@bot.command()
async def top(ctx):
    sorted_players = sorted(players.values(), key=lambda x: x['coins'], reverse=True)[:10]
    leaderboard = ""
    for i, p in enumerate(sorted_players, 1):
        leaderboard += f"{i}. **{p['name']}** - 💰 {p['coins']:,}\n"
    embed = discord.Embed(title="🏆 Global Rich List", description=leaderboard, color=discord.Color.gold())
    await ctx.send(embed=embed)

@bot.command(aliases=['inv'])
async def inventory(ctx):
    p = get_player(ctx.author.id, ctx.author.name)
    inv_txt = "\n".join([f"**{k.title()}**: {v}" for k, v in p['inventory'].items() if v > 0])
    embed = discord.Embed(title="🎒 Inventory", description=inv_txt if inv_txt else "Empty", color=discord.Color.greyple())
    await ctx.send(embed=embed)

@bot.command()
async def recipes(ctx):
    embed = discord.Embed(title="📜 Crafting Recipes", color=discord.Color.orange())
    for name, data in RECIPES.items():
        cost_txt = ", ".join([f"{amt}x {res.title()}" for res, amt in data['cost'].items()])
        stat_txt = f"⚔️ {data['stat']}" if data['type'] == 'sword' else f"🛡️ {data['stat']}"
        embed.add_field(name=f"{data['emoji']} {name.title()}", value=f"**Stats:** {stat_txt}\n**Cost:** {cost_txt}\n**Req:** {data['req']}", inline=True)
    await ctx.send(embed=embed)

# --- 6. ANIMATED ACTIONS ---

@bot.command()
@commands.cooldown(1, 5, commands.BucketType.user)
async def hunt(ctx):
    p = get_player(ctx.author.id, ctx.author.name)
    if p["hp"] <= 0: return await ctx.send("💀 Heal first!")
    msg = await animate_action(ctx, "hunt")
    mob = MOBS.get(p['area'], MOBS[1])
    is_shiny = random.random() < 0.05
    dmg = max(1, (mob["atk"] * (1 + p['tt'])) - (p["def"] // 2))
    p["hp"] -= int(dmg)
    xp = int(mob["xp"] * p['multipliers']['xp'])
    coin = int(mob["coin"] * p['multipliers']['coin'] * (5 if is_shiny else 1))
    p["xp"] += xp; p["coins"] += coin
    result_text = f"You encountered a **{mob['name']}**!\n\n💥 **-{int(dmg)} HP**\n💰 **+{coin} Coins**\n✨ **+{xp} XP**"
    if check_level_up(p): result_text += "\n\n🆙 **LEVEL UP!**"
    embed = discord.Embed(title=f"{'✨ SHINY ' if is_shiny else ''}{mob['emoji']} Hunt Result", description=result_text, color=discord.Color.green())
    save_data(players)
    await msg.edit(content=None, embed=embed)

@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def chop(ctx):
    msg = await animate_action(ctx, "chop")
    p = get_player(ctx.author.id)
    
    # Select wood type based on weight
    wood_data = random.choices(WOOD_DROPS, weights=[w['weight'] for w in WOOD_DROPS], k=1)[0]
    
    amt = random.randint(1, 3)
    p['inventory'][wood_data['name']] = p['inventory'].get(wood_data['name'], 0) + amt
    p['xp'] += wood_data['xp']
    check_level_up(p)
    
    save_data(players)
    
    color = discord.Color.brown()
    if wood_data['rarity'] == "Rare": color = discord.Color.purple()
    if wood_data['rarity'] == "LEGENDARY": color = discord.Color.gold()

    embed = discord.Embed(
        description=f"🪓 **{wood_data['rarity']} Drop!**\nYou found **{amt}x {wood_data['emoji']} {wood_data['name'].title()}**!\n(Value: {wood_data['price']} coins each)",
        color=color
    )
    await msg.edit(content=None, embed=embed)

@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def mine(ctx):
    p = get_player(ctx.author.id)
    if p['area'] < 5: return await ctx.send("🔒 Unlock Area 5 first.")
    msg = await animate_action(ctx, "mine")
    res = random.choices(["stone", "iron", "gold", "diamond"], weights=[60, 25, 10, 5])[0]
    p['inventory'][res] = p['inventory'].get(res, 0) + 1
    save_data(players)
    embed = discord.Embed(description=f"⛏️ **Clink!** You found **1 {res.title()}**!", color=discord.Color.dark_grey())
    await msg.edit(content=None, embed=embed)

@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def fish(ctx):
    msg = await animate_action(ctx, "fish")
    p = get_player(ctx.author.id)
    
    # Select fish type based on weight
    fish_data = random.choices(FISH_DROPS, weights=[w['weight'] for w in FISH_DROPS], k=1)[0]
    
    p['inventory'][fish_data['name']] = p['inventory'].get(fish_data['name'], 0) + 1
    p['xp'] += fish_data['xp']
    check_level_up(p)
    
    save_data(players)
    
    color = discord.Color.blue()
    if fish_data['rarity'] == "Rare": color = discord.Color.purple()
    if fish_data['rarity'] == "LEGENDARY": color = discord.Color.gold()

    embed = discord.Embed(
        description=f"🎣 **{fish_data['rarity']} Catch!**\nYou caught a **{fish_data['emoji']} {fish_data['name'].title()}**!\n(Value: {fish_data['price']} coins)",
        color=color
    )
    await msg.edit(content=None, embed=embed)

@bot.command()
async def farm(ctx):
    p = get_player(ctx.author.id)
    if p['area'] < 4: return await ctx.send("🔒 Unlock Area 4.")
    msg = await animate_action(ctx, "farm")
    p['inventory']['carrot'] = p['inventory'].get('carrot', 0) + 3
    save_data(players)
    embed = discord.Embed(description="🥕 **Harvest!** You pulled up **3 Carrots**.", color=discord.Color.orange())
    await msg.edit(content=None, embed=embed)

@bot.command()
async def cook(ctx):
    p = get_player(ctx.author.id)
    if p['inventory'].get('fish', 0) > 0:
        msg = await animate_action(ctx, "cook")
        p['inventory']['fish'] -= 1
        p['inventory']['cooked fish'] = p['inventory'].get('cooked fish', 0) + 1
        save_data(players)
        embed = discord.Embed(description="🍳 **Sizzle!** You cooked a **Fish**.", color=discord.Color.gold())
        await msg.edit(content=None, embed=embed)
    else: 
        await ctx.send("❌ You need a basic raw Fish.")

# --- 7. OTHER COMMANDS (No Animation) ---

@bot.command()
async def dungeon(ctx):
    p = get_player(ctx.author.id)
    if p['area'] > 10: return await ctx.send("🌌 Use `i time travel`.")
    boss = BOSSES[p['area']]
    if p['level'] < boss['req_lvl']: return await ctx.send(f"🔒 Need Level {boss['req_lvl']}.")
    if p['inventory'].get('dungeon key', 0) < 1: return await ctx.send("❌ Need a key.")
    
    p['inventory']['dungeon key'] -= 1
    dmg = max(10, (boss['atk']*(1+p['tt'])) - (p['def']//2))
    p['hp'] -= int(dmg)
    
    if p['hp'] > 0:
        p['area'] += 1; p['xp'] += boss['xp']; p['coins'] += boss['coin']
        await ctx.send(f"🏆 **Defeated {boss['name']}!** Area {p['area']} unlocked!")
    else:
        p['hp'] = 0; await ctx.send(f"💀 Defeated by {boss['name']}.")
    save_data(players)

@bot.command()
async def craft(ctx, *, item: str):
    p = get_player(ctx.author.id); item = item.lower()
    if item not in RECIPES: return await ctx.send("❌ Not found.")
    r = RECIPES[item]; curr = p['sword'] if r['type'] == 'sword' else p['armor']
    if curr != r['req']: return await ctx.send(f"❌ Need {r['req']}.")
    for m, a in r['cost'].items():
        if p['inventory'].get(m, 0) < a: return await ctx.send(f"❌ Need {a} {m}.")
    
    msg = await animate_action(ctx, "craft")
    for m, a in r['cost'].items(): p['inventory'][m] -= a
    if r['type'] == 'sword': p['sword'] = item.title(); p['atk'] = 5 + r['stat']
    else: p['armor'] = item.title(); p['def'] = r['stat']
    save_data(players)
    embed = discord.Embed(description=f"✅ **Success!** You crafted **{item.title()}**!", color=discord.Color.green())
    await msg.edit(content=None, embed=embed)

@bot.command()
async def shop(ctx):
    embed = discord.Embed(title="🛒 Shop", color=discord.Color.gold())
    embed.description = "🧪 Potion: 250\n🗝️ Key: 1500\n🥚 Mystery Egg: 5000\n📦 Wooden Crate: 1000"
    await ctx.send(embed=embed)

@bot.command()
async def buy(ctx, *, item: str):
    p = get_player(ctx.author.id); item = item.lower()
    if "potion" in item and p['coins'] >= 250: p['coins'] -= 250; p['inventory']['life potion'] = p['inventory'].get('life potion', 0) + 1
    elif "key" in item and p['coins'] >= 1500: p['coins'] -= 1500; p['inventory']['dungeon key'] = p['inventory'].get('dungeon key', 0) + 1
    elif "egg" in item and p['coins'] >= 5000: p['coins'] -= 5000; p['inventory']['mystery egg'] = p['inventory'].get('mystery egg', 0) + 1
    elif "crate" in item and p['coins'] >= 1000: p['coins'] -= 1000; p['inventory']['wooden crate'] = p['inventory'].get('wooden crate', 0) + 1
    else: return await ctx.send("❌ Not enough coins or item not found.")
    save_data(players); await ctx.send(f"✅ Bought {item}.")

@bot.command()
async def hatch(ctx):
    p = get_player(ctx.author.id)
    if p['inventory'].get('mystery egg', 0) < 1: return await ctx.send("❌ No egg.")
    msg = await animate_action(ctx, "hatch")
    p['inventory']['mystery egg'] -= 1
    pet = random.choice(["Slime", "Wolf", "Dragon"])
    p['pet'] = pet
    p['max_hp'] += PET_TYPES[pet]['bonus_hp']; p['atk'] += PET_TYPES[pet]['bonus_atk']
    save_data(players)
    embed = discord.Embed(description=f"🎉 You hatched a **{pet}**!", color=discord.Color.purple())
    await msg.edit(content=None, embed=embed)

@bot.command()
async def unbox(ctx):
    p = get_player(ctx.author.id)
    if p['inventory'].get('wooden crate', 0) < 1: return await ctx.send("❌ No crate.")
    msg = await animate_action(ctx, "unbox")
    p['inventory']['wooden crate'] -= 1
    loot = random.choice(["log", "stone", "iron"]); amt = random.randint(5, 15)
    p['inventory'][loot] = p['inventory'].get(loot, 0) + amt
    save_data(players)
    embed = discord.Embed(description=f"📦 You found **{amt}x {loot.title()}**!", color=discord.Color.orange())
    await msg.edit(content=None, embed=embed)

@bot.command()
async def heal(ctx):
    p = get_player(ctx.author.id)
    if p['inventory'].get('life potion', 0) > 0:
        p['inventory']['life potion'] -= 1; p['hp'] = p['max_hp']
        save_data(players); await ctx.send("🧪 Fully healed.")
    else: await ctx.send("❌ No potions.")

@bot.command()
async def sell(ctx, item: str, amount: int = 1):
    p = get_player(ctx.author.id); item = item.lower()
    if item in SELL_PRICES and p['inventory'].get(item, 0) >= amount:
        val = SELL_PRICES[item] * amount; p['inventory'][item] -= amount; p['coins'] += val
        save_data(players); await ctx.send(f"💰 Sold for {val}.")
    else: await ctx.send("❌ You don't have enough.")

@bot.command(name="time travel", aliases=["tt"])
async def time_travel(ctx):
    p = get_player(ctx.author.id)
    if p['level'] < 50 or p['area'] < 10: 
        return await ctx.send("❌ You must be **Level 50** and in **Area 10** to Time Travel!")
    p['tt'] += 1
    p['level'] = 1; p['xp'] = 0; p['area'] = 1; p['hp'] = 100; p['max_hp'] = 100
    p['atk'] = 5; p['def'] = 0; p['sword'] = "Fist"; p['armor'] = "Cloth"
    p['coins'] = 0; p['capsules'] += 1
    p['inventory'] = {"life potion": 0, "dungeon key": 0}
    save_data(players)
    await ctx.send("🌀 **TIME TRAVEL!** You reset your progress for permanent stat boosts!")

@bot.command()
async def give(ctx, target: discord.Member, amount: int, *, item_name: str):
    if ctx.author.id != ADMIN_IDS: return # Security Check
    p = get_player(target.id, target.name)
    item_name = item_name.lower()
    if item_name == "coins":
        p['coins'] += amount
        msg = f"💰 Admin gave **{amount:,} Coins** to {target.mention}!"
    elif item_name == "xp":
        p['xp'] += amount
        check_level_up(p)
        msg = f"✨ Admin gave **{amount:,} XP** to {target.mention}!"
    elif item_name in RECIPES:
        data = RECIPES[item_name]
        if data['type'] == 'sword':
            p['sword'] = item_name.title(); p['atk'] = 5 + data['stat']
            msg = f"⚔️ **Equipped {item_name.title()}** to {target.mention}! (ATK set to {p['atk']})"
        elif data['type'] == 'armor':
            p['armor'] = item_name.title(); p['def'] = data['stat']
            msg = f"🛡️ **Equipped {item_name.title()}** to {target.mention}! (DEF set to {p['def']})"
    else:
        p['inventory'][item_name] = p['inventory'].get(item_name, 0) + amount
        msg = f"📦 Admin gave **{amount}x {item_name.title()}** to {target.mention}!"
    save_data(players)
    await ctx.send(msg)

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandOnCooldown): await ctx.send(f"⏳ {error.retry_after:.1f}s")

bot.run(TOKEN)