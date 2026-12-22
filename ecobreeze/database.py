
import os
import time
import aiosqlite

DB_PATH = os.getenv("DATABASE_PATH", "ecobreeze.db")


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS accounts (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                tokens INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (guild_id, user_id)
            )
        """)

        await db.execute("""
            CREATE TABLE IF NOT EXISTS cooldowns (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                expires_at REAL NOT NULL,
                PRIMARY KEY (guild_id, user_id, action)
            )
        """)

        await db.commit()


async def get_balance(guild_id: int, user_id: int) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT tokens FROM accounts WHERE guild_id=? AND user_id=?",
            (guild_id, user_id)
        )
        row = await cursor.fetchone()
        return row[0] if row else 0


async def add_tokens(guild_id: int, user_id: int, amount: int):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO accounts (guild_id, user_id, tokens)
            VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id)
            DO UPDATE SET tokens = tokens + excluded.tokens
        """, (guild_id, user_id, amount))
        await db.commit()


async def transfer_tokens(
    guild_id: int,
    sender_id: int,
    receiver_id: int,
    amount: int
):
    if amount <= 0:
        raise ValueError("Amount must be positive.")

    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("BEGIN")

        sender = await (await db.execute(
            "SELECT tokens FROM accounts WHERE guild_id=? AND user_id=?",
            (guild_id, sender_id)
        )).fetchone()

        if not sender or sender[0] < amount:
            await db.rollback()
            raise ValueError("Insufficient balance.")

        await db.execute(
            "UPDATE accounts SET tokens=tokens-? WHERE guild_id=? AND user_id=?",
            (amount, guild_id, sender_id)
        )

        await db.execute("""
            INSERT INTO accounts (guild_id, user_id, tokens)
            VALUES (?, ?, ?)
            ON CONFLICT(guild_id, user_id)
            DO UPDATE SET tokens=tokens+excluded.tokens
        """, (guild_id, receiver_id, amount))

        await db.commit()


async def get_cooldown_remaining(
    guild_id: int,
    user_id: int,
    action: str
) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            SELECT expires_at FROM cooldowns
            WHERE guild_id=? AND user_id=? AND action=?
        """, (guild_id, user_id, action))

        row = await cursor.fetchone()

        if not row:
            return 0

        return max(0, int(row[0] - time.time()))


async def try_start_cooldown(
    guild_id: int,
    user_id: int,
    action: str,
    duration: int
) -> int:
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("BEGIN IMMEDIATE")

        cursor = await db.execute("""
            SELECT expires_at FROM cooldowns
            WHERE guild_id=? AND user_id=? AND action=?
        """, (guild_id, user_id, action))

        row = await cursor.fetchone()
        now = time.time()

        if row and row[0] > now:
            await db.rollback()
            return int(row[0] - now)

        await db.execute("""
            INSERT INTO cooldowns
                (guild_id, user_id, action, expires_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(guild_id, user_id, action)
            DO UPDATE SET expires_at=excluded.expires_at
        """, (guild_id, user_id, action, now + duration))

        await db.commit()
        return 0
