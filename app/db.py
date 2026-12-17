import psycopg
from pgvector.psycopg import register_vector

from .config import DATABASE_URL


def get_conn() -> psycopg.Connection:
    conn = psycopg.connect(DATABASE_URL)
    register_vector(conn)  # lets us pass numpy arrays straight into vector columns
    return conn