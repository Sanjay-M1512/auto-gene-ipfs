from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from PIL import Image
import qrcode
from textwrap import wrap
import os

TEMPLATE_PATH = "certificate-template.jpg"

def create_certificate(data):

    # ---------- Generate dynamic filename ----------
    safe_name = data["name"].replace(" ", "_")
    safe_trade = data["trade"].replace(" ", "_")
    output_file = f"{safe_name}_{safe_trade}.pdf"
    # ------------------------------------------------

    # ---- Generate QR Code ----
    qr = qrcode.make(data["qr_link"])
    qr_file = "qr_temp.png"
    qr.save(qr_file)

    # ---- Create PDF ----
    c = canvas.Canvas(output_file, pagesize=A4)
    width, height = A4

    # Background + QR
    c.drawImage(TEMPLATE_PATH, 0, 0, width=width, height=height)
    c.drawImage(qr_file, 50, 100, width=120, height=120)

    # Font
    c.setFont("Helvetica-Bold", 14)

    left_x = 150
    right_x = 350

    y = height - 260
    spacing = 30

    # All fields
    fields = [
        ("Name", data["name"]),
        ("Mother Name", data["mother_name"]),
        ("Father Name", data["father_name"]),
        ("Date of Birth", data["dob"]),
        ("Registration No", data["registration"]),
        ("Trade", data["trade"]),
        ("Sector", data["sector"], True),
        ("Training From", data["training_from"]),
        ("Training To", data["training_to"]),
        ("Percentage", data["percentage"]),
        ("Place of Issue", data["place"]),
        ("Date of Issue", data["issue_date"]),
    ]

    # ---- Draw Text Rows ----
    for field in fields:
        label = field[0]
        value = field[1]

        # Field has wrapping (Sector)
        if len(field) == 3:
            lines = wrap(value, 35)
            c.drawString(left_x, y, f"{label}:")
            c.drawString(right_x, y, lines[0])
            y -= spacing

            if len(lines) > 1:
                c.drawString(right_x, y, lines[1])
                y -= spacing

        else:
            c.drawString(left_x, y, f"{label}:")
            c.drawString(right_x, y, value)
            y -= spacing

    # ---- Save the PDF ----
    c.save()

    # Return absolute full path
    return os.path.abspath(output_file)
