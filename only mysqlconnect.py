import mysql.connector 

# --- CRITICAL: MUST MATCH YOUR MYSQL SETUP ---
DB_HOST = 'localhost'      # We will stick to 'localhost'
DB_USER = 'app_user'       # <-- Changed to the new user created above
DB_PASSWORD = 'MyNewAppPassword' # <-- REPLACE THIS with the password used in the CREATE USER command
DB_NAME = 'society_billing' 
# ---------------------------------------------

def get_connection(db=None):
    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=db or ''
        )
        return conn
    except mysql.connector.Error as err:
        print(f"\n--- Database Connection Error ---")
        if db is None:
             print(f"Failed to connect to MySQL Server: {err.msg}")
             print("ACTION REQUIRED: Ensure MySQL server is running and the DB_PASSWORD is CORRECT.")
        else:
             print(f"Application Error: Could not connect to database '{DB_NAME}'. Setup might have failed.")
        return None

def setup_database():
    init_conn = get_connection()
    if init_conn is None: 
        return False 

    try:
        init_cursor = init_conn.cursor()
        
        print(f"\n[INFO] Resetting database: {DB_NAME} (Deleting and recreating all data.)")
        
        init_cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
        init_cursor.execute(f"CREATE DATABASE {DB_NAME}")
        init_conn.commit()
        
    except mysql.connector.Error as err:
        print(f"[ERROR] Error during drop/create: {err.msg}")
        return False
    finally:
        if init_conn and init_conn.is_connected():
            init_cursor.close()
            init_conn.close()

    conn = get_connection(DB_NAME)
    if conn is None: 
        return False
    
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bills (
                flat_no INT,
                owner_name VARCHAR(100),
                bill_month VARCHAR(10),
                bill_type VARCHAR(20),
                amount INT,
                status VARCHAR(10),
                PRIMARY KEY (flat_no, bill_month, bill_type) 
            )
        """)

        data = [
            (101, 'Amit Sharma', 'Jan-26', 'Maint', 1500, 'Paid'), (101, 'Amit Sharma', 'Jan-26', 'Elec', 850, 'Paid'), 
            (101, 'Amit Sharma', 'Jan-26', 'Water', 300, 'Paid'), (102, 'Priya Singh', 'Jan-26', 'Maint', 1500, 'Pending'), 
            (102, 'Priya Singh', 'Jan-26', 'Elec', 1200, 'Pending'), (102, 'Priya Singh', 'Jan-26', 'Water', 300, 'Paid'), 
            (103, 'Alok Verma', 'Jan-26', 'Maint', 1500, 'Paid'), (103, 'Alok Verma', 'Jan-26', 'Elec', 700, 'Paid'), 
            (103, 'Alok Verma', 'Jan-26', 'Water', 300, 'Pending'), (104, 'Ritu Khanna', 'Jan-26', 'Maint', 1500, 'Pending'), 
            (104, 'Ritu Khanna', 'Jan-26', 'Elec', 950, 'Pending'), (104, 'Ritu Khanna', 'Jan-26', 'Water', 300, 'Pending'), 
            (105, 'Manish Yadav', 'Jan-26', 'Maint', 1500, 'Paid'), (105, 'Manish Yadav', 'Jan-26', 'Elec', 800, 'Paid'), 
            (105, 'Manish Yadav', 'Jan-26', 'Water', 300, 'Paid'), (201, 'Gopal Das', 'Jan-26', 'Maint', 1500, 'Pending'), 
            (201, 'Gopal Das', 'Jan-26', 'Elec', 900, 'Paid'), (201, 'Gopal Das', 'Jan-26', 'Water', 300, 'Paid'), 
            (202, 'Divya Mehta', 'Feb-26', 'Maint', 1500, 'Paid'), (202, 'Divya Mehta', 'Feb-26', 'Water', 300, 'Paid'), 
            (202, 'Divya Mehta', 'Feb-26', 'Elec', 750, 'Paid'), (203, 'Vijay Iyer', 'Feb-26', 'Maint', 1500, 'Paid'), 
            (203, 'Vijay Iyer', 'Feb-26', 'Elec', 1100, 'Pending'), (203, 'Vijay Iyer', 'Feb-26', 'Water', 300, 'Paid'), 
            (204, 'Anjali Singh', 'Feb-26', 'Maint', 1500, 'Pending'), (204, 'Anjali Singh', 'Feb-26', 'Elec', 900, 'Paid'), 
            (204, 'Anjali Singh', 'Feb-26', 'Water', 300, 'Pending'), (205, 'Babu Ram', 'Feb-26', 'Maint', 1500, 'Paid'), 
            (205, 'Babu Ram', 'Feb-26', 'Elec', 1000, 'Pending'), (205, 'Babu Ram', 'Feb-26', 'Water', 300, 'Paid'),
        ]
        
        insert_query = "INSERT IGNORE INTO bills VALUES (%s, %s, %s, %s, %s, %s)"
        cursor.executemany(insert_query, data) 
        conn.commit()
        print("[INFO] Database setup complete and initial data inserted.")
        
    except mysql.connector.Error as err:
        print(f"[ERROR] Error during table setup/data insert: {err.msg}")
        return False
        
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()
    
    return True 

def add_new_bill():
    print("\n--- 1. Add New Pending Bill (INSERT) ---")
    try:
        f_no = input("Enter Flat No (e.g., 101): ")
        o_name = input("Enter Owner Name: ")
        b_month = input("Enter Bill Month (e.g., Jan-26): ")
        b_type = input("Enter Bill Type (Maint/Elec/Water): ")
        amt_str = input("Enter Amount (Rs): ")

        if not all([f_no, o_name, b_month, b_type, amt_str]):
            print("[WARNING] All fields are required. Operation cancelled.")
            return

        conn = get_connection(DB_NAME); 
        if conn is None: return

        amt_int = int(amt_str) 
        cursor = conn.cursor()
        
        sql = "INSERT INTO bills (flat_no, owner_name, bill_month, bill_type, amount, status) VALUES (%s, %s, %s, %s, %s, 'Pending')"
        data_tuple = (f_no, o_name, b_month, b_type, amt_int)
        
        cursor.execute(sql, data_tuple)
        conn.commit() 
        print(f"[SUCCESS] New {b_type} bill for Flat {f_no} added successfully!")
            
    except ValueError:
        print("[ERROR] Amount must be a number only. Operation cancelled.")
    except mysql.connector.IntegrityError:
        print("[ERROR] Duplicate Entry: This exact bill already exists.")
    except mysql.connector.Error as e:
        print(f"[ERROR] MySQL INSERT failed: {e.msg}")
    except Exception as e:
        print(f"[FATAL ERROR] An unexpected error occurred: {e}")
    finally:
        if 'conn' in locals() and conn and conn.is_connected():
            cursor.close(); conn.close()

def mark_paid():
    print("\n--- 2. Mark Bill as Paid (UPDATE) ---")
    f_no = input("Enter Flat No: ")
    b_month = input("Enter Bill Month: ")
    b_type = input("Enter Bill Type: ")
    
    if not all([f_no, b_month, b_type]): 
        print("[WARNING] All fields are required. Operation cancelled."); return 

    conn = get_connection(DB_NAME); 
    if conn is None: return

    try:
        cursor = conn.cursor()
        
        sql = "UPDATE bills SET status = 'Paid' WHERE flat_no = %s AND bill_month = %s AND bill_type = %s AND status = 'Pending'"
        data_tuple = (f_no, b_month, b_type)
        cursor.execute(sql, data_tuple)
        
        if cursor.rowcount > 0:
            conn.commit()
            print(f"[SUCCESS] Flat {f_no}'s {b_type} bill marked PAID!")
        else:
            print("[INFO] Bill not found, or it was already paid previously.")
            
    except mysql.connector.Error as e:
        print(f"[ERROR] Could not update payment: {e.msg}")
    except Exception as e:
        print(f"[FATAL ERROR] An unexpected error occurred: {e}")
    finally:
        if 'conn' in locals() and conn and conn.is_connected():
            cursor.close(); conn.close()

def show_total_dues():
    print("\n--- 3. Calculate Flat Total Dues (SUM) ---")
    f_no = input("Enter Flat No to check total dues: ")
    if not f_no: return

    conn = get_connection(DB_NAME); 
    if conn is None: return

    try:
        cursor = conn.cursor()
        sql = "SELECT SUM(amount) FROM bills WHERE flat_no = %s AND status = 'Pending'"
        cursor.execute(sql, (f_no,))
        
        result = cursor.fetchone()
        
        if result and result[0] is not None:
            total_due = result[0]
            print(f"\n[RESULT] Flat {f_no} currently owes a total of: ₹{total_due}")
        else:
            print(f"\n[RESULT] Great news! Flat {f_no} is all clear on pending payments.")
            
    except mysql.connector.Error as e:
        print(f"[ERROR] Error calculating dues: {e.msg}")
    finally:
        if 'conn' in locals() and conn and conn.is_connected():
            cursor.close(); conn.close()

def view_defaulters():
    print("\n--- 4. View All Defaulters (SELECT DISTINCT) ---")
    conn = get_connection(DB_NAME); 
    if conn is None: return

    try:
        cursor = conn.cursor()
        sql = "SELECT DISTINCT flat_no, owner_name FROM bills WHERE status = 'Pending' ORDER BY flat_no"
        cursor.execute(sql)
        data = cursor.fetchall()
        
        if data:
            print("\n[RESULT] --- FLATS WITH PENDING DUES ---")
            for flat, name in data:
                print(f"Flat {flat} ({name})")
        else:
            print("\n[RESULT] Amazing! All bills are settled. No defaulters found.")

    except mysql.connector.Error as e:
        print(f"[ERROR] Could not fetch list: {e.msg}")
    finally:
        if 'conn' in locals() and conn and conn.is_connected():
            cursor.close(); conn.close()

def show_analysis():
    print("\n--- 5. Pending Dues Analysis (GROUP BY) ---")
    conn = get_connection(DB_NAME); 
    if conn is None: return

    try:
        cursor = conn.cursor()
        sql = "SELECT bill_type, SUM(amount) FROM bills WHERE status = 'Pending' GROUP BY bill_type"
        cursor.execute(sql)
        data = cursor.fetchall()
        
        if not data:
            print("\n[RESULT] No pending bills found for analysis. Everything is paid up!")
            return

        print("\n[RESULT] Total Pending Dues by Utility Type:")
        print("---------------------------------------")
        for bill_type, amount in data:
            print(f"| {bill_type:<20} | ₹{amount:>10} |")
        print("---------------------------------------")

    except mysql.connector.Error as e:
        print(f"[ERROR] MySQL analysis data fetching failed: {e.msg}")
    finally:
        if 'conn' in locals() and conn and conn.is_connected():
            cursor.close(); conn.close()

def display_menu():
    print("\n==============================================")
    print("      Cuentas: Residential Utility Tracker")
    print("==============================================")
    print("1. Add New Pending Bill (INSERT)")
    print("2. Mark Bill as Paid (UPDATE)")
    print("3. Calculate Flat Total Dues (SUM Function)")
    print("4. View All Defaulters (SELECT DISTINCT)")
    print("5. Pending Dues Analysis (GROUP BY)")
    print("6. Exit")
    print("==============================================")
    return input("Enter your choice (1-6): ")

def main():
    print("Initializing Application...")
    if not setup_database():
        print("[FATAL ERROR] Application cannot run without a working MySQL setup.")
        return

    while True:
        choice = display_menu()
        
        if choice == '1':
            add_new_bill()
        elif choice == '2':
            mark_paid()
        elif choice == '3':
            show_total_dues()
        elif choice == '4':
            view_defaulters()
        elif choice == '5':
            show_analysis()
        elif choice == '6':
            print("Exiting application. Goodbye!")
            break
        else:
            print("[WARNING] Invalid choice. Please enter a number between 1 and 6.")
            
if __name__ == "__main__":
    main()
