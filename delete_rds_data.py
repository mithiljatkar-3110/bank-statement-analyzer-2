import mysql.connector
from mysql.connector import Error

# ---------- CONFIGURE YOUR RDS CONNECTION ----------
DB_CONFIG = {
    "host": "bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com",
    "user": "admin",
    "password": "Admin123",
    "database": "bank_statement"
}

def clear_rds_data():
    try:
        # Connect to RDS
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()

        print("✅ Connected to RDS")

        # Disable foreign key checks to allow deletion in any order
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")

        # Delete all data from child table first
        cursor.execute("DELETE FROM transactions;")
        print(f"🧾 Deleted {cursor.rowcount} rows from 'transactions' table")

        # Then from parent table
        cursor.execute("DELETE FROM account_info;")
        print(f"👤 Deleted {cursor.rowcount} rows from 'account_info' table")

        # Re-enable FK constraints
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

        conn.commit()
        print("✅ All data deleted successfully!")

    except Error as e:
        print(f"❌ Database error: {e}")

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()
            print("🔒 Database connection closed.")

if __name__ == "__main__":
    confirm = input("⚠️ Are you sure you want to delete ALL data from RDS? (yes/no): ")
    if confirm.lower() == "yes":
        clear_rds_data()
    else:
        print("❎ Operation cancelled.")
