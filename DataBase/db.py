import aiosqlite

class DataBase:
    DB_NAME = "TelegramBot.db"

    async def init_db(self):
        async with aiosqlite.connect(self.DB_NAME) as db:
            await db.execute("""
                            CREATE TABLE IF NOT EXISTS users (
                                            id INTEGER PRIMARY KEY,
                                            tg_id INTEGER,
                                            full_name TEXT,
                                            registered_at TIMESTAMP
                                            )
                            """)

            await db.execute("""
                            CREATE TABLE IF NOT EXISTS tasks (
                                            id INTEGER PRIMARY KEY,
                                            tg_id INTEGER,
                                            local_id INTEGER,
                                            title TEXT,
                                            description TEXT,
                                            priority INTEGER
                                            )
                            """)

            await db.execute("""
                            CREATE TABLE IF NOT EXISTS deadlines (
                                            id INTEGER PRIMARY KEY,
                                            tg_id INTEGER,
                                            local_id INTEGER,
                                            title TEXT,
                                            description TEXT,
                                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                                            due_date TIMESTAMP,
                                            is_missed INTEGER DEFAULT 0
                                            )
                            """)

            await db.execute("""
                            CREATE TABLE IF NOT EXISTS expenses (
                                            id INTEGER PRIMARY KEY,
                                            tg_id INTEGER,
                                            local_id INTEGER,
                                            title TEXT,
                                            max_limit INTEGER,
                                            balance INTEGER
                                            )
                            """)

            await db.execute("""
                            CREATE TABLE IF NOT EXISTS statistics (
                                            id INTEGER PRIMARY KEY, 
                                            tg_id INTEGER,
                                            number_of_tasks INTEGER DEFAULT 0,
                                            number_of_completed_tasks INTEGER DEFAULT 0,
                                            number_of_deadlines INTEGER DEFAULT 0,
                                            number_of_deadlines_completed INTEGER DEFAULT 0,
                                            number_of_missed_deadlines INTEGER DEFAULT 0,
                                            number_of_exceeded_expenses INTEGER DEFAULT 0
                                            )
                            """)
            
            await db.commit()

    async def user_is_not_reg(self, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("SELECT tg_id FROM users WHERE tg_id = ?", (tg_id,))
            result = await cursor.fetchone()

            if result: return False
            return True

    async def get_next_local_id(self, tg_id, table):
            async with aiosqlite.connect(self.DB_NAME) as db:
                cursor = await db.execute(f"SELECT MAX(local_id) FROM {table} WHERE tg_id = ?", (tg_id,))
    
                result = await cursor.fetchone()
                return (result[0] or 0) + 1

    async def add_user(self, tg_id, full_name, registered_at):
        async with aiosqlite.connect(self.DB_NAME) as db:
            await db.execute("INSERT INTO users (tg_id, full_name, registered_at) VALUES(?, ?, ?)", (tg_id, full_name, registered_at))
            await db.execute("INSERT INTO statistics (tg_id) VALUES(?)", (tg_id,))
            await db.commit()

    async def add_task(self, tg_id, title, desc, priority):
        async with aiosqlite.connect(self.DB_NAME) as db:
            next_local_id = await self.get_next_local_id(tg_id, "tasks")
            await db.execute("INSERT INTO tasks (tg_id, local_id, title, description, priority) VALUES (?, ?, ?, ?, ?)", (tg_id, next_local_id, title, desc, priority))
            await db.commit()

    async def add_deadline(self, tg_id, title, desc, due_date):
        async with aiosqlite.connect(self.DB_NAME) as db:
            next_local_id = await self.get_next_local_id(tg_id, "deadlines")
            await db.execute("INSERT INTO deadlines (tg_id, local_id, title, description, due_date) VALUES (?, ?, ?, ?, ?)", (tg_id, next_local_id, title, desc, due_date))
            await db.commit()

    async def add_expenses(self, tg_id, title, limit, balance):
        async with aiosqlite.connect(self.DB_NAME) as db:
            next_local_id = await self.get_next_local_id(tg_id, "expenses")
            await db.execute("INSERT INTO expenses (tg_id, local_id, title, max_limit, balance) VALUES (?, ?, ?, ?, ?)", (tg_id, next_local_id, title, limit, balance))
            await db.commit()

    async def remove_task(self, local_id, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("DELETE FROM tasks WHERE tg_id = ? AND local_id = ?", (tg_id, local_id))

            await db.commit()
            return cursor.rowcount > 0

    async def remove_deadline(self, local_id, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            is_missed = await self.get_status_is_missed_deadlines(local_id, tg_id)

            cursor = await db.execute("DELETE FROM deadlines WHERE tg_id = ? AND local_id = ?", (tg_id, local_id))

            await db.commit()
            return cursor.rowcount > 0, is_missed

    async def remove_expenses(self, local_id, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("DELETE FROM expenses WHERE tg_id = ? AND local_id = ?", (tg_id, local_id))

            await db.commit()
            return cursor.rowcount > 0

    async def get_tasks(self, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("SELECT local_id, title, description, priority FROM tasks WHERE tg_id = ? ORDER BY priority, local_id", (tg_id,))
            tasks = await cursor.fetchall()

            return tasks

    async def get_deadlines(self, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("SELECT local_id, title, description, created_at, due_date FROM deadlines WHERE tg_id = ? ORDER BY due_date ASC", (tg_id,))
            deadlines = await cursor.fetchall()

            return deadlines

    async def get_all_info_from_expenses(self, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("SELECT local_id, title, max_limit, balance FROM expenses WHERE tg_id = ?", (tg_id,))
            info = await cursor.fetchall()

            return info

    async def get_one_info_from_expenses(self, local_id, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("SELECT title, max_limit, balance FROM expenses WHERE tg_id = ? AND local_id = ?", (tg_id, local_id))
            info = await cursor.fetchone()

            return info

    async def get_status_is_missed_deadlines(self, local_id, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("SELECT is_missed FROM deadlines WHERE tg_id = ? AND local_id = ?", (tg_id, local_id))
            result = await cursor.fetchone()

            return result[0] if result else None

    async def get_users(self):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("SELECT * FROM users")
            users = await cursor.fetchall()

            print("Пользователи в базе:\n")
            for id, tg_id, full_name, registered_at in users:
                print(f"ID: {id} | TG_ID: {tg_id} | FULL_NAME: {full_name} | REG_AT: {registered_at}")

    async def get_statistics(self, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            cursor = await db.execute("SELECT number_of_tasks, number_of_completed_tasks, number_of_deadlines, number_of_deadlines_completed, number_of_missed_deadlines, number_of_exceeded_expenses FROM statistics WHERE tg_id = ?", (tg_id,))
            info = await cursor.fetchone()

            return info

    async def update_balance_for_expenses(self, local_id, attb, tg_id):
            async with aiosqlite.connect(self.DB_NAME) as db:
                cursor = await db.execute("SELECT balance, max_limit FROM expenses WHERE tg_id = ? AND local_id = ?", (tg_id, local_id))
                balance, limit = await cursor.fetchone()

                new_balance = balance + attb

                if new_balance > limit:
                    await self.update_data_statistics("number_of_exceeded_expenses", tg_id)

                await db.execute("UPDATE expenses SET balance = ? WHERE tg_id = ? AND local_id = ?", (new_balance, tg_id, local_id))
                await db.commit()

    async def update_data_statistics(self, type_data, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            await db.execute(f"UPDATE statistics SET {type_data} = {type_data} + 1 WHERE tg_id = ?", (tg_id,))
            await db.commit()

    async def update_status_missed_from_deadlines(self, local_id, tg_id):
        async with aiosqlite.connect(self.DB_NAME) as db:
            await db.execute("UPDATE deadlines SET is_missed = 1 WHERE tg_id = ? AND local_id = ?", (tg_id, local_id))
            await db.commit()

    async def clear_db(self):
        async with aiosqlite.connect(self.DB_NAME) as db:
            await db.execute("DELETE FROM users")
            await db.execute("DELETE FROM tasks")
            await db.execute("DELETE FROM deadlines")
            await db.execute("DELETE FROM expenses")
            await db.execute("DELETE FROM statistics")
            await db.commit()