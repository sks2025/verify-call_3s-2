import os
import psycopg2
from psycopg2 import sql

def run_sql_file(cursor, filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    cursor.execute(sql_content)

def main():
    # Postgres connection parameters
    db_params = {
        "host": "72.60.103.246",
        "port": 5432,
        "user": "postgres",
        "password": "postgres123",
        "dbname": "verifycall"
    }

    # Connect to Postgres
    try:
        conn = psycopg2.connect(**db_params)
        conn.autocommit = True
        cursor = conn.cursor()
        print("Connected to Postgres database")

        # Run init_db_fixed.sql
        print("Running init_db_fixed.sql...")
        run_sql_file(cursor, os.path.join(os.path.dirname(__file__), 'init_db_fixed.sql'))

        # Run insert_dummy_data.sql
        #print("Running insert_dummy_data.sql...")
        #run_sql_file(cursor, os.path.join(os.path.dirname(__file__), 'insert_dummy_data.sql'))

        cursor.close()
        conn.close()
        print("Database initialization completed successfully.")

    except Exception as e:
        print(f"Error during database initialization: {e}")

if __name__ == "__main__":
    main()
