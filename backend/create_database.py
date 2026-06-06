"""
Script to create the 'teethcore' database on Cloud SQL MySQL.
Run this ONCE before starting the application.

Usage: python create_database.py
"""

import pymysql

DB_HOST = "146.148.54.128"
DB_PORT = 3306
DB_USER = "app-user-db"
DB_PASSWORD = "N.#E}{bBIddyhgG@"
DB_NAME = "teethcore"


def main() -> None:
    print(f"Connecting to MySQL at {DB_HOST}:{DB_PORT} as {DB_USER}...")
    connection = pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        charset="utf8mb4",
        connect_timeout=10,
    )
    try:
        with connection.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` "
                f"CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
            print(f"✅ Database '{DB_NAME}' created (or already exists)")

            cursor.execute("SHOW DATABASES")
            databases = [row[0] for row in cursor.fetchall()]
            print(f"   Available databases: {databases}")
        connection.commit()
    finally:
        connection.close()
        print("Connection closed.")


if __name__ == "__main__":
    main()
