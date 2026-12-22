import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
from ecobreeze.database import (
    init_db,
    get_balance,
    add_tokens,
    transfer_tokens,
    get_cooldown_remaining,
    try_start_cooldown
)

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("COMMAND_PREFIX", "!")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents)

@bot.event
async def on_ready():
    await init_db()
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands.")
    except Exception as exc:
        print(f"Slash-command sync failed: {exc}")
    print(f"EcoBreeze is online as {bot.user}")

@bot.command()
async def balance(ctx, member: discord.Member = None):
    member = member or ctx.author
    amount = await get_balance(ctx.guild.id, member.id)
    await ctx.send(f"🍃 **{member.display_name}** has **{amount:,} Tokens**.")

@bot.tree.command(name="balance", description="Check your Token balance")
async def slash_balance(interaction: discord.Interaction):
    amount = await get_balance(interaction.guild_id, interaction.user.id)
    await interaction.response.send_message(
        f"🍃 You have **{amount:,} Tokens**.", ephemeral=True
    )

@bot.command()
async def daily(ctx):
    remaining = await try_start_cooldown(
        ctx.guild.id,
        ctx.author.id,
        "daily",
        86400
    )

    if remaining > 0:
        hours, remainder = divmod(remaining, 3600)
        minutes = remainder // 60
        return await ctx.send(
            f"⏳ You can claim your daily reward again in "
            f"**{hours}h {minutes}m**."
        )

    await add_tokens(ctx.guild.id, ctx.author.id, 100)
    await ctx.send("🎁 You received **100 Tokens**!")


@bot.command()
@commands.has_permissions(administrator=True)
async def admin_give(ctx, member: discord.Member, amount: int):
    if amount <= 0:
        return await ctx.send("Amount must be greater than zero.")
    await add_tokens(ctx.guild.id, member.id, amount)
    await ctx.send(f"Added **{amount:,} Tokens** to {member.mention}.")

@bot.tree.command(name="daily", description="Claim 100 starter Tokens")
async def slash_daily(interaction: discord.Interaction):
    await add_tokens(interaction.guild_id, interaction.user.id, 100)
    await interaction.response.send_message(
        "🎁 You received **100 Tokens**! (Starter version: no daily cooldown yet.)",
        ephemeral=True
    )

@bot.tree.command(
    name="cooldowns",
    description="Check your remaining cooldowns"
)
async def slash_cooldowns(interaction: discord.Interaction):

    actions = {
        "daily": "🎁 Daily Reward"
    }

    lines = []

    for action, label in actions.items():
        remaining = await get_cooldown_remaining(
            interaction.guild_id,
            interaction.user.id,
            action
        )

        if remaining > 0:
            hours, remainder = divmod(remaining, 3600)
            minutes, seconds = divmod(remainder, 60)

            if hours > 0:
                time_left = f"{hours}h {minutes}m"
            elif minutes > 0:
                time_left = f"{minutes}m {seconds}s"
            else:
                time_left = f"{seconds}s"

            lines.append(f"{label}: ⏳ {time_left}")
        else:
            lines.append(f"{label}: ✅ Ready")

    embed = discord.Embed(
        title="⏰ Your Cooldowns",
        description="\n".join(lines),
        color=discord.Color.green()
    )

    embed.set_footer(text="EcoBreeze • Cooldown Tracker")

    await interaction.response.send_message(
        embed=embed,
        ephemeral=True
    )

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("You need administrator permission to use that command.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Please check the command arguments.")
    elif isinstance(error, commands.CommandNotFound):
        return
    else:
        print(f"Command error: {error}")
        await ctx.send("Something went wrong. Please try again later.")

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing. Add it to your .env file.")
bot.run(TOKEN)
