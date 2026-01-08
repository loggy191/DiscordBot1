
import discord
from discord.ext import commands
from discord import app_commands
import json, time, math

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

XP_COOLDOWN = 60
XP_PER_MSG = 15

def load():
    try:
        with open("levels.json","r") as f:
            return json.load(f)
    except:
        return {}

def save(data):
    with open("levels.json","w") as f:
        json.dump(data,f,indent=4)

data = load()

def calc_level(xp):
    return int(math.sqrt(xp / 100))

@bot.event
async def on_message(msg):
    if msg.author.bot:
        return

    uid = str(msg.author.id)
    now = int(time.time())

    if uid not in data:
        data[uid] = {"xp":0,"level":0,"last":0}

    if now - data[uid]["last"] >= XP_COOLDOWN:
        data[uid]["xp"] += XP_PER_MSG
        data[uid]["last"] = now

        lvl = calc_level(data[uid]["xp"])
        if lvl > data[uid]["level"]:
            data[uid]["level"] = lvl
            await msg.channel.send(
                f"{msg.author.mention} Level Up -> {lvl}"
            )
        save(data)

    await bot.process_commands(msg)

@bot.tree.command(name="level")
async def level(interaction: discord.Interaction, user: discord.Member = None):
    user = user or interaction.user
    u = data.get(str(user.id))
    if not u:
        await interaction.response.send_message("No data")
        return
    await interaction.response.send_message(
        f"{user.name} | Level: {u['level']} | XP: {u['xp']}"
    )

@bot.tree.command(name="ban")
@app_commands.checks.has_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str="No reason"):
    await member.ban(reason=reason)
    await interaction.response.send_message(f"{member} banned")

class TicketView(discord.ui.View):
    @discord.ui.button(label="Create Ticket", style=discord.ButtonStyle.green)
    async def create(self, interaction: discord.Interaction, button: discord.ui.Button):
        guild = interaction.guild
        category = discord.utils.get(guild.categories, name="Tickets")
        if not category:
            category = await guild.create_category("Tickets")

        channel = await guild.create_text_channel(
            f"ticket-{interaction.user.name}",
            category=category,
            overwrites={
                guild.default_role: discord.PermissionOverwrite(read_messages=False),
                interaction.user: discord.PermissionOverwrite(read_messages=True)
            }
        )
        await channel.send(f"{interaction.user.mention} ticket created")
        await interaction.response.send_message("Ticket opened", ephemeral=True)

@bot.tree.command(name="ticketsetup")
@app_commands.checks.has_permissions(administrator=True)
async def ticketsetup(interaction: discord.Interaction):
    await interaction.channel.send(
        "Support Ticket",
        view=TicketView()
    )
    await interaction.response.send_message("Ticket system ready", ephemeral=True)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print("Bot online")

bot.run("YOUR_BOT_TOKEN")
