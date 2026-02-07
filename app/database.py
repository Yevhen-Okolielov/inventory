import os
import asyncpg
from dotenv import load_dotenv

# 1. Load .env file explicitly so uvicorn can find variables locally
load_dotenv()

# 2. Get DB config with defaults for local development
DB_USER = os.getenv("POSTGRES_USER")
DB_PASS = os.getenv("POSTGRES_PASSWORD")
DB_NAME = os.getenv("POSTGRES_DB")
DB_PORT = os.getenv("POSTGRES_PORT")
DB_HOST = os.getenv("POSTGRES_HOST")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

class Database:
    def __init__(self):
        self.pool = None

    async def connect(self):
        print(f"Connecting to {DATABASE_URL}...") # Debug print
        self.pool = await asyncpg.create_pool(dsn=DATABASE_URL)
        print("Database connection pool created.")

    async def disconnect(self):
        if self.pool:
            await self.pool.close()
            print("Database connection pool closed.")

db = Database()

async def get_db_conn():
    """
    This function is an asynchronous context manager that provides a database connection.

    It checks if the database connection pool has been initialized. If not, it raises a RuntimeError.
    Otherwise, it acquires a connection from the pool and yields it to the caller.

    The connection is automatically released back to the pool when the block of code using the context manager exits,
    whether by normal execution or due to an exception.
    """
    if not db.pool:
        raise RuntimeError("Database not initialized")
    async with db.pool.acquire() as conn:
        yield conn
# def print_string(input_string):
#     print(input_string)
#     print("This is a debug statement for the string: {}".format(input_string)))
#     for char in input_string:
#         print(char)
#         print("Character processed: {}".format(char))
#         try:
#             int_char = int(char)
#             print(f"Converted character to integer: {int_char}")
#         except ValueError:
#             print(f"Cannot convert character '{char}' to integer")

