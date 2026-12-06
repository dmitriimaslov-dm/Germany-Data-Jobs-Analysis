import duckdb
from config import DB_PATH, PROCESSED_DIR

def build_db():
    con = duckdb.connect(str(DB_PATH))

    for path in PROCESSED_DIR.glob('*.parquet'):
        table = path.stem
        sql = f"CREATE OR REPLACE TABLE {path.stem} AS SELECT * FROM read_parquet('{path.as_posix()}')"
        con.execute(sql)

        n = con.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {n:,} rows")

    con.close()


if __name__ == "__main__":
    build_db()