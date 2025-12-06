import mysql.connector 
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk # For themed widgets

# --- CRITICAL: MUST MATCH YOUR MYSQL SETUP ---
DB_HOST = 'localhost'      
DB_USER = 'root'       
DB_PASSWORD = '123456' # <-- REPLACE THIS with your actual password
DB_NAME = 'society_billing' 
# ---------------------------------------------

class BillingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cuentas: Residential Utility Tracker (GUI)")
        self.geometry("600x600")
        self.configure(bg='#f0f4f8')
        
        # Apply a simple modern style
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TFrame', background='#f0f4f8')
        style.configure('TButton', font=('Arial', 10, 'bold'), padding=10)
        style.map('TButton', background=[('active', '#e0e0e0')])
        style.configure('TLabel', background='#f0f4f8', font=('Arial', 10))
        style.configure('Header.TLabel', font=('Arial', 16, 'bold'), foreground='#333366')

        self.db_initialized = False
        
        self.create_widgets()
        self.center_window()
    
    def center_window(self):
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width // 2) - (width // 2)
        y = (screen_height // 2) - (height // 2)
        self.geometry(f'+{x}+{y}')

    def get_connection(self, db=None):
        try:
            conn = mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=db or ''
            )
            return conn
        except mysql.connector.Error as err:
            messagebox.showerror("Connection Error", f"Failed to connect to MySQL Server: {err.msg}\nPlease check your credentials and server status.")
            return None

    def setup_db_gui(self):
        init_conn = self.get_connection()
        if init_conn is None: 
            return 

        try:
            init_cursor = init_conn.cursor()
            
            init_cursor.execute(f"DROP DATABASE IF EXISTS {DB_NAME}")
            init_cursor.execute(f"CREATE DATABASE {DB_NAME}")
            init_conn.commit()
            
        except mysql.connector.Error as err:
            messagebox.showerror("Database Setup Error", f"Error during drop/create: {err.msg}")
            return
        finally:
            if init_conn and init_conn.is_connected():
                init_cursor.close()
                init_conn.close()

        conn = self.get_connection(DB_NAME)
        if conn is None: 
            return
        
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
            messagebox.showinfo("Database Setup", "Database setup complete and initial data inserted.")
            self.db_initialized = True
            
        except mysql.connector.Error as err:
            messagebox.showerror("Database Error", f"Error during table setup/data insert: {err.msg}")
            
        finally:
            if conn and conn.is_connected():
                cursor.close()
                conn.close()

    def add_new_bill_gui(self):
        if not self.db_initialized:
            messagebox.showwarning("Initialization Required", "Please click 'Setup/Reset Database' first.")
            return

        try:
            f_no = self.flat_no_entry.get().strip()
            o_name = self.owner_name_entry.get().strip()
            b_month = self.bill_month_entry.get().strip()
            b_type = self.bill_type_var.get()
            amt_str = self.amount_entry.get().strip()

            if not all([f_no, o_name, b_month, b_type, amt_str]):
                messagebox.showwarning("Input Missing", "All fields must be filled out.")
                return

            amt_int = int(amt_str) 
            f_no_int = int(f_no)

            conn = self.get_connection(DB_NAME); 
            if conn is None: return

            cursor = conn.cursor()
            
            sql = "INSERT INTO bills (flat_no, owner_name, bill_month, bill_type, amount, status) VALUES (%s, %s, %s, %s, %s, 'Pending')"
            data_tuple = (f_no_int, o_name, b_month, b_type, amt_int)
            
            cursor.execute(sql, data_tuple)
            conn.commit() 
            messagebox.showinfo("Success", f"New {b_type} bill for Flat {f_no} added successfully!")
            
            # Clear entries
            self.flat_no_entry.delete(0, tk.END)
            self.owner_name_entry.delete(0, tk.END)
            self.bill_month_entry.delete(0, tk.END)
            self.amount_entry.delete(0, tk.END)

        except ValueError:
            messagebox.showerror("Invalid Input", "Flat No and Amount must be valid numbers.")
        except mysql.connector.IntegrityError:
            messagebox.showerror("Duplicate Entry", "This exact bill already exists.")
        except mysql.connector.Error as e:
            messagebox.showerror("MySQL Error", f"INSERT failed: {e.msg}")
        except Exception as e:
            messagebox.showerror("Fatal Error", f"An unexpected error occurred: {e}")
        finally:
            if 'conn' in locals() and conn and conn.is_connected():
                cursor.close(); conn.close()

    def create_widgets(self):
        main_frame = ttk.Frame(self, padding="20 20 20 20")
        main_frame.pack(fill='both', expand=True)

        ttk.Label(main_frame, text="Residential Utility Tracker", style='Header.TLabel').grid(row=0, column=0, columnspan=2, pady=10)

        # ----------------------------------------------------------------------
        # Database Setup Button
        # ----------------------------------------------------------------------
        ttk.Button(main_frame, text="Setup/Reset Database", command=self.setup_db_gui).grid(row=1, column=0, columnspan=2, pady=(10, 20), sticky='ew')
        
        ttk.Separator(main_frame, orient='horizontal').grid(row=2, column=0, columnspan=2, sticky='ew', pady=10)

        # ----------------------------------------------------------------------
        # 1. Add New Pending Bill (Input Section)
        # ----------------------------------------------------------------------
        ttk.Label(main_frame, text="1. Add New Pending Bill", font=('Arial', 12, 'bold')).grid(row=3, column=0, columnspan=2, pady=(10, 5), sticky='w')
        
        # Row 4: Flat No
        ttk.Label(main_frame, text="Flat No (e.g., 101):").grid(row=4, column=0, sticky='w', padx=5, pady=2)
        self.flat_no_entry = ttk.Entry(main_frame, width=25)
        self.flat_no_entry.grid(row=4, column=1, sticky='ew', padx=5, pady=2)
        
        # Row 5: Owner Name
        ttk.Label(main_frame, text="Owner Name:").grid(row=5, column=0, sticky='w', padx=5, pady=2)
        self.owner_name_entry = ttk.Entry(main_frame, width=25)
        self.owner_name_entry.grid(row=5, column=1, sticky='ew', padx=5, pady=2)
        
        # Row 6: Bill Month
        ttk.Label(main_frame, text="Bill Month (e.g., Jan-26):").grid(row=6, column=0, sticky='w', padx=5, pady=2)
        self.bill_month_entry = ttk.Entry(main_frame, width=25)
        self.bill_month_entry.grid(row=6, column=1, sticky='ew', padx=5, pady=2)
        
        # Row 7: Bill Type (Dropdown)
        ttk.Label(main_frame, text="Bill Type:").grid(row=7, column=0, sticky='w', padx=5, pady=2)
        self.bill_type_var = tk.StringVar(main_frame)
        self.bill_type_var.set('Maint') # default value
        bill_types = ['Maint', 'Elec', 'Water']
        bill_type_menu = ttk.Combobox(main_frame, textvariable=self.bill_type_var, values=bill_types, state='readonly', width=23)
        bill_type_menu.grid(row=7, column=1, sticky='ew', padx=5, pady=2)
        
        # Row 8: Amount
        ttk.Label(main_frame, text="Amount (Rs):").grid(row=8, column=0, sticky='w', padx=5, pady=2)
        self.amount_entry = ttk.Entry(main_frame, width=25)
        self.amount_entry.grid(row=8, column=1, sticky='ew', padx=5, pady=2)

        # Row 9: Add Button
        ttk.Button(main_frame, text="Add Bill", command=self.add_new_bill_gui, style='TButton').grid(row=9, column=0, columnspan=2, pady=10, sticky='ew')

        ttk.Separator(main_frame, orient='horizontal').grid(row=10, column=0, columnspan=2, sticky='ew', pady=10)

        # ----------------------------------------------------------------------
        # Placeholder Buttons for remaining functionality
        # ----------------------------------------------------------------------
        ttk.Label(main_frame, text="Other Operations (CLI functions to be implemented)", font=('Arial', 12)).grid(row=11, column=0, columnspan=2, pady=(10, 5), sticky='w')
        
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=12, column=0, columnspan=2, sticky='ew', pady=10)
        button_frame.columnconfigure((0, 1, 2), weight=1)

        ttk.Button(button_frame, text="Mark Paid (2)", command=lambda: messagebox.showinfo("Info", "Functionality not yet implemented.")).grid(row=0, column=0, padx=5, pady=5, sticky='ew')
        ttk.Button(button_frame, text="Total Dues (3)", command=lambda: messagebox.showinfo("Info", "Functionality not yet implemented.")).grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        ttk.Button(button_frame, text="Defaulters (4)", command=lambda: messagebox.showinfo("Info", "Functionality not yet implemented.")).grid(row=0, column=2, padx=5, pady=5, sticky='ew')
        ttk.Button(button_frame, text="Analysis (5)", command=lambda: messagebox.showinfo("Info", "Functionality not yet implemented.")).grid(row=1, column=0, columnspan=3, padx=5, pady=5, sticky='ew')
        
        # Configure grid weights for responsiveness
        main_frame.columnconfigure(1, weight=1)


if __name__ == "__main__":
    app = BillingApp()
    app.mainloop()
