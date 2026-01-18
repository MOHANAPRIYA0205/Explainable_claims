#!/usr/bin/env python3
"""
Database setup script - creates tables and loads sample data
"""
import pymysql
import sys
import os

# Database connection parameters
HOST = "localhost"
USER = "root"
PASSWORD = ""  # Change if you have a password

def setup_database():
    """Create database and load schema"""
    try:
        # First, connect without specifying database
        print("Connecting to MySQL...")
        conn = pymysql.connect(
            host=HOST,
            user=USER,
            password=PASSWORD,
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        cursor = conn.cursor()
        
        # Create database
        print("Creating database 'insurance_claims'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS insurance_claims;")
        cursor.execute("USE insurance_claims;")
        conn.commit()
        
        # Read and execute schema
        schema_path = "database/schema.sql"
        if os.path.exists(schema_path):
            print(f"Loading schema from {schema_path}...")
            with open(schema_path, 'r') as f:
                sql_content = f.read()
                # Split by CREATE statements to handle multi-line statements
                create_statements = sql_content.split('CREATE TABLE')
                for idx, statement in enumerate(create_statements):
                    if idx > 0:  # Skip first split (header stuff)
                        full_statement = 'CREATE TABLE' + statement
                        full_statement = full_statement.split(';')[0] + ';'
                        try:
                            cursor.execute(full_statement)
                            conn.commit()
                        except Exception as e:
                            print(f"Note: {e}")
                
                # Handle views and other statements
                view_statements = sql_content.split('CREATE VIEW')
                for idx, statement in enumerate(view_statements):
                    if idx > 0:
                        full_statement = 'CREATE VIEW' + statement
                        full_statement = full_statement.split(';')[0] + ';'
                        try:
                            cursor.execute(full_statement)
                            conn.commit()
                        except Exception as e:
                            print(f"Note: {e}")
            print("✓ Schema loaded successfully")
        
        # Read and execute sample data
        sample_path = "database/sample_data.sql"
        if os.path.exists(sample_path):
            print(f"Loading sample data from {sample_path}...")
            with open(sample_path, 'r') as f:
                sql_content = f.read()
                # Split by INSERT statements
                insert_statements = sql_content.split('INSERT INTO')
                for idx, statement in enumerate(insert_statements):
                    if idx > 0:
                        full_statement = 'INSERT INTO' + statement
                        full_statement = full_statement.split(';')[0] + ';'
                        try:
                            cursor.execute(full_statement)
                            conn.commit()
                        except Exception as e:
                            print(f"Note: {e}")
            print("✓ Sample data loaded successfully")
        
        # Verify setup
        print("\n" + "="*50)
        print("Database Setup Verification:")
        print("="*50)
        
        cursor.execute("SHOW TABLES;")
        tables = cursor.fetchall()
        print(f"\nTables created: {len(tables)}")
        for table in tables:
            print(f"  - {list(table.values())[0]}")
        
        # Count records
        queries = [
            ("SELECT COUNT(*) as count FROM users;", "Users"),
            ("SELECT COUNT(*) as count FROM claims;", "Claims"),
            ("SELECT COUNT(*) as count FROM predictions;", "Predictions"),
            ("SELECT COUNT(*) as count FROM audit_logs;", "Audit Logs"),
        ]
        
        print("\nData loaded:")
        for query, label in queries:
            cursor.execute(query)
            result = cursor.fetchone()
            count = result['count']
            print(f"  - {label}: {count}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "="*50)
        print("✓ DATABASE SETUP COMPLETED SUCCESSFULLY!")
        print("="*50)
        
        return True
        
    except pymysql.Error as e:
        print(f"❌ MySQL Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure MySQL server is running")
        print("2. Update HOST, USER, PASSWORD in this script if needed")
        print("3. Ensure PyMySQL is installed: pip install PyMySQL")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    os.chdir(os.path.dirname(__file__) or ".")
    success = setup_database()
    sys.exit(0 if success else 1)
