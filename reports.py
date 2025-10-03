import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from tkcalendar import DateEntry  # 🗓️ Requires: pip install tkcalendar


def build_sales_report_tab(frame):
    # --- Filters Frame ---
    filters_frame = tk.LabelFrame(frame, text="Filter Options", padx=10, pady=10)
    filters_frame.pack(pady=10, fill='x', padx=10)

    tk.Label(filters_frame, text="From Date:").grid(row=0, column=0, padx=5, sticky='e')
    entry_from = DateEntry(filters_frame, width=12, background='darkblue',
                           foreground='white', date_pattern='yyyy-MM-dd')
    entry_from.grid(row=0, column=1, padx=5)

    tk.Label(filters_frame, text="To Date:").grid(row=0, column=2, padx=5, sticky='e')
    entry_to = DateEntry(filters_frame, width=12, background='darkblue',
                         foreground='white', date_pattern='yyyy-MM-dd')
    entry_to.grid(row=0, column=3, padx=5)

    tk.Label(filters_frame, text="View:").grid(row=0, column=4, padx=5, sticky='e')
    view_option = ttk.Combobox(filters_frame, values=["Daily", "Monthly"], state="readonly", width=10)
    view_option.current(0)
    view_option.grid(row=0, column=5, padx=5)

    # --- Buttons ---
    btn_frame = tk.Frame(frame)
    btn_frame.pack(pady=5)

    btn_load = tk.Button(btn_frame, text="📊 Load Report")
    btn_load.grid(row=0, column=0, padx=5)

    btn_export_csv = tk.Button(btn_frame, text="📁 Export CSV")
    btn_export_csv.grid(row=0, column=1, padx=5)

    btn_export_pdf = tk.Button(btn_frame, text="🧾 Export PDF")
    btn_export_pdf.grid(row=0, column=2, padx=5)

    # --- Treeview for showing report ---
    columns = ("Date", "Number of Invoices", "Total Sales (₹)")
    tree = ttk.Treeview(frame, columns=columns, show='headings')
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor='center', width=180)
    tree.pack(pady=10, fill='both', expand=True, padx=10)

    # --- Summary labels ---
    summary_frame = tk.Frame(frame)
    summary_frame.pack(pady=5, fill='x')

    label_total_invoices = tk.Label(summary_frame, text="Total Invoices: 0", font=('Arial', 12))
    label_total_invoices.pack(side='left', padx=20)

    label_total_sales = tk.Label(summary_frame, text="Total Sales: ₹0.00", font=('Arial', 12))
    label_total_sales.pack(side='left', padx=20)

    # --- Chart Frame ---
    chart_frame = tk.LabelFrame(frame, text="Sales Chart", padx=10, pady=10)
    chart_frame.pack(pady=10, fill='both', expand=True, padx=10)

    fig, ax = plt.subplots(figsize=(7, 4))
    canvas = FigureCanvasTkAgg(fig, master=chart_frame)
    canvas.get_tk_widget().pack(fill='both', expand=True)

    # --- Load Report ---
    def load_report():
        from_date = entry_from.get().strip()
        to_date = entry_to.get().strip()
        view = view_option.get()

        try:
            dt_from = datetime.strptime(from_date, '%Y-%m-%d')
            dt_to = datetime.strptime(to_date, '%Y-%m-%d')
            if dt_from > dt_to:
                raise ValueError("From date cannot be after To date.")
        except Exception as e:
            messagebox.showerror("Invalid Date", f"Please enter valid dates.\n{e}")
            return

        # --- Query DB ---
        conn = sqlite3.connect("billing_system.db")  # ✅ Correct DB name
        cursor = conn.cursor()

        if view == "Daily":
            query = """
                SELECT date(date) as day, 
                       COUNT(*) as invoice_count, 
                       SUM(total_amount) as total_sales 
                FROM invoices 
                WHERE date(date) BETWEEN ? AND ?
                GROUP BY day ORDER BY day
            """
        else:  # Monthly
            query = """
                SELECT strftime('%Y-%m', date) as month,
                       COUNT(*) as invoice_count,
                       SUM(total_amount) as total_sales
                FROM invoices
                WHERE date(date) BETWEEN ? AND ?
                GROUP BY month ORDER BY month
            """

        cursor.execute(query, (from_date, to_date))
        records = cursor.fetchall()
        conn.close()

        # --- Populate treeview ---
        tree.delete(*tree.get_children())
        total_invoices = 0
        total_sales = 0
        x_vals = []
        y_vals = []

        for row in records:
            label, count, sales = row
            sales = sales or 0
            tree.insert('', 'end', values=(label, count, f"₹ {sales:.2f}"))
            total_invoices += count
            total_sales += sales
            x_vals.append(label)
            y_vals.append(sales)

        label_total_invoices.config(text=f"Total Invoices: {total_invoices}")
        label_total_sales.config(text=f"Total Sales: ₹ {total_sales:.2f}")

        # --- Draw Chart ---
        ax.clear()
        ax.bar(x_vals, y_vals, color='royalblue')
        ax.set_title(f"{view} Sales Report")
        ax.set_ylabel("Sales (₹)")
        ax.set_xlabel("Date" if view == "Daily" else "Month")
        ax.tick_params(axis='x', rotation=45)
        fig.tight_layout()
        canvas.draw()

    btn_load.config(command=load_report)

    # --- Export CSV ---
    def export_csv():
        if not tree.get_children():
            messagebox.showwarning("No Data", "No data to export.")
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".csv",
                                                 filetypes=[("CSV Files", "*.csv")])
        if not file_path:
            return
        try:
            with open(file_path, mode='w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(columns)
                for row in tree.get_children():
                    writer.writerow(tree.item(row)['values'])
            messagebox.showinfo("Exported", f"Report saved to {file_path}")
        except Exception as e:
            messagebox.showerror("Export Failed", str(e))

    btn_export_csv.config(command=export_csv)

    # --- Export PDF (Placeholder) ---
    def export_pdf():
        messagebox.showinfo("Coming Soon", "PDF export will be added soon!")

    btn_export_pdf.config(command=export_pdf)
