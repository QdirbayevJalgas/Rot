import sqlite3
import logging
from datetime import datetime

class Database:
    def __init__(self, path_to_db="data/main.db"):
        self.path_to_db = path_to_db
        self.create_tables()

    @property
    def connection(self):
        return sqlite3.connect(self.path_to_db)

    def execute(self, sql: str, parameters: tuple = None, fetchone=False, fetchall=False, commit=False):
        if not parameters:
            parameters = tuple()
        connection = self.connection
        cursor = connection.cursor()
        data = None
        try:
            logging.info(f"Executing SQL: {sql} with parameters: {parameters}")
            cursor.execute(sql, parameters)
            if commit:
                connection.commit()
            if fetchone:
                data = cursor.fetchone()
            if fetchall:
                data = cursor.fetchall()
            return data
        except sqlite3.Error as e:
            logging.error(f"Database error: {e}")
            raise
        finally:
            connection.close()

    def create_tables(self):
        # Admins
        self.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            user_id BIGINT PRIMARY KEY,
            full_name TEXT NOT NULL,
            username TEXT,
            added_by BIGINT,
            added_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """, commit=True)

        # Users
        self.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id BIGINT PRIMARY KEY,
            full_name TEXT NOT NULL,
            username TEXT,
            joined_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """, commit=True)

        # Groups
        self._create_or_update_table("groups")

        # Channels
        self._create_or_update_table("channels")

    def _create_or_update_table(self, table_name: str):
        check_sql = f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}';"
        existing_table = self.execute(check_sql, fetchone=True)

        if existing_table:
            try:
                self.execute(f"SELECT member_count FROM {table_name} LIMIT 1;", fetchone=True)
            except sqlite3.OperationalError:
                alter_sql = f"ALTER TABLE {table_name} ADD COLUMN member_count INTEGER DEFAULT 0;"
                self.execute(alter_sql, commit=True)
                logging.info(f"Added member_count column to {table_name} table")
        else:
            create_sql = f"""
            CREATE TABLE {table_name} (
                chat_id BIGINT PRIMARY KEY,
                title TEXT NOT NULL,
                member_count INTEGER DEFAULT 0,
                join_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """
            self.execute(create_sql, commit=True)
            logging.info(f"Created {table_name} table")

    # --- Group methods ---
    def add_group(self, chat_id: int, title: str, member_count: int = 0):
        return self._add_chat("groups", chat_id, title, member_count)

    def check_group(self, chat_id: int):
        return self._check_chat("groups", chat_id)

    def update_group_member_count(self, chat_id: int, member_count: int):
        self._update_member_count("groups", chat_id, member_count)

    def get_all_groups(self):
        return self._get_all_chats("groups")

    def remove_group(self, chat_id: int):
        self._remove_chat("groups", chat_id)

    # --- Channel methods ---
    def add_channel(self, chat_id: int, title: str, member_count: int = 0):
        sql = """
        INSERT OR REPLACE INTO channels (chat_id, title, member_count)
        VALUES (?, ?, ?)
        """
        self.execute(sql, parameters=(chat_id, title, member_count), commit=True)

    def check_channel(self, chat_id: int):
        sql = "SELECT chat_id FROM channels WHERE chat_id = ?"
        result = self.execute(sql, parameters=(chat_id,), fetchone=True)
        return bool(result)

    def get_all_channels(self):
        sql = "SELECT chat_id, title, member_count FROM channels"
        return self.execute(sql, fetchall=True)


    def update_channel_member_count(self, chat_id: int, member_count: int):
        self._update_member_count("channels", chat_id, member_count)

    def remove_channel(self, chat_id: int):
        self._remove_chat("channels", chat_id)

    # --- Shared chat methods for groups/channels ---
    def _add_chat(self, table: str, chat_id: int, title: str, member_count: int = 0):
        try:
            sql = f"""
            INSERT OR REPLACE INTO {table} (chat_id, title, member_count) 
            VALUES (?, ?, ?)
            """
            self.execute(sql, parameters=(chat_id, title, member_count), commit=True)
            logging.info(f"Added/Updated {table[:-1]}: {title} (ID: {chat_id}, Members: {member_count})")
            return True
        except Exception as e:
            logging.error(f"Error in add_{table[:-1]}: {e}")
            raise

    def _check_chat(self, table: str, chat_id: int):
        sql = f"SELECT chat_id FROM {table} WHERE chat_id = ?"
        result = self.execute(sql, parameters=(chat_id,), fetchone=True)
        return bool(result)

    def _update_member_count(self, table: str, chat_id: int, member_count: int):
        sql = f"UPDATE {table} SET member_count = ? WHERE chat_id = ?"
        self.execute(sql, parameters=(member_count, chat_id), commit=True)

    def _get_all_chats(self, table: str):
        try:
            sql = f"SELECT chat_id, title, member_count FROM {table}"
            result = self.execute(sql, fetchall=True)
            logging.info(f"Retrieved {len(result) if result else 0} {table} from database")
            return result
        except Exception as e:
            logging.error(f"Error in get_all_{table}: {e}")
            return []

    def _remove_chat(self, table: str, chat_id: int):
        sql = f"DELETE FROM {table} WHERE chat_id = ?"
        self.execute(sql, parameters=(chat_id,), commit=True)

    # --- User methods ---
    def add_user(self, user_id: int, full_name: str, username: str = None):
        try:
            check_sql = "SELECT user_id FROM users WHERE user_id = ?"
            existing_user = self.execute(check_sql, parameters=(user_id,), fetchone=True)

            if existing_user:
                sql = """
                UPDATE users 
                SET full_name = ?, username = ? 
                WHERE user_id = ?
                """
                self.execute(sql, parameters=(full_name, username, user_id), commit=True)
                logging.info(f"Updated existing user: {full_name} (ID: {user_id})")
            else:
                sql = """
                INSERT INTO users (user_id, full_name, username) 
                VALUES (?, ?, ?)
                """
                self.execute(sql, parameters=(user_id, full_name, username), commit=True)
                logging.info(f"Added new user: {full_name} (ID: {user_id})")
            return True
        except Exception as e:
            logging.error(f"Error in add_user: {e}")
            raise

    def get_all_users(self):
        try:
            sql = """
            SELECT user_id, full_name, username, joined_date 
            FROM users 
            ORDER BY joined_date DESC
            """
            result = self.execute(sql, fetchall=True)
            logging.info(f"Retrieved {len(result) if result else 0} users from database")
            return result
        except Exception as e:
            logging.error(f"Error in get_all_users: {e}")
            raise

    # --- Admin methods ---
    def add_admin(self, user_id: int, full_name: str, username: str = None, added_by: int = None):
        sql = """
        INSERT OR REPLACE INTO admins (user_id, full_name, username, added_by)
        VALUES (?, ?, ?, ?)
        """
        self.execute(sql, parameters=(user_id, full_name, username, added_by), commit=True)

    def remove_admin(self, user_id: int):
        sql = "DELETE FROM admins WHERE user_id = ?"
        self.execute(sql, parameters=(user_id,), commit=True)

    def get_all_admins(self):
        sql = "SELECT user_id, full_name, username, added_by, added_date FROM admins"
        return self.execute(sql, fetchall=True)

    def is_admin(self, user_id: int):
        sql = "SELECT user_id FROM admins WHERE user_id = ?"
        result = self.execute(sql, parameters=(user_id,), fetchone=True)
        return bool(result)
