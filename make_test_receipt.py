from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def create_test_receipt():
    c = canvas.Canvas("inbox/test_receipt.pdf", pagesize=A4)
    
    lines = [
        "============================",
        "     LAGOS PHONE PALACE     ",
        "  14 Computer Village, Ikeja",
        "     Lagos, Nigeria          ",
        "============================",
        "",
        "Receipt No: RCT-20260602-007",
        "Date: 02/06/2026",
        "Time: 12:45 PM",
        "",
        "----------------------------",
        "ITEMS",
        "----------------------------",
        "iPhone Charger USB-C    ₦4,500",
        "Screen Protector x2     ₦2,000",
        "Phone Case (Samsung)    ₦3,500",
        "",
        "----------------------------",
        "Subtotal:              ₦10,000",
        "Tax:                       ₦0",
        "Total:                 ₦10,000",
        "----------------------------",
        "",
        "Payment: POS",
        "Thank you for shopping with us!",
        "============================",
    ]

    y = 750
    for line in lines:
        c.drawString(100, y, line)
        y -= 20

    c.save()
    print("✅ Test receipt created in inbox/")

create_test_receipt()