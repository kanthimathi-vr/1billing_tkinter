import tkinter as tk
from tkinter import ttk, messagebox
from db import connect_db
from datetime import datetime
from pdf_generator import generate_invoice_pdf

# Predefined courses with fees
courses = {
    "Python Programming": 5000,
    "Data Science": 15000,
    "Web Development": 10000,
    "Graphic Design": 7000,
    "Ethical Hacking": 12000
}

invoice_data = []  # Store selected course and fee

def build_invoice_tab(frame):
    from tkinter import CENTER, TOP

    # --- Heading ---
    heading = tk.Label(
        frame,
        text="Mathi Tech Institute\nStudent Invoice",
        font=('Arial', 20, 'bold'),
        fg='navy',
        pady=20,
        justify='center'
    )
    heading.pack(side=TOP, fill='x')

    # --- Form Frame ---
    form_frame = tk.Frame(frame)
    form_frame.pack(pady=20)

    selected_course = tk.StringVar()
    global tree, entry_student, entry_phone, entry_email, entry_paid

    # Helper: Create input row
    def input_row(row, label, entry_widget):
        tk.Label(form_frame, text=label, font=('Arial', 12), anchor='center', width=20).grid(row=row, column=0, pady=8)
        entry_widget.grid(row=row, column=1, pady=8)
        entry_widget.icursor(0)

    # --- Entry Fields ---
    entry_student = tk.Entry(form_frame, font=('Arial', 12), justify=CENTER, width=40)
    input_row(0, "Student Name", entry_student)

    entry_phone = tk.Entry(form_frame, font=('Arial', 12), justify=CENTER, width=40)
    input_row(1, "Phone", entry_phone)

    entry_email = tk.Entry(form_frame, font=('Arial', 12), justify=CENTER, width=40)
    input_row(2, "Email", entry_email)

    # --- Course Dropdown ---
    tk.Label(form_frame, text="Select Course", font=('Arial', 12), anchor='center', width=20).grid(row=3, column=0, pady=8)
    course_dropdown = ttk.Combobox(
        form_frame, textvariable=selected_course,
        values=list(courses.keys()), state="readonly",
        font=('Arial', 12), width=38, justify=CENTER
    )
    course_dropdown.grid(row=3, column=1, pady=8)

    # --- Amount Paying Now ---
    entry_paid = tk.Entry(form_frame, font=('Arial', 12), justify=CENTER, width=40)
    input_row(4, "Amount Paying Now (₹)", entry_paid)

    # --- Add Course Button ---
    def add_course():
        course = selected_course.get()
        if not course:
            messagebox.showwarning("Select Course", "Please select a course.")
            return

        full_amount = courses[course]
        gst_amount = round(full_amount * 0.18, 2)
        total_amount = full_amount + gst_amount

        try:
            paying_now = float(entry_paid.get())
            if paying_now < 0 or paying_now > total_amount:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Payment", f"Enter valid payment amount (0 to ₹{total_amount})")
            return

        balance = round(total_amount - paying_now, 2)

        invoice_data.clear()
        invoice_data.append({
            'course': course,
            'full_amount': total_amount,
            'paying_now': paying_now,
            'balance': balance,
            'subtotal': full_amount,
            'gst': gst_amount
        })

        tree.delete(*tree.get_children())
        tree.insert('', 'end', values=(
            course,
            f"₹ {total_amount:.2f}",
            f"₹ {paying_now:.2f}",
            f"₹ {balance:.2f}"
        ))

    ttk.Button(form_frame, text="Add Course & Payment", command=add_course, width=30).grid(row=5, column=0, columnspan=2, pady=10)

    # --- Treeview with required columns ---
    columns = ('Course', 'Full Amount (₹)', 'Paying Now (₹)', 'Balance (₹)')
    tree = ttk.Treeview(frame, columns=columns, show='headings', height=3)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor='center', width=150)
    tree.pack(pady=10)

    # --- Save & Generate PDF ---
    def save_invoice():
        if not invoice_data:
            messagebox.showwarning("No Course", "Please add a course and payment first.")
            return

        student = entry_student.get().strip()
        phone = entry_phone.get().strip()
        email = entry_email.get().strip()
        date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        if not student or not phone or not email:
            messagebox.showwarning("Missing Info", "Please fill in all student details.")
            return

        data = invoice_data[0]
        course = data['course']
        subtotal = data['subtotal']
        gst = data['gst']
        total = data['full_amount']
        amount_paid = data['paying_now']
        balance = data['balance']

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO invoices 
            (customer_name, customer_phone, customer_gstin, date, subtotal, gst_total, total_amount, amount_paid, balance_due)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (student, phone, email, date, subtotal, gst, total, amount_paid, balance))
        invoice_id = cursor.lastrowid

        cursor.execute("""
            INSERT INTO invoice_items 
            (invoice_id, item_name, quantity, rate, tax_percent)
            VALUES (?, ?, ?, ?, ?)
        """, (invoice_id, course, 1, subtotal, 18))

        conn.commit()
        conn.close()

        # PDF Generation
        generate_invoice_pdf(
            invoice_id, student, phone, email, date,
            [(course, 1, subtotal, 18, total)],
            subtotal, gst, total, amount_paid, balance
        )

        messagebox.showinfo("Invoice Saved", f"Invoice #{invoice_id} generated successfully.")

        # Reset form
        entry_student.delete(0, tk.END)
        entry_student.focus_set()
        entry_student.icursor(0)

        entry_phone.delete(0, tk.END)
        entry_phone.icursor(0)

        entry_email.delete(0, tk.END)
        entry_email.icursor(0)

        course_dropdown.set('')
        entry_paid.delete(0, tk.END)
        entry_paid.icursor(0)

        invoice_data.clear()
        tree.delete(*tree.get_children())

    ttk.Button(frame, text="Save & Generate PDF", command=save_invoice, width=40).pack(pady=20)
