import duckdb

from app.config import DATA_PATH, DB_PATH
from app.core.ingestion import load_tickets


def initialize_database():

    df = load_tickets(DATA_PATH)

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with duckdb.connect(str(DB_PATH)) as conn:

        conn.register("ticket_dataframe", df)

        conn.execute("""
            CREATE OR REPLACE TABLE tickets AS
            SELECT * FROM ticket_dataframe
        """)

    return len(df)


def execute_query(sql: str, params=None):

    with duckdb.connect(
        str(DB_PATH),
        read_only=True,
        config={"enable_external_access": "false"}
    ) as conn:

        return conn.execute(
            sql,
            params or []
        ).fetchdf()


def get_reference_date():

    result = execute_query("""
        SELECT MAX(created_at) AS reference_date
        FROM tickets
    """)

    return result.iloc[0]["reference_date"]


if __name__ == "__main__":

    count = initialize_database()

    print(f"Successfully loaded {count} tickets.")

    print(execute_query("""
        SELECT status, COUNT(*) AS total
        FROM tickets
        GROUP BY status
    """))
    