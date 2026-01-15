# Military Base Management System - Enhanced GUI Application
# A modern, dark-themed interface for interacting with the Oracle database

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import oracledb
import threading
from datetime import datetime

class DatabaseManager:
    """Handles database connections and operations"""
    
    def __init__(self):
        self.connection = None
        self.cursor = None
        # Initialize Oracle client in thick mode
        try:
            oracledb.init_oracle_client()
            print("Oracle client initialized in thick mode")
        except Exception as e:
            print(f"Failed to initialize Oracle client: {e}")
    
    def connect(self, username, password, host, port, service_name):
        """Establish connection to Oracle database"""
        try:
            dsn = f"{host}:{port}/{service_name}"
            self.connection = oracledb.connect(
                user=username,
                password=password,
                dsn=dsn
            )
            self.cursor = self.connection.cursor()
            return True, "Successfully connected to Oracle database"
        except oracledb.Error as e:
            return False, f"Error connecting to Oracle database: {e}"
    
    def disconnect(self):
        """Close database connection"""
        try:
            if self.cursor:
                self.cursor.close()
            if self.connection:
                self.connection.close()
                return True, "Database connection closed"
        except oracledb.Error as e:
            return False, f"Error closing database connection: {e}"
    
    def get_filtered_tables_and_views(self):
        """Retrieve filtered table and view names from the database"""
        try:
            # Define intended tables (based on your Military Base Management System)
            intended_tables = [
                'COUNTRY', 'DUTY', 'PAYGRADE', 'RANKCATEGORY', 'RANK',
                'RANKHISTORY', 'PROMOTIONRULE', 'FIVEELDER', 'ROLE',
                'BASEROLE', 'BASE', 'PERSONNEL', 'PERSONNEL_ROLE',
                'SOLDIER', 'MEDIC', 'DRIVER', 'COMMANDER', 'MISSION',
                'ASSIGNMENT', 'VEHICLE', 'INVENTORY', 'SUPPLY_ITEM',
                'MEDICAL_SUPPLY', 'VEHICLE_SUPPLY', 'WEAPON_SUPPLY',
                'MISSION_SUPPLY', 'NUCLEAR_ARSENAL', 'MISSIONVEHICLE',
                'INCIDENT_REPORT'
            ]
            
            # Define intended views
            intended_views = [
                'BASE_ROSTER', 'MISSION_ASSIGNMENT', 
                'BASE_PERSONNEL_SUMMARY', 'MISSION_VEHICLE_ASSIGNMENT',
                'SUPPLY_INVENTORY_STATUS', 'COMMANDER_PERFORMANCE',
          'PERSONNEL_SPECIALIZATION',
                'BASE_INVENTORY_SUMMARY', 'MISSION_SUCCESS_RATE',
                'VEHICLE_UTILIZATION',
                'SUPPLY_CONSUMPTION', 'RANK_PROMOTION_HISTORY',
                'BASE_OPERATIONAL_STATUS'
            ]
            
            # Get tables with filtering
            table_placeholders = ','.join([':' + str(i+1) for i in range(len(intended_tables))])
            table_query = f"SELECT table_name FROM user_tables WHERE table_name IN ({table_placeholders}) ORDER BY table_name"
            self.cursor.execute(table_query, intended_tables)
            tables = [(row[0], 'TABLE') for row in self.cursor.fetchall()]
            
            # Get views with filtering
            view_placeholders = ','.join([':' + str(i+1) for i in range(len(intended_views))])
            view_query = f"SELECT view_name FROM user_views WHERE view_name IN ({view_placeholders}) ORDER BY view_name"
            self.cursor.execute(view_query, intended_views)
            views = [(row[0], 'VIEW') for row in self.cursor.fetchall()]
            
            # Combine and sort
            all_objects = sorted(tables + views, key=lambda x: x[0])
            return True, all_objects
        except oracledb.Error as e:
            return False, f"Error retrieving filtered tables and views: {e}"
    
    def get_procedures(self):
        """Retrieve all stored procedures from the database"""
        try:
            # Query to get all stored procedures
            query = """
                SELECT OBJECT_NAME, STATUS, CREATED, LAST_DDL_TIME 
                FROM USER_OBJECTS 
                WHERE OBJECT_TYPE = 'PROCEDURE' 
                ORDER BY OBJECT_NAME
            """
            self.cursor.execute(query)
            procedures = self.cursor.fetchall()
            return True, procedures
        except oracledb.Error as e:
            return False, f"Error retrieving procedures: {e}"
    
    def get_triggers(self):
        """Retrieve all triggers from the database"""
        try:
            # Query to get all triggers
            query = """
                SELECT TRIGGER_NAME, TRIGGERING_EVENT, TABLE_NAME, STATUS, TRIGGER_BODY
                FROM USER_TRIGGERS 
                ORDER BY TRIGGER_NAME
            """
            self.cursor.execute(query)
            triggers = self.cursor.fetchall()
            return True, triggers
        except oracledb.Error as e:
            return False, f"Error retrieving triggers: {e}"
    
    def get_functions(self):
        """Retrieve all functions from the database"""
        try:
            # Query to get all functions
            query = """
                SELECT OBJECT_NAME, STATUS, CREATED, LAST_DDL_TIME 
                FROM USER_OBJECTS 
                WHERE OBJECT_TYPE = 'FUNCTION' 
                ORDER BY OBJECT_NAME
            """
            self.cursor.execute(query)
            functions = self.cursor.fetchall()
            return True, functions
        except oracledb.Error as e:
            return False, f"Error retrieving functions: {e}"
    
    def get_object_columns(self, object_name):
        """Retrieve column information for a specific table or view"""
        try:
            # Try to get column info - works for both tables and views
            self.cursor.execute(f"SELECT column_name, data_type, nullable FROM user_tab_columns WHERE table_name = '{object_name}' ORDER BY column_id")
            columns = self.cursor.fetchall()
            return True, columns
        except oracledb.Error as e:
            return False, f"Error retrieving columns from {object_name}: {e}"
    
    def get_object_data(self, object_name, limit=100):
        """Retrieve data from a specific table or view"""
        try:
            # Get column names and data - works for both tables and views
            self.cursor.execute(f"SELECT * FROM {object_name} WHERE ROWNUM <= {limit}")
            columns = [desc[0] for desc in self.cursor.description]
            rows = self.cursor.fetchall()
            return True, (columns, rows)
        except oracledb.Error as e:
            return False, f"Error retrieving data from {object_name}: {e}"
    
    def insert_data(self, table_name, columns, values):
        """Insert new data into a table"""
        try:
            # Create placeholders for values
            placeholders = ", ".join([":" + str(i+1) for i in range(len(values))])
            columns_str = ", ".join(columns)
            
            query = f"INSERT INTO {table_name} ({columns_str}) VALUES ({placeholders})"
            self.cursor.execute(query, values)
            self.connection.commit()
            return True, "Record inserted successfully"
        except oracledb.Error as e:
            self.connection.rollback()
            return False, f"Error inserting data: {e}"
    
    def update_data(self, table_name, columns, values, condition_column, condition_value):
        """Update existing data in a table"""
        try:
            # Create SET clause
            set_clause = ", ".join([f"{col} = :{i+1}" for i, col in enumerate(columns)])
            
            query = f"UPDATE {table_name} SET {set_clause} WHERE {condition_column} = :{len(columns)+1}"
            params = list(values) + [condition_value]
            self.cursor.execute(query, params)
            self.connection.commit()
            return True, "Record updated successfully"
        except oracledb.Error as e:
            self.connection.rollback()
            return False, f"Error updating data: {e}"
    
    def delete_data(self, table_name, condition_column, condition_value):
        """Delete data from a table"""
        try:
            query = f"DELETE FROM {table_name} WHERE {condition_column} = :1"
            self.cursor.execute(query, [condition_value])
            self.connection.commit()
            return True, "Record deleted successfully"
        except oracledb.Error as e:
            self.connection.rollback()
            return False, f"Error deleting data: {e}"

class ModernGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Military Tactical Command Center - Database Interface")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Military theme colors with camouflage-inspired palette
        self.colors = {
            'bg': '#1a1a1a',           # Dark military background
            'fg': '#e0e0e0',           # Light text for readability
            'accent': '#00cc66',       # Military green accent
            'highlight': '#00aaff',    # Tactical blue highlight
            'button_bg': '#2a2a2a',    # Button background
            'button_fg': '#00cc66',    # Military green button text
            'button_hover': '#3a3a3a', # Button hover state
            'entry_bg': '#252525',     # Entry field background
            'entry_fg': '#ffffff',     # White entry field text
            'frame_bg': '#202020',     # Frame background
            'success': '#00cc66',      # Success messages (military green)
            'warning': '#ffcc00',      # Warning messages (tactical yellow)
            'error': '#ff3333',        # Error messages (alert red)
            'grid_bg': '#1e1e1e',      # Data grid background
            'grid_header': '#2a2a2a',  # Grid header background
            'grid_row_odd': '#252525', # Odd row background
            'grid_row_even': '#2a2a2a' # Even row background
        }
        
        # Database manager
        self.db_manager = DatabaseManager()
        self.connected = False
        self.current_table = None
        self.table_columns = []
        
        # Configure styles
        self.configure_styles()
        
        # Create UI
        self.create_widgets()
        
        # Default credentials
        self.username_var.set("TEST")
        self.password_var.set("1234")
        self.host_var.set("localhost")
        self.port_var.set("1521")
        self.service_var.set("XE")
        
        # Automatically connect with default credentials
        self.root.after(1000, self.connect_database)
        
        # Bind window close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def configure_styles(self):
        """Configure ttk styles for military theme with tactical fonts"""
        style = ttk.Style()
        
        # Configure general styles with improved fonts
        style.configure("TFrame", background=self.colors['bg'])
        style.configure("TLabelframe", background=self.colors['bg'])
        style.configure("TLabelframe.Label", background=self.colors['bg'], foreground=self.colors['accent'], 
                       font=("DejaVu Sans", 11))
        style.configure("TLabel", background=self.colors['bg'], foreground=self.colors['fg'], 
                       font=("DejaVu Sans", 11))
        style.configure("TButton", background=self.colors['button_bg'], foreground=self.colors['button_fg'],
                       font=("DejaVu Sans", 11))
        style.map("TButton",
                  background=[('active', self.colors['button_hover'])],
                  foreground=[('active', self.colors['highlight'])])
        style.configure("TEntry", fieldbackground=self.colors['entry_bg'], foreground=self.colors['entry_fg'],
                       font=("DejaVu Sans", 11))
        style.configure("TCombobox", fieldbackground=self.colors['entry_bg'], foreground=self.colors['entry_fg'],
                       font=("DejaVu Sans", 11))
        style.configure("Treeview", background=self.colors['frame_bg'], foreground=self.colors['accent'], 
                       fieldbackground=self.colors['frame_bg'], font=("DejaVu Sans", 11),
                       borderwidth=0, relief=tk.FLAT)
        style.configure("Treeview.Heading", background=self.colors['button_bg'], foreground=self.colors['accent'],
                       font=("DejaVu Sans", 11, "bold"),
                       borderwidth=1, relief=tk.RAISED)
        style.map("Treeview.Heading",
                  background=[('active', self.colors['button_hover'])],
                  foreground=[('active', self.colors['highlight'])])
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Main frame with enhanced padding
        self.main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Header with better styling
        header_frame = tk.Frame(self.main_frame, bg=self.colors['bg'], relief=tk.RAISED, bd=1)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(header_frame, text="MILITARY TACTICAL COMMAND CENTER", 
                              font=("DejaVu Sans", 16, "bold"), 
                              bg=self.colors['bg'], fg=self.colors['accent'])
        title_label.pack(side=tk.LEFT)
        
        # Connection panel
        self.create_connection_panel()
        
        # Status bar
        self.status_frame = tk.Frame(self.main_frame, bg=self.colors['bg'])
        self.status_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.status_var = tk.StringVar(value="Not connected to database")
        self.status_label = tk.Label(self.status_frame, textvariable=self.status_var, 
                                    bg=self.colors['bg'], fg=self.colors['error'], 
                                    font=("DejaVu Sans", 10))
        self.status_label.pack(side=tk.LEFT)
        
        self.time_label = tk.Label(self.status_frame, text="", 
                                  bg=self.colors['bg'], fg=self.colors['accent'], 
                                  font=("DejaVu Sans", 10))
        self.time_label.pack(side=tk.RIGHT)
        self.update_time()
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Dashboard tab
        self.create_dashboard_tab()
        
        # Tables tab
        self.create_tables_tab()
        
        # Data Editor tab
        self.create_data_editor_tab()
        
        # Query tab
        self.create_query_tab()
    
        
        # Logs tab
        self.create_logs_tab()
        
        # Add initial log message
        self.log("Military Base Management System ", "info")
        self.log("Default credentials loaded: Username=TEST, Password=1234", "info")
    
    def create_connection_panel(self):
        """Create the database connection panel with enhanced styling"""
        conn_frame = tk.LabelFrame(self.main_frame, text="TACTICAL DATABASE CONNECTION", 
                                  bg=self.colors['bg'], fg=self.colors['accent'], 
                                  font=("DejaVu Sans", 12, "bold"), relief=tk.RAISED, bd=2)
        conn_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Connection fields
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.host_var = tk.StringVar()
        self.port_var = tk.StringVar()
        self.service_var = tk.StringVar()
        
        # Grid layout for connection fields with better styling
        fields_frame = tk.LabelFrame(conn_frame, text="Connection Parameters", 
                                   bg=self.colors['bg'], fg=self.colors['fg'], 
                                   font=("DejaVu Sans", 10, "bold"), relief=tk.RAISED, bd=1)
        fields_frame.pack(fill=tk.X, padx=15, pady=15)
        
        # Row 1
        tk.Label(fields_frame, text="Username:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).grid(row=0, column=0, sticky=tk.W, padx=(10, 5), pady=10)
        tk.Entry(fields_frame, textvariable=self.username_var, width=15, 
                bg=self.colors['entry_bg'], fg=self.colors['accent'], 
                insertbackground=self.colors['accent'], font=("DejaVu Sans", 11), 
                relief=tk.FLAT, bd=1).grid(row=0, column=1, padx=(5, 15), pady=10)
        
        tk.Label(fields_frame, text="Password:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).grid(row=0, column=2, sticky=tk.W, padx=(5, 5), pady=10)
        tk.Entry(fields_frame, textvariable=self.password_var, show="●", width=15, 
                bg=self.colors['entry_bg'], fg=self.colors['accent'], 
                insertbackground=self.colors['accent'], font=("DejaVu Sans", 11), 
                relief=tk.FLAT, bd=1).grid(row=0, column=3, padx=(5, 15), pady=10)
        
        tk.Label(fields_frame, text="Host:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).grid(row=0, column=4, sticky=tk.W, padx=(5, 5), pady=10)
        tk.Entry(fields_frame, textvariable=self.host_var, width=15, 
                bg=self.colors['entry_bg'], fg=self.colors['accent'], 
                insertbackground=self.colors['accent'], font=("DejaVu Sans", 11), 
                relief=tk.FLAT, bd=1).grid(row=0, column=5, padx=(5, 10), pady=10)
        
        # Row 2
        tk.Label(fields_frame, text="Port:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).grid(row=1, column=0, sticky=tk.W, padx=(10, 5), pady=(5, 15))
        tk.Entry(fields_frame, textvariable=self.port_var, width=15, 
                bg=self.colors['entry_bg'], fg=self.colors['accent'], 
                insertbackground=self.colors['accent'], font=("DejaVu Sans", 11), 
                relief=tk.FLAT, bd=1).grid(row=1, column=1, padx=(5, 15), pady=(5, 15))
        
        tk.Label(fields_frame, text="Service:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).grid(row=1, column=2, sticky=tk.W, padx=(5, 5), pady=(5, 15))
        tk.Entry(fields_frame, textvariable=self.service_var, width=15, 
                bg=self.colors['entry_bg'], fg=self.colors['accent'], 
                insertbackground=self.colors['accent'], font=("DejaVu Sans", 11), 
                relief=tk.FLAT, bd=1).grid(row=1, column=3, padx=(5, 15), pady=(5, 15))
        
        # Buttons with enhanced styling
        buttons_frame = tk.Frame(fields_frame, bg=self.colors['bg'])
        buttons_frame.grid(row=1, column=4, columnspan=2, pady=(15, 15))
        
        self.connect_btn = tk.Button(buttons_frame, text="ESTABLISH TACTICAL LINK", 
                                    command=self.connect_database,
                                    bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                    activebackground=self.colors['button_hover'], 
                                    activeforeground=self.colors['highlight'],
                                    font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1,
                                    padx=15, pady=8)
        self.connect_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        self.disconnect_btn = tk.Button(buttons_frame, text="TERMINATE TACTICAL LINK", 
                                       command=self.disconnect_database,
                                       state=tk.DISABLED,
                                       bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                       activebackground=self.colors['button_hover'], 
                                       activeforeground=self.colors['highlight'],
                                       font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1,
                                       padx=15, pady=8)
        self.disconnect_btn.pack(side=tk.LEFT)
    
    def create_dashboard_tab(self):
        """Create the dashboard tab"""
        dashboard_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(dashboard_frame, text="Dashboard")
        
        # Dashboard content
        welcome_label = tk.Label(dashboard_frame, 
                                text="WELCOME TO THE MILITARY BASE MANAGEMENT SYSTEM", 
                                font=("DejaVu Sans", 14, "bold"), 
                                bg=self.colors['bg'], fg=self.colors['highlight'])
        welcome_label.pack(pady=20)
        
        # Stats frame
        stats_frame = tk.Frame(dashboard_frame, bg=self.colors['frame_bg'], relief=tk.RAISED, bd=1)
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Stats labels
        self.stats_labels = {}
        stats = [("Tables", "0"), ("Records", "0"), ("Connections", "0")]
        
        for i, (label, value) in enumerate(stats):
            stat_frame = tk.Frame(stats_frame, bg=self.colors['frame_bg'])
            stat_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            tk.Label(stat_frame, text=label, font=("DejaVu Sans", 12), 
                    bg=self.colors['frame_bg'], fg=self.colors['accent']).pack()
            self.stats_labels[label] = tk.Label(stat_frame, text=value, font=("DejaVu Sans", 20, "bold"), 
                                               bg=self.colors['frame_bg'], fg=self.colors['fg'])
            self.stats_labels[label].pack(pady=(10, 0))
    
    def create_tables_tab(self):
        """Create the tables browsing tab"""
        tables_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(tables_frame, text="Tables")
        tables_frame.columnconfigure(0, weight=1)
        tables_frame.rowconfigure(1, weight=1)
        
        # Tables controls
        table_controls_frame = tk.Frame(tables_frame, bg=self.colors['bg'])
        table_controls_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.refresh_tables_btn = tk.Button(table_controls_frame, text="Refresh Tables", 
                                           command=self.load_tables,
                                           state=tk.DISABLED,
                                           bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                           activebackground=self.colors['button_hover'], 
                                           activeforeground=self.colors['highlight'],
                                           font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1)
        self.refresh_tables_btn.pack(side=tk.LEFT)
        
        # Tables listbox
        tables_list_frame = tk.Frame(tables_frame, bg=self.colors['bg'])
        tables_list_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tables_list_frame.columnconfigure(0, weight=1)
        tables_list_frame.rowconfigure(1, weight=1)
        
        tk.Label(tables_list_frame, text="AVAILABLE TABLES:", 
                bg=self.colors['bg'], fg=self.colors['accent'], 
                font=("DejaVu Sans", 12, "bold")).pack(anchor=tk.W)
        
        # Listbox with scrollbar
        listbox_container = tk.Frame(tables_list_frame, bg=self.colors['bg'])
        listbox_container.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        listbox_container.columnconfigure(0, weight=1)
        listbox_container.rowconfigure(0, weight=1)
        
        self.tables_listbox = tk.Listbox(listbox_container, 
                                        selectmode=tk.SINGLE,
                                        bg=self.colors['frame_bg'], fg=self.colors['fg'],
                                        selectbackground=self.colors['accent'], 
                                        selectforeground=self.colors['bg'],
                                        font=("DejaVu Sans", 11),
                                        relief=tk.FLAT, bd=1)
        self.tables_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.tables_listbox.bind('<<ListboxSelect>>', self.on_table_select)
        
        tables_scrollbar = tk.Scrollbar(listbox_container, orient=tk.VERTICAL, 
                                       command=self.tables_listbox.yview,
                                       bg=self.colors['button_bg'], 
                                       troughcolor=self.colors['frame_bg'])
        tables_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.tables_listbox.configure(yscrollcommand=tables_scrollbar.set)
        
        # Instructions when not connected
        if not self.connected:
            instruction_label = tk.Label(tables_list_frame, 
                                       text="Please connect to the database to view tables and views.\n\nTables store the actual data in rows and columns.\nViews are virtual tables based on the result-set of an SQL statement.",
                                       bg=self.colors['bg'], fg=self.colors['fg'],
                                       font=("DejaVu Sans", 10), wraplength=400, justify=tk.LEFT)
            instruction_label.pack(pady=20)
    
    def create_data_editor_tab(self):
        """Create the data editor tab"""
        editor_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(editor_frame, text="Data Editor")
        editor_frame.columnconfigure(0, weight=1)
        editor_frame.rowconfigure(2, weight=1)
        
        # Table selection
        table_selection_frame = tk.Frame(editor_frame, bg=self.colors['bg'])
        table_selection_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        tk.Label(table_selection_frame, text="SELECTED TACTICAL UNIT:", 
                bg=self.colors['bg'], fg=self.colors['accent'], 
                font=("DejaVu Sans", 12, "bold")).pack(side=tk.LEFT)
        
        self.selected_table_var = tk.StringVar()
        self.table_selector = ttk.Combobox(table_selection_frame, 
                                          textvariable=self.selected_table_var,
                                          state="readonly", width=20)
        self.table_selector.pack(side=tk.LEFT, padx=(5, 10))
        self.table_selector.bind('<<ComboboxSelected>>', self.on_table_selected_from_combo)
        
        # Data controls
        data_controls_frame = tk.Frame(editor_frame, bg=self.colors['bg'])
        data_controls_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        tk.Label(data_controls_frame, text="TACTICAL OPERATIONS:", 
                bg=self.colors['bg'], fg=self.colors['accent'], 
                font=("DejaVu Sans", 12, "bold")).pack(side=tk.LEFT)
        
        self.load_data_btn = tk.Button(data_controls_frame, text="DEPLOY UNIT DATA", 
                                      command=self.load_table_data,
                                      state=tk.DISABLED,
                                      bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                      activebackground=self.colors['button_hover'], 
                                      activeforeground=self.colors['highlight'],
                                      font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1)
        self.load_data_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.add_record_btn = tk.Button(data_controls_frame, text="INSERT TACTICAL RECORD", 
                                       command=self.open_add_record_dialog,
                                       state=tk.DISABLED,
                                       bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                       activebackground=self.colors['button_hover'], 
                                       activeforeground=self.colors['highlight'],
                                       font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1)
        self.add_record_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.edit_record_btn = tk.Button(data_controls_frame, text="MODIFY TACTICAL RECORD", 
                                        command=self.open_edit_record_dialog,
                                        state=tk.DISABLED,
                                        bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                        activebackground=self.colors['button_hover'], 
                                        activeforeground=self.colors['highlight'],
                                        font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1)
        self.edit_record_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.delete_record_btn = tk.Button(data_controls_frame, text="ELIMINATE TACTICAL RECORD", 
                                          command=self.delete_selected_record,
                                          state=tk.DISABLED,
                                          bg=self.colors['button_bg'], fg=self.colors['error'],
                                          activebackground=self.colors['button_hover'], 
                                          activeforeground=self.colors['error'],
                                          font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1)
        self.delete_record_btn.pack(side=tk.LEFT)
        
        # Data treeview with improved styling
        data_tree_frame = tk.Frame(editor_frame, bg=self.colors['bg'], relief=tk.RAISED, bd=1)
        data_tree_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        data_tree_frame.columnconfigure(0, weight=1)
        data_tree_frame.rowconfigure(0, weight=1)
        
        # Configure treeview style with military theme
        style = ttk.Style()
        style.configure("Custom.Treeview", 
                      background=self.colors['grid_bg'], 
                      foreground=self.colors['accent'],
                      fieldbackground=self.colors['grid_bg'],
                      font=("DejaVu Sans", 10),
                      rowheight=25)
        style.configure("Custom.Treeview.Heading", 
                      background=self.colors['button_bg'], 
                      foreground=self.colors['accent'],
                      font=("DejaVu Sans", 11, "bold"),
                      padding=5)
        style.map("Custom.Treeview.Heading",
                 background=[('active', self.colors['button_hover'])],
                 foreground=[('active', self.colors['highlight'])])
        style.map("Custom.Treeview",
                 background=[('selected', self.colors['button_hover'])],
                 foreground=[('selected', self.colors['highlight'])])
        
        # Treeview with scrollbars and enhanced border styling
        self.data_tree = ttk.Treeview(data_tree_frame, selectmode="browse", style="Custom.Treeview")
        self.data_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.data_tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        
        # Scrollbars with enhanced styling
        data_vsb = tk.Scrollbar(data_tree_frame, orient=tk.VERTICAL, 
                               command=self.data_tree.yview,
                               bg=self.colors['button_bg'], 
                               troughcolor=self.colors['grid_bg'],
                               activebackground=self.colors['button_hover'],
                               highlightbackground=self.colors['button_bg'])
        data_vsb.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        data_hsb = tk.Scrollbar(data_tree_frame, orient=tk.HORIZONTAL, 
                               command=self.data_tree.xview,
                               bg=self.colors['button_bg'], 
                               troughcolor=self.colors['grid_bg'],
                               activebackground=self.colors['button_hover'],
                               highlightbackground=self.colors['button_bg'])
        data_hsb.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        self.data_tree.configure(yscrollcommand=data_vsb.set, xscrollcommand=data_hsb.set)
    
    def create_query_tab(self):
        """Create the SQL query tab"""
        query_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(query_frame, text="SQL Query")
        query_frame.columnconfigure(0, weight=1)
        query_frame.rowconfigure(1, weight=1)
        
        # Query input
        query_input_frame = tk.Frame(query_frame, bg=self.colors['bg'])
        query_input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        query_input_frame.columnconfigure(1, weight=1)
        
        tk.Label(query_input_frame, text="TACTICAL QUERY COMMAND:", 
                bg=self.colors['bg'], fg=self.colors['accent'], 
                font=("DejaVu Sans", 12, "bold")).grid(row=0, column=0, sticky=tk.W)
        
        self.query_text = scrolledtext.ScrolledText(query_input_frame, 
                                                   height=6, 
                                                   bg=self.colors['entry_bg'], 
                                                   fg=self.colors['accent'],
                                                   insertbackground=self.colors['accent'],
                                                   font=("DejaVu Sans", 11),
                                                   relief=tk.FLAT, bd=1)
        self.query_text.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Query buttons
        query_buttons_frame = tk.Frame(query_input_frame, bg=self.colors['bg'])
        query_buttons_frame.grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=(10, 0))
        
        self.execute_query_btn = tk.Button(query_buttons_frame, text="EXECUTE TACTICAL COMMAND", 
                                          command=self.execute_custom_query,
                                          state=tk.DISABLED,
                                          bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                          activebackground=self.colors['button_hover'], 
                                          activeforeground=self.colors['highlight'],
                                          font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1)
        self.execute_query_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # Query results
        query_results_frame = tk.Frame(query_frame, bg=self.colors['bg'])
        query_results_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        query_results_frame.columnconfigure(0, weight=1)
        query_results_frame.rowconfigure(0, weight=1)
        
        tk.Label(query_results_frame, text="TACTICAL INTELLIGENCE FEED:", 
                bg=self.colors['bg'], fg=self.colors['accent'], 
                font=("DejaVu Sans", 12, "bold")).pack(anchor=tk.W)
        
        # Results treeview with improved styling
        results_tree_frame = tk.Frame(query_results_frame, bg=self.colors['bg'], relief=tk.RAISED, bd=1)
        results_tree_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        results_tree_frame.columnconfigure(0, weight=1)
        results_tree_frame.rowconfigure(0, weight=1)
        
        # Configure treeview style (reuse the same style as data editor)
        self.query_results_tree = ttk.Treeview(results_tree_frame, style="Custom.Treeview")
        self.query_results_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbars with enhanced styling
        results_vsb = tk.Scrollbar(results_tree_frame, orient=tk.VERTICAL, 
                                  command=self.query_results_tree.yview,
                                  bg=self.colors['button_bg'], 
                                  troughcolor=self.colors['grid_bg'],
                                  activebackground=self.colors['button_hover'],
                                  highlightbackground=self.colors['button_bg'])
        results_vsb.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        results_hsb = tk.Scrollbar(results_tree_frame, orient=tk.HORIZONTAL, 
                                  command=self.query_results_tree.xview,
                                  bg=self.colors['button_bg'], 
                                  troughcolor=self.colors['grid_bg'],
                                  activebackground=self.colors['button_hover'],
                                  highlightbackground=self.colors['button_bg'])
        results_hsb.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        self.query_results_tree.configure(yscrollcommand=results_vsb.set, xscrollcommand=results_hsb.set)
    
    def create_logs_tab(self):
        """Create the logs tab"""
        logs_frame = tk.Frame(self.notebook, bg=self.colors['bg'])
        self.notebook.add(logs_frame, text="Logs")
        logs_frame.columnconfigure(0, weight=1)
        logs_frame.rowconfigure(0, weight=1)
        
        # Log text area
        self.log_text = scrolledtext.ScrolledText(logs_frame, 
                                                 wrap=tk.WORD, 
                                                 bg=self.colors['grid_bg'], 
                                                 fg=self.colors['accent'],
                                                 insertbackground=self.colors['accent'],
                                                 font=("DejaVu Sans", 11),
                                                 relief=tk.FLAT, bd=1)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Clear logs button
        clear_logs_btn = tk.Button(logs_frame, text="CLEAR TACTICAL LOGS", 
                                  command=self.clear_logs,
                                  bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                  activebackground=self.colors['button_hover'], 
                                  activeforeground=self.colors['highlight'],
                                  font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1)
        clear_logs_btn.grid(row=1, column=0, pady=(10, 0))
    
    def log(self, message, level="info"):
        """Add message to log"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        level_indicator = level.upper()
        formatted_message = f"[{timestamp}] [{level_indicator}] {message}\n"
        
        # Color coding
        if level == "error":
            self.log_text.insert(tk.END, formatted_message, "error")
            self.log_text.tag_config("error", foreground=self.colors['error'])
        elif level == "warning":
            self.log_text.insert(tk.END, formatted_message, "warning")
            self.log_text.tag_config("warning", foreground=self.colors['warning'])
        elif level == "success":
            self.log_text.insert(tk.END, formatted_message, "success")
            self.log_text.tag_config("success", foreground=self.colors['success'])
        else:
            self.log_text.insert(tk.END, formatted_message)
        
        self.log_text.see(tk.END)
    
    def update_time(self):
        """Update the time display"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
    
    def connect_database(self):
        """Connect to the database"""
        # Run connection in separate thread to prevent UI freezing
        thread = threading.Thread(target=self._connect_database_thread, daemon=True)
        thread.start()
    
    def _connect_database_thread(self):
        """Thread function for database connection"""
        # Get connection parameters
        username = self.username_var.get()
        password = self.password_var.get()
        host = self.host_var.get()
        port = self.port_var.get()
        service_name = self.service_var.get()
        
        # Validate inputs
        if not all([username, password, host, port, service_name]):
            self.root.after(0, lambda: messagebox.showerror("Error", "Please fill all connection fields"))
            return
        
        # Update UI to show connecting
        self.root.after(0, lambda: self.update_connection_status("Connecting...", "warning"))
        self.root.after(0, lambda: self.connect_btn.config(state=tk.DISABLED))
        
        # Connect to database
        success, message = self.db_manager.connect(username, password, host, port, service_name)
        
        # Update UI with result
        if success:
            self.root.after(0, lambda: self.on_connected())
            self.root.after(0, lambda: self.log(f"Connected to database: {message}", "success"))
        else:
            self.root.after(0, lambda: self.on_disconnected())
            self.root.after(0, lambda: self.log(f"Connection failed: {message}", "error"))
            self.root.after(0, lambda: messagebox.showerror("Connection Error", message))
    
    def disconnect_database(self):
        """Disconnect from the database"""
        success, message = self.db_manager.disconnect()
        if success:
            self.on_disconnected()
            self.log(message, "success")
        else:
            messagebox.showerror("Disconnection Error", message)
            self.log(f"Disconnection error: {message}", "error")
    
    def on_connected(self):
        """Handle successful connection"""
        self.connected = True
        self.connect_btn.config(state=tk.DISABLED)
        self.disconnect_btn.config(state=tk.NORMAL)
        self.refresh_tables_btn.config(state=tk.NORMAL)
        self.execute_query_btn.config(state=tk.NORMAL)
        self.update_connection_status("Connected to database", "success")
        self.load_tables()
        self.load_table_selector()
        
        # Refresh the procedures, triggers, and functions tabs
        # This would involve recreating the tabs to show the latest data
        self.log("Database connected. Procedures, triggers, and functions are now available.", "success")
    
    def on_disconnected(self):
        """Handle disconnection"""
        self.connected = False
        self.connect_btn.config(state=tk.NORMAL)
        self.disconnect_btn.config(state=tk.DISABLED)
        self.refresh_tables_btn.config(state=tk.DISABLED)
        self.load_data_btn.config(state=tk.DISABLED)
        self.add_record_btn.config(state=tk.DISABLED)
        self.edit_record_btn.config(state=tk.DISABLED)
        self.delete_record_btn.config(state=tk.DISABLED)
        self.execute_query_btn.config(state=tk.DISABLED)
        self.tables_listbox.delete(0, tk.END)
        self.table_selector['values'] = []
        self.clear_table_data()
        self.update_connection_status("Not connected to database", "error")
        self.current_table = None
    
    def update_connection_status(self, message, level="info"):
        """Update connection status label"""
        self.status_var.set(message)
        if level == "success":
            self.status_label.config(fg=self.colors['success'])
        elif level == "warning":
            self.status_label.config(fg=self.colors['warning'])
        elif level == "error":
            self.status_label.config(fg=self.colors['error'])
        else:
            self.status_label.config(fg=self.colors['fg'])
    
    def load_tables(self):
        """Load tables from database"""
        if not self.connected:
            return
        
        # Run in separate thread
        threading.Thread(target=self._load_tables_thread, daemon=True).start()
    
    def refresh_database_objects(self):
        """Refresh all database objects including procedures, triggers, and functions"""
        if not self.connected:
            return
        
        # Refresh tables and views
        self.load_tables()
        
        # Refresh procedures, triggers, and functions
        # We would need to recreate the tabs to show updated information
        # For now, we'll just log that the refresh was requested
        self.log("Refreshed database objects", "info")
    
    def _load_tables_thread(self):
        """Thread function for loading tables and views"""
        self.root.after(0, lambda: self.refresh_tables_btn.config(state=tk.DISABLED))
        self.root.after(0, lambda: self.tables_listbox.delete(0, tk.END))
        self.root.after(0, lambda: self.log("Loading tables and views...", "info"))
        
        success, result = self.db_manager.get_filtered_tables_and_views()
        
        if success:
            objects = result
            self.root.after(0, lambda: self._populate_tables_list(objects))
            # Count tables and views separately
            table_count = sum(1 for obj in objects if obj[1] == 'TABLE')
            view_count = sum(1 for obj in objects if obj[1] == 'VIEW')
            self.root.after(0, lambda: self.log(f"Loaded {table_count} tables and {view_count} views", "success"))
            # Update stats
            self.root.after(0, lambda: self.stats_labels["Tables"].config(text=str(len(objects))))
        else:
            self.root.after(0, lambda: self.log(f"Error loading tables and views: {result}", "error"))
            self.root.after(0, lambda: messagebox.showerror("Error", result))
        
        self.root.after(0, lambda: self.refresh_tables_btn.config(state=tk.NORMAL))
    
    def _populate_tables_list(self, objects):
        """Populate tables listbox with tables and views"""
        for obj_name, obj_type in objects:
            display_text = f"{obj_name} ({obj_type})"
            self.tables_listbox.insert(tk.END, display_text)
    
    def load_table_selector(self):
        """Load tables and views into the combobox selector"""
        if not self.connected:
            return
        
        success, result = self.db_manager.get_filtered_tables_and_views()
        if success:
            objects = [obj[0] for obj in result]  # Just the names
            self.table_selector['values'] = objects
        else:
            self.log(f"Error loading tables and views for selector: {result}", "error")
    
    def on_table_select(self, event):
        """Handle table/view selection from listbox"""
        selection = self.tables_listbox.curselection()
        if selection:
            # Extract just the name (before the type in parentheses)
            display_text = self.tables_listbox.get(selection[0])
            table_name = display_text.split(' (')[0]
            self.selected_table_var.set(table_name)
            self.load_data_btn.config(state=tk.NORMAL)
            # Disable add/edit/delete for views
            if ' (VIEW)' in display_text:
                self.add_record_btn.config(state=tk.DISABLED)
                self.edit_record_btn.config(state=tk.DISABLED)
                self.delete_record_btn.config(state=tk.DISABLED)
            else:
                self.add_record_btn.config(state=tk.NORMAL)
    
    def on_table_selected_from_combo(self, event):
        """Handle table selection from combobox"""
        table_name = self.selected_table_var.get()
        if table_name:
            self.load_data_btn.config(state=tk.NORMAL)
            # Check if it's a view by looking it up in the listbox
            view_found = False
            for i in range(self.tables_listbox.size()):
                display_text = self.tables_listbox.get(i)
                if display_text.startswith(f"{table_name} (") and 'VIEW' in display_text:
                    view_found = True
                    break
            
            # Disable add/edit/delete for views
            if view_found:
                self.add_record_btn.config(state=tk.DISABLED)
                self.edit_record_btn.config(state=tk.DISABLED)
                self.delete_record_btn.config(state=tk.DISABLED)
            else:
                self.add_record_btn.config(state=tk.NORMAL)
            
            # Auto-load data when table is selected
            self.load_table_data()
    
    def load_table_data(self):
        """Load data from selected table"""
        table_name = self.selected_table_var.get()
        if not table_name:
            messagebox.showwarning("Warning", "Please select a table first")
            return
        
        self.current_table = table_name
        
        # Run in separate thread
        threading.Thread(target=self._load_table_data_thread, args=(table_name,), daemon=True).start()
    
    def _load_table_data_thread(self, object_name):
        """Thread function for loading table or view data"""
        self.root.after(0, lambda: self.load_data_btn.config(state=tk.DISABLED))
        self.root.after(0, lambda: self.log(f"Loading data from '{object_name}'...", "info"))
        self.root.after(0, lambda: self.clear_table_data())
        
        # Get column information
        col_success, col_result = self.db_manager.get_object_columns(object_name)
        if col_success:
            self.root.after(0, lambda: setattr(self, 'table_columns', col_result))
        
        success, result = self.db_manager.get_object_data(object_name)
        
        if success:
            columns, rows = result
            self.root.after(0, lambda: self._populate_table_data(columns, rows))
            self.root.after(0, lambda: self.log(f"Loaded {len(rows)} rows from '{object_name}'", "success"))
            # Update stats
            total_records = sum([len(rows) for _ in [object_name]])  # Simplified
            self.root.after(0, lambda: self.stats_labels["Records"].config(text=str(len(rows))))
        else:
            self.root.after(0, lambda: self.log(f"Error loading data: {result}", "error"))
            self.root.after(0, lambda: messagebox.showerror("Error", result))
        
        self.root.after(0, lambda: self.load_data_btn.config(state=tk.NORMAL))
        # Check if it's a view (can't edit views)
        selection = self.tables_listbox.curselection()
        if selection:
            display_text = self.tables_listbox.get(selection[0])
            if ' (VIEW)' not in display_text:
                self.root.after(0, lambda: self.edit_record_btn.config(state=tk.NORMAL))
                self.root.after(0, lambda: self.delete_record_btn.config(state=tk.NORMAL))
            else:
                self.root.after(0, lambda: self.edit_record_btn.config(state=tk.DISABLED))
                self.root.after(0, lambda: self.delete_record_btn.config(state=tk.DISABLED))
    
    def clear_table_data(self):
        """Clear table data display"""
        # Clear treeview
        for item in self.data_tree.get_children():
            self.data_tree.delete(item)
        
        # Clear columns
        for col in self.data_tree["columns"]:
            self.data_tree.heading(col, text="")
        self.data_tree["columns"] = ()
    
    def _populate_table_data(self, columns, rows):
        """Populate table data in treeview with improved handling of long fields"""
        # Clear existing data
        self.clear_table_data()
        
        # Configure columns
        self.data_tree["columns"] = columns
        self.data_tree["show"] = "headings"
        
        # Set column headings and widths with better handling of long content
        for col in columns:
            self.data_tree.heading(col, text=col)
            # Set initial width based on column name length, optimized for military data
            name_width = len(str(col)) * 16  # Increased multiplier for better visual balance
            width = max(min(name_width, 400), 180)  # Wider range: 180-400 pixels for enhanced visibility
            self.data_tree.column(col, width=width, minwidth=150, anchor=tk.W)
        
        # Insert data rows with truncation for long fields and alternating row colors
        for i, row in enumerate(rows):
            # Convert None values to empty strings and truncate long values
            display_row = []
            for val in row:
                if val is None:
                    display_row.append("")
                else:
                    str_val = str(val)
                    # Truncate very long strings to prevent UI issues, but allow more for tactical data
                    if len(str_val) > 150:
                        display_row.append(str_val[:147] + "...")
                    else:
                        display_row.append(str_val)
            
            # Apply alternating row colors
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.data_tree.insert("", tk.END, values=display_row, tags=(tag,))
        
        # Configure row tags for alternating colors
        self.data_tree.tag_configure('evenrow', background=self.colors['grid_row_even'])
        self.data_tree.tag_configure('oddrow', background=self.colors['grid_row_odd'])
    
    def on_tree_select(self, event):
        """Handle selection in data treeview"""
        selection = self.data_tree.selection()
        if selection:
            self.edit_record_btn.config(state=tk.NORMAL)
            self.delete_record_btn.config(state=tk.NORMAL)
        else:
            self.edit_record_btn.config(state=tk.DISABLED)
            self.delete_record_btn.config(state=tk.DISABLED)
    
    def open_add_record_dialog(self):
        """Open dialog to add a new record"""
        table_name = self.selected_table_var.get()
        if not table_name:
            messagebox.showwarning("Warning", "Please select a table first")
            return
        
        # Check if it's a view (can't add to views)
        selection = self.tables_listbox.curselection()
        if selection:
            display_text = self.tables_listbox.get(selection[0])
            if ' (VIEW)' in display_text:
                messagebox.showwarning("Warning", "Cannot add records to views. Please select a table.")
                return
        
        # Get table columns
        success, result = self.db_manager.get_object_columns(table_name)
        if not success:
            messagebox.showerror("Error", result)
            return
        
        columns = result
        AddRecordDialog(self.root, self.db_manager, table_name, columns, self.colors, self.refresh_current_table)
    
    def open_edit_record_dialog(self):
        """Open dialog to edit selected record"""
        table_name = self.selected_table_var.get()
        if not table_name:
            messagebox.showwarning("Warning", "Please select a table first")
            return
        
        # Check if it's a view (can't edit views)
        selection = self.tables_listbox.curselection()
        if selection:
            display_text = self.tables_listbox.get(selection[0])
            if ' (VIEW)' in display_text:
                messagebox.showwarning("Warning", "Cannot edit records in views. Please select a table.")
                return
        
        selection = self.data_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a record to edit")
            return
        
        # Get selected item data
        item = self.data_tree.item(selection[0])
        values = item['values']
        
        # Get table columns
        success, result = self.db_manager.get_object_columns(table_name)
        if not success:
            messagebox.showerror("Error", result)
            return
        
        columns = result
        EditRecordDialog(self.root, self.db_manager, table_name, columns, values, self.colors, self.refresh_current_table)
    
    def delete_selected_record(self):
        """Delete selected record"""
        table_name = self.selected_table_var.get()
        if not table_name:
            messagebox.showwarning("Warning", "Please select a table first")
            return
        
        # Check if it's a view (can't delete from views)
        selection = self.tables_listbox.curselection()
        if selection:
            display_text = self.tables_listbox.get(selection[0])
            if ' (VIEW)' in display_text:
                messagebox.showwarning("Warning", "Cannot delete records from views. Please select a table.")
                return
        
        selection = self.data_tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a record to delete")
            return
        
        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this record?"):
            return
        
        # Get primary key column (assuming first column)
        item = self.data_tree.item(selection[0])
        values = item['values']
        pk_column = self.data_tree["columns"][0]  # First column as PK
        pk_value = values[0]  # First value as PK value
        
        # Delete record
        success, message = self.db_manager.delete_data(table_name, pk_column, pk_value)
        if success:
            self.log(f"Record deleted from {table_name}", "success")
            messagebox.showinfo("Success", message)
            self.refresh_current_table()
        else:
            self.log(f"Error deleting record: {message}", "error")
            messagebox.showerror("Error", message)
    
    def refresh_current_table(self):
        """Refresh the currently loaded table"""
        if self.current_table:
            self.load_table_data()
    
    def execute_custom_query(self):
        """Execute a custom SQL query"""
        query = self.query_text.get("1.0", tk.END).strip()
        if not query:
            messagebox.showwarning("Warning", "Please enter a SQL query")
            return
        
        # Run in separate thread
        threading.Thread(target=self._execute_custom_query_thread, args=(query,), daemon=True).start()
    
    def _execute_custom_query_thread(self, query):
        """Thread function for executing custom query"""
        self.root.after(0, lambda: self.execute_query_btn.config(state=tk.DISABLED))
        self.root.after(0, lambda: self.log(f"Executing query: {query[:50]}...", "info"))
        
        try:
            # Clear previous results
            self.root.after(0, lambda: self.clear_query_results())
            
            # Execute query
            self.db_manager.cursor.execute(query)
            
            # If it's a SELECT query, show results
            if query.strip().upper().startswith("SELECT"):
                columns = [desc[0] for desc in self.db_manager.cursor.description]
                rows = self.db_manager.cursor.fetchall()
                self.root.after(0, lambda: self._populate_query_results(columns, rows))
                self.root.after(0, lambda: self.log(f"Query executed successfully. Returned {len(rows)} rows", "success"))
            else:
                # For INSERT/UPDATE/DELETE, commit and show affected rows
                self.db_manager.connection.commit()
                rowcount = self.db_manager.cursor.rowcount
                self.root.after(0, lambda: self.log(f"Query executed successfully. Affected {rowcount} rows", "success"))
                # Refresh current table if applicable
                self.root.after(0, lambda: self.refresh_current_table())
                
        except oracledb.Error as e:
            self.root.after(0, lambda: self.log(f"Query execution error: {e}", "error"))
            self.root.after(0, lambda: messagebox.showerror("Query Error", str(e)))
        finally:
            self.root.after(0, lambda: self.execute_query_btn.config(state=tk.NORMAL))
    
    def clear_query_results(self):
        """Clear query results display"""
        # Clear treeview
        for item in self.query_results_tree.get_children():
            self.query_results_tree.delete(item)
        
        # Clear columns
        for col in self.query_results_tree["columns"]:
            self.query_results_tree.heading(col, text="")
        self.query_results_tree["columns"] = ()
    
    def _populate_query_results(self, columns, rows):
        """Populate query results in treeview with improved handling of long fields"""
        # Clear existing data
        self.clear_query_results()
        
        # Configure columns
        self.query_results_tree["columns"] = columns
        self.query_results_tree["show"] = "headings"
        
        # Set column headings and widths with better handling of long content
        for col in columns:
            self.query_results_tree.heading(col, text=col)
            # Set initial width based on column name length, optimized for military data
            name_width = len(str(col)) * 16  # Increased multiplier for better visual balance
            width = max(min(name_width, 400), 180)  # Wider range: 180-400 pixels for enhanced visibility
            self.query_results_tree.column(col, width=width, minwidth=150, anchor=tk.W)
        
        # Insert data rows with truncation for long fields and alternating row colors
        for i, row in enumerate(rows):
            # Convert None values to empty strings and truncate long values
            display_row = []
            for val in row:
                if val is None:
                    display_row.append("")
                else:
                    str_val = str(val)
                    # Truncate very long strings to prevent UI issues, but allow more for tactical data
                    if len(str_val) > 150:
                        display_row.append(str_val[:147] + "...")
                    else:
                        display_row.append(str_val)
            
            # Apply alternating row colors
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.query_results_tree.insert("", tk.END, values=display_row, tags=(tag,))
        
        # Configure row tags for alternating colors
        self.query_results_tree.tag_configure('evenrow', background=self.colors['grid_row_even'])
        self.query_results_tree.tag_configure('oddrow', background=self.colors['grid_row_odd'])
    
    def clear_logs(self):
        """Clear the log text area"""
        self.log_text.delete(1.0, tk.END)
    
    def promote_personnel_dialog(self):
        """Dialog for promoting personnel"""
        if not self.connected:
            messagebox.showwarning("Warning", "Please connect to database first")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Promote Personnel")
        dialog.geometry("400x200")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.geometry("+{}+{}".format(
            self.root.winfo_rootx() + 50,
            self.root.winfo_rooty() + 50))
        
        # Variables
        personnel_id_var = tk.StringVar()
        rank_id_var = tk.StringVar()
        
        # Widgets
        tk.Label(dialog, text="Personnel ID:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).pack(pady=(20, 5))
        tk.Entry(dialog, textvariable=personnel_id_var, font=("DejaVu Sans", 11),
                bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                insertbackground=self.colors['fg']).pack(pady=5, padx=20, fill=tk.X)
        
        tk.Label(dialog, text="New Rank ID:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).pack(pady=(10, 5))
        tk.Entry(dialog, textvariable=rank_id_var, font=("DejaVu Sans", 11),
                bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                insertbackground=self.colors['fg']).pack(pady=5, padx=20, fill=tk.X)
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.colors['bg'])
        button_frame.pack(pady=20)
        
        def execute():
            personnel_id = personnel_id_var.get()
            rank_id = rank_id_var.get()
            
            if not personnel_id or not rank_id:
                messagebox.showwarning("Warning", "Please fill all fields")
                return
            
            try:
                rank_id = int(rank_id)
            except ValueError:
                messagebox.showerror("Error", "Rank ID must be a number")
                return
            
            success, message = self.sp_interface.promote_personnel(personnel_id, rank_id)
            if success:
                messagebox.showinfo("Success", message)
                dialog.destroy()
                self.log(f"Promoted personnel {personnel_id} to rank {rank_id}", "success")
            else:
                messagebox.showerror("Error", message)
                self.log(f"Error promoting personnel: {message}", "error")
        
        tk.Button(button_frame, text="Promote", command=execute,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'],
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'],
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.LEFT, padx=5)
    
    def assign_personnel_to_mission_dialog(self):
        """Dialog for assigning personnel to mission"""
        if not self.connected:
            messagebox.showwarning("Warning", "Please connect to database first")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Assign Personnel to Mission")
        dialog.geometry("400x250")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.geometry("+{}+{}".format(
            self.root.winfo_rootx() + 50,
            self.root.winfo_rooty() + 50))
        
        # Variables
        personnel_id_var = tk.StringVar()
        mission_id_var = tk.StringVar()
        role_var = tk.StringVar()
        
        # Widgets
        tk.Label(dialog, text="Personnel ID:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).pack(pady=(20, 5))
        tk.Entry(dialog, textvariable=personnel_id_var, font=("DejaVu Sans", 11),
                bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                insertbackground=self.colors['fg']).pack(pady=5, padx=20, fill=tk.X)
        
        tk.Label(dialog, text="Mission ID:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).pack(pady=(10, 5))
        tk.Entry(dialog, textvariable=mission_id_var, font=("DejaVu Sans", 11),
                bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                insertbackground=self.colors['fg']).pack(pady=5, padx=20, fill=tk.X)
        
        tk.Label(dialog, text="Role (optional):", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).pack(pady=(10, 5))
        tk.Entry(dialog, textvariable=role_var, font=("DejaVu Sans", 11),
                bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                insertbackground=self.colors['fg']).pack(pady=5, padx=20, fill=tk.X)
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.colors['bg'])
        button_frame.pack(pady=20)
        
        def execute():
            personnel_id = personnel_id_var.get()
            mission_id = mission_id_var.get()
            role = role_var.get() if role_var.get() else None
            
            if not personnel_id or not mission_id:
                messagebox.showwarning("Warning", "Please fill required fields")
                return
            
            try:
                mission_id = int(mission_id)
            except ValueError:
                messagebox.showerror("Error", "Mission ID must be a number")
                return
            
            success, message = self.sp_interface.assign_personnel_to_mission(personnel_id, mission_id, role)
            if success:
                messagebox.showinfo("Success", message)
                dialog.destroy()
                self.log(f"Assigned personnel {personnel_id} to mission {mission_id}", "success")
            else:
                messagebox.showerror("Error", message)
                self.log(f"Error assigning personnel to mission: {message}", "error")
        
        tk.Button(button_frame, text="Assign", command=execute,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'],
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'],
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.LEFT, padx=5)
    
    def transfer_personnel_dialog(self):
        """Dialog for transferring personnel"""
        if not self.connected:
            messagebox.showwarning("Warning", "Please connect to database first")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Transfer Personnel")
        dialog.geometry("400x200")
        dialog.configure(bg=self.colors['bg'])
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.geometry("+{}+{}".format(
            self.root.winfo_rootx() + 50,
            self.root.winfo_rooty() + 50))
        
        # Variables
        personnel_id_var = tk.StringVar()
        base_id_var = tk.StringVar()
        
        # Widgets
        tk.Label(dialog, text="Personnel ID:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).pack(pady=(20, 5))
        tk.Entry(dialog, textvariable=personnel_id_var, font=("DejaVu Sans", 11),
                bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                insertbackground=self.colors['fg']).pack(pady=5, padx=20, fill=tk.X)
        
        tk.Label(dialog, text="New Base ID:", bg=self.colors['bg'], fg=self.colors['fg'], 
                font=("DejaVu Sans", 11)).pack(pady=(10, 5))
        tk.Entry(dialog, textvariable=base_id_var, font=("DejaVu Sans", 11),
                bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                insertbackground=self.colors['fg']).pack(pady=5, padx=20, fill=tk.X)
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.colors['bg'])
        button_frame.pack(pady=20)
        
        def execute():
            personnel_id = personnel_id_var.get()
            base_id = base_id_var.get()
            
            if not personnel_id or not base_id:
                messagebox.showwarning("Warning", "Please fill all fields")
                return
            
            success, message = self.sp_interface.transfer_personnel(personnel_id, base_id)
            if success:
                messagebox.showinfo("Success", message)
                dialog.destroy()
                self.log(f"Transferred personnel {personnel_id} to base {base_id}", "success")
            else:
                messagebox.showerror("Error", message)
                self.log(f"Error transferring personnel: {message}", "error")
        
        tk.Button(button_frame, text="Transfer", command=execute,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'],
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'],
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.LEFT, padx=5)
    

    







    def on_closing(self):
        if self.connected:
            self.db_manager.disconnect()
        self.root.destroy()

class AddRecordDialog:
    """Dialog for adding a new record"""
    
    def __init__(self, parent, db_manager, table_name, columns, colors, refresh_callback):
        self.parent = parent
        self.db_manager = db_manager
        self.table_name = table_name
        self.columns = columns
        self.colors = colors
        self.refresh_callback = refresh_callback
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Add Record - {table_name}")
        self.dialog.geometry("600x400")
        self.dialog.configure(bg=colors['bg'])
        self.dialog.resizable(True, True)
        
        # Center dialog
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.entries = {}
        self.create_widgets()
        
        # Wait for dialog to close
        self.parent.wait_window(self.dialog)
    
    def create_widgets(self):
        """Create dialog widgets with proper mouse wheel scrolling"""
        # Title
        title_label = tk.Label(self.dialog, text=f"Add New Record to {self.table_name}", 
                              font=("DejaVu Sans", 12, "bold"), 
                              bg=self.colors['bg'], fg=self.colors['highlight'])
        title_label.pack(pady=(10, 20))
        
        # Canvas and scrollbar for form
        canvas = tk.Canvas(self.dialog, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.dialog, orient="vertical", command=canvas.yview,
                                bg=self.colors['button_bg'], troughcolor=self.colors['frame_bg'])
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind mouse wheel scrolling to both canvas and scrollable frame
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        scrollable_frame.bind("<MouseWheel>", _on_mousewheel)
        
        # Also bind to the dialog window
        self.dialog.bind("<MouseWheel>", _on_mousewheel)
        
        # Create entry fields for each column
        for i, (column_name, data_type, nullable) in enumerate(self.columns):
            field_frame = tk.Frame(scrollable_frame, bg=self.colors['bg'])
            field_frame.pack(fill=tk.X, padx=20, pady=5)
            
            # Column name
            tk.Label(field_frame, text=f"{column_name} ({data_type}):", 
                    bg=self.colors['bg'], fg=self.colors['fg'], 
                    font=("DejaVu Sans", 11)).pack(anchor=tk.W)
            
            # Entry field
            entry = tk.Entry(field_frame, 
                            bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                            insertbackground=self.colors['fg'], font=("DejaVu Sans", 11),
                            relief=tk.FLAT, bd=1)
            entry.pack(fill=tk.X, pady=(5, 0))
            
            self.entries[column_name] = entry
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = tk.Frame(self.dialog, bg=self.colors['bg'])
        button_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Button(button_frame, text="Cancel", 
                 command=self.dialog.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'], 
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.RIGHT, padx=(10, 0))
        
        tk.Button(button_frame, text="Add Record", 
                 command=self.add_record,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'], 
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.RIGHT)
    
    def add_record(self):
        """Add the new record to the database"""
        # Get values from entries
        columns = []
        values = []
        
        for column_name, entry in self.entries.items():
            value = entry.get().strip()
            if value:  # Only include non-empty values
                columns.append(column_name)
                values.append(value)
        
        if not columns:
            messagebox.showwarning("Warning", "Please enter at least one value")
            return
        
        # Insert data
        success, message = self.db_manager.insert_data(self.table_name, columns, values)
        if success:
            messagebox.showinfo("Success", message)
            self.refresh_callback()
            # Clean up mouse wheel bindings before destroying dialog
            self.dialog.unbind("<MouseWheel>")
            # Find and unbind from canvas if it exists
            for child in self.dialog.winfo_children():
                if isinstance(child, tk.Canvas):
                    child.unbind_all("<MouseWheel>")
                    break
            self.dialog.destroy()
        else:
            messagebox.showerror("Error", message)

class EditRecordDialog:
    """Dialog for editing an existing record"""
    
    def __init__(self, parent, db_manager, table_name, columns, values, colors, refresh_callback):
        self.parent = parent
        self.db_manager = db_manager
        self.table_name = table_name
        self.columns = columns
        self.values = values
        self.colors = colors
        self.refresh_callback = refresh_callback
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"Edit Record - {table_name}")
        self.dialog.geometry("600x400")
        self.dialog.configure(bg=colors['bg'])
        self.dialog.resizable(True, True)
        
        # Center dialog
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.entries = {}
        self.create_widgets()
        
        # Wait for dialog to close
        self.parent.wait_window(self.dialog)
    
    def create_widgets(self):
        """Create dialog widgets"""
        # Title
        title_label = tk.Label(self.dialog, text=f"Edit Record in {self.table_name}", 
                              font=("DejaVu Sans", 12, "bold"), 
                              bg=self.colors['bg'], fg=self.colors['highlight'])
        title_label.pack(pady=(10, 20))
        
        # Canvas and scrollbar for form
        canvas = tk.Canvas(self.dialog, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.dialog, orient="vertical", command=canvas.yview,
                                bg=self.colors['button_bg'], troughcolor=self.colors['frame_bg'])
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Create entry fields for each column
        for i, (column_name, data_type, nullable) in enumerate(self.columns):
            field_frame = tk.Frame(scrollable_frame, bg=self.colors['bg'])
            field_frame.pack(fill=tk.X, padx=20, pady=5)
            
            # Column name
            tk.Label(field_frame, text=f"{column_name} ({data_type}):", 
                    bg=self.colors['bg'], fg=self.colors['fg'], 
                    font=("DejaVu Sans", 11)).pack(anchor=tk.W)
            
            # Entry field with existing value
            entry = tk.Entry(field_frame, 
                            bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                            insertbackground=self.colors['fg'], font=("DejaVu Sans", 11),
                            relief=tk.FLAT, bd=1)
            
            # Set existing value if available
            if i < len(self.values):
                entry.insert(0, str(self.values[i]) if self.values[i] is not None else "")
            
            entry.pack(fill=tk.X, pady=(5, 0))
            
            self.entries[column_name] = entry
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = tk.Frame(self.dialog, bg=self.colors['bg'])
        button_frame.pack(fill=tk.X, padx=20, pady=20)
        
        tk.Button(button_frame, text="Cancel", 
                 command=self.dialog.destroy,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'], 
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.RIGHT, padx=(10, 0))
        
        tk.Button(button_frame, text="Update Record", 
                 command=self.update_record,
                 bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                 activebackground=self.colors['button_hover'], 
                 activeforeground=self.colors['highlight'],
                 font=("DejaVu Sans", 11, "bold"), relief=tk.FLAT, bd=1).pack(side=tk.RIGHT)
    
    def update_record(self):
        """Update the record in the database"""
        # Get values from entries
        columns = []
        values = []
        
        for column_name, entry in self.entries.items():
            value = entry.get().strip()
            columns.append(column_name)
            values.append(value if value else None)
        
        # Use first column as condition (assuming it's the primary key)
        condition_column = self.columns[0][0] if self.columns else None
        condition_value = self.values[0] if self.values else None
        
        if not condition_column or condition_value is None:
            messagebox.showerror("Error", "Could not determine primary key for update")
            return
        
        # Update data
        success, message = self.db_manager.update_data(self.table_name, columns, values, condition_column, condition_value)
        if success:
            messagebox.showinfo("Success", message)
            self.refresh_callback()
            # Clean up mouse wheel bindings before destroying dialog
            self.dialog.unbind("<MouseWheel>")
            # Find and unbind from canvas if it exists
            for child in self.dialog.winfo_children():
                if isinstance(child, tk.Canvas):
                    child.unbind_all("<MouseWheel>")
                    break
            self.dialog.destroy()
        else:
            messagebox.showerror("Error", message)

def main():

    root = tk.Tk()
    app = ModernGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main() 