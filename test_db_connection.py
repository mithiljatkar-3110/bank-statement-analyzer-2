"""
Diagnostic script to test database connection and check for data.
Run this script to verify that:
1. Database connection works
2. Tables exist
3. Data is present in the database
"""

import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_connection():
    """Test database connection with environment variables"""
    print("=" * 60)
    print("Testing Database Connection (using .env file)")
    print("=" * 60)
    
    try:
        host = os.getenv('MYSQL_HOST')
        user = os.getenv('MYSQL_USER')
        password = os.getenv('MYSQL_PASSWORD')
        database = os.getenv('MYSQL_DATABASE')
        
        print(f"\n📋 Configuration:")
        print(f"   Host: {host}")
        print(f"   User: {user}")
        print(f"   Database: {database}")
        print(f"   Password: {'*' * len(password) if password else 'NOT SET'}")
        
        if not all([host, user, password, database]):
            missing = [k for k, v in {'MYSQL_HOST': host, 'MYSQL_USER': user, 
                                     'MYSQL_PASSWORD': password, 'MYSQL_DATABASE': database}.items() if not v]
            print(f"\n❌ Missing environment variables: {', '.join(missing)}")
            print("\n💡 Create a .env file with:")
            print("   MYSQL_HOST=bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com")
            print("   MYSQL_USER=admin")
            print("   MYSQL_PASSWORD=Admin123")
            print("   MYSQL_DATABASE=bank_statement")
            return False
        
        # Try to connect
        conn = mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )
        print("\n✅ Connection successful!")
        
        cursor = conn.cursor()
        
        # Show tables
        print("\n📊 Tables in database:")
        cursor.execute("SHOW TABLES")
        tables = cursor.fetchall()
        if tables:
            for table in tables:
                print(f"   - {table[0]}")
        else:
            print("   ⚠️ No tables found!")
        
        # Check account_info table
        if any('account_info' in str(t) for t in tables):
            cursor.execute("SELECT COUNT(*) FROM account_info")
            count = cursor.fetchone()[0]
            print(f"\n👤 Account records: {count}")
            if count > 0:
                cursor.execute("SELECT id, account_holder, account_number FROM account_info LIMIT 5")
                accounts = cursor.fetchall()
                print("   Sample accounts:")
                for acc in accounts:
                    print(f"      ID: {acc[0]}, Holder: {acc[1]}, Number: {acc[2]}")
        
        # Check transactions table
        if any('transactions' in str(t) for t in tables):
            cursor.execute("SELECT COUNT(*) FROM transactions")
            count = cursor.fetchone()[0]
            print(f"\n💰 Transaction records: {count}")
            if count > 0:
                cursor.execute("SELECT transaction_date, description, amount, payment FROM transactions LIMIT 5")
                transactions = cursor.fetchall()
                print("   Sample transactions:")
                for txn in transactions:
                    print(f"      Date: {txn[0]}, Desc: {txn[1][:30]}, Amount: {txn[2]}, Payment: {txn[3]}")
                
                # Show table structure
                print("\n📋 Transactions table structure:")
                cursor.execute("DESCRIBE transactions")
                columns = cursor.fetchall()
                for col in columns:
                    print(f"   - {col[0]}: {col[1]} ({col[2]})")
            else:
                print("   ⚠️ No transactions found in database!")
                print("   💡 Upload a bank statement through the Flask app to add data.")
        else:
            print("\n⚠️ 'transactions' table does not exist!")
            print("   💡 Make sure you've created the database schema.")
        
        cursor.close()
        conn.close()
        return True
        
    except Error as e:
        print(f"\n❌ Database Error: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        return False


def test_hardcoded_connection():
    """Test database connection with hardcoded values (like dashboard.py)"""
    print("\n" + "=" * 60)
    print("Testing Database Connection (hardcoded - like dashboard.py)")
    print("=" * 60)
    
    try:
        conn = mysql.connector.connect(
            host='bank-statement-db.c5a0q0mqetom.ap-south-1.rds.amazonaws.com',
            user='admin',
            password='Admin123',
            database='bank_statement'
        )
        print("\n✅ Connection successful!")
        
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM transactions")
        count = cursor.fetchone()[0]
        print(f"💰 Transactions found: {count}")
        
        cursor.close()
        conn.close()
        return True
        
    except Error as e:
        print(f"\n❌ Database Error: {e}")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        return False


if __name__ == "__main__":
    print("\n🔍 Bank Statement Analyzer - Database Diagnostic Tool\n")
    
    # Test with environment variables
    env_success = test_connection()
    
    # Test with hardcoded values
    hardcoded_success = test_hardcoded_connection()
    
    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"Environment variables connection: {'✅ Success' if env_success else '❌ Failed'}")
    print(f"Hardcoded connection: {'✅ Success' if hardcoded_success else '❌ Failed'}")
    
    if not env_success and not hardcoded_success:
        print("\n💡 Troubleshooting:")
        print("   1. Check if your .env file exists and has correct values")
        print("   2. Verify database credentials are correct")
        print("   3. Ensure database server is accessible from your network")
        print("   4. Check if security groups allow your IP address")
    elif env_success and not hardcoded_success:
        print("\n💡 Environment variables work, but hardcoded values don't match.")
        print("   This shouldn't happen - both should use the same database.")
    elif not env_success and hardcoded_success:
        print("\n💡 Hardcoded connection works, but environment variables are missing/incorrect.")
        print("   Update your .env file with the correct values.")
    else:
        print("\n✅ Both connections work! Database is accessible.")

