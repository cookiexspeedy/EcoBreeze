# EcoBreeze — starter project

EcoBreeze is a Discord economy bot starter built with Python and `discord.py`.

## Current starter features
- Prefix commands (`!`) and slash commands for balance and daily Tokens
- Administrator-only `!admin_give @member amount`
- Separate Token balances for each Discord server (guild)
- SQLite database

## Not included yet
This is only the foundation. Chat rewards, cooldowns, role shop, trading, robbery,
pets, collectibles, quests, PvP, minigames, full dashboards, owner controls,
audit logs, backups, and production security still need to be built.

## Run locally
1. Install Python 3.11 or newer.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env`.
4. Put your bot token in `.env` as `DISCORD_TOKEN`.
5. Run: `python bot.py`

Never share your bot token or commit `.env` to GitHub.

## Discord setup
Enable Message Content Intent in the Discord Developer Portal for prefix commands.
Invite with the `bot` and `applications.commands` scopes and only the permissions
the bot needs. Do not grant Administrator unless a future feature genuinely needs it.
