import os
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


async def transfer_tokens(guild_id: int, sender_id: int, receiver_id: int, amount: int):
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
