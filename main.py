import tkinter as tk
from tkinter import ttk
from db import create_tables
import invoice
import reports

# --- Initialize Database ---
create_tables()

# --- Main Application Window ---
root = tk.Tk()
root.title("Billing & Invoice Management System - Mathi Tech")
root.geometry("1000x700")
root.configure(bg="white")

# --- Notebook Tabs ---
tab_control = ttk.Notebook(root)

# Create Tabs
tab_invoice = ttk.Frame(tab_control)
tab_report = ttk.Frame(tab_control)

tab_control.add(tab_invoice, text='🧾 Create Invoice')
tab_control.add(tab_report, text='📊 Sales Report')
tab_control.pack(expand=1, fill="both")

# --- Load Modules into Tabs ---
invoice.build_invoice_tab(tab_invoice)
reports.build_sales_report_tab(tab_report)

# --- Run Application ---
root.mainloop()
