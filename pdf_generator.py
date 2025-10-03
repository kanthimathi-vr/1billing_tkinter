from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import os

def generate_invoice_pdf(invoice_id, student, phone, email, date,
                         items, subtotal, gst, total, amount_paid=0,
                         balance_due=0, part_payment_mode=False):
    
    # Ensure folder exists
    folder = "invoices"
    os.makedirs(folder, exist_ok=True)

    filename = os.path.join(folder, f"invoice_{invoice_id}.pdf")
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4

    # --- Header ---
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(width / 2, height - 50, "Mathi Tech Institution")
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(width / 2, height - 75, "STUDENT INVOICE")

    # --- Invoice Info ---
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 110, f"Invoice No: {invoice_id}")
    c.drawString(50, height - 130, f"Date: {date}")
    c.drawString(50, height - 150, f"Student Name: {student}")
    c.drawString(50, height - 170, f"Phone: {phone}")
    c.drawString(50, height - 190, f"Email: {email}")

    # --- Table Header ---
    y = height - 230
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Course")
    c.drawString(260, y, "Qty")
    c.drawString(310, y, "Rate (₹)")
    c.drawString(400, y, "GST %")
    c.drawString(480, y, "Amount (₹)")

    c.setFont("Helvetica", 12)
    y -= 20

    # --- Course Items ---
    for item in items:
        course_name, qty, rate, tax_percent, _ = item
        amount = rate * qty
        c.drawString(50, y, course_name)
        c.drawString(260, y, str(qty))
        c.drawString(310, y, f"{rate:.2f}")
        c.drawString(400, y, f"{tax_percent}%")
        c.drawString(480, y, f"{amount:.2f}")
        y -= 20

    # --- Line Separator ---
    y -= 10
    c.line(50, y, 550, y)
    y -= 20

    # --- Payment Details ---
    def label_amount(label, amount):
        nonlocal y
        c.drawString(50, y, label)
        c.drawRightString(550, y, f"₹ {amount:.2f}")
        y -= 20

    if part_payment_mode:
        label_amount("Amount Paid:", amount_paid)
        label_amount("Balance Due:", balance_due)
        c.setFont("Helvetica-Bold", 12)
        status = "Paid" if balance_due == 0 else "Partially Paid"
        c.drawString(50, y, "Payment Status:")
        c.drawRightString(550, y, status)
    else:
        label_amount("Subtotal:", subtotal)
        label_amount("GST (18%):", gst)
        label_amount("Total Amount:", total)
        label_amount("Amount Paid:", amount_paid)
        label_amount("Balance Due:", balance_due)
        c.setFont("Helvetica-Bold", 12)
        status = "Paid" if balance_due == 0 else "Partially Paid"
        c.drawString(50, y, "Payment Status:")
        c.drawRightString(550, y, status)

    # --- Footer ---
    y -= 40
    c.setFont("Helvetica-Oblique", 10)
    c.drawString(50, y, "This is a system-generated invoice.")

    c.save()
    print(f"[✅] Invoice PDF saved: {filename}")
