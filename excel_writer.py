import os
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

EXCEL_PATH = "output/receipts.xlsx"

HEADERS = [
    "Vendor Name",
    "Receipt Number",
    "Date",
    "Items",
    "Subtotal",
    "Tax",
    "Total Amount",
    "Currency",
    "Payment Method",
    "Processed At"
]

def get_or_create_workbook():
    """Load existing workbook or create a fresh one with headers."""
    if os.path.exists(EXCEL_PATH):
        wb = load_workbook(EXCEL_PATH)
        ws = wb.active
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "Receipts"

        # Write headers
        for col, header in enumerate(HEADERS, start=1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color="1a1a2e",
                end_color="1a1a2e",
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center")

        # Set column widths
        column_widths = [20, 15, 12, 40, 12, 10, 14, 10, 16, 20]
        for col, width in enumerate(column_widths, start=1):
            ws.column_dimensions[
                ws.cell(row=1, column=col).column_letter
            ].width = width

    return wb, ws


def format_items(items):
    """Convert items array into a readable string for the cell."""
    if not items or items == "unknown":
        return "unknown"
    return " | ".join(
        f"{item.get('description', '?')} ({item.get('amount', '?')})"
        for item in items
    )


def write_receipt(data, processed_at):
    """
    Takes extracted receipt data and writes it
    as a new row in the Excel file.
    """
    try:
        wb, ws = get_or_create_workbook()

        row = [
            data.get("vendor_name", "unknown"),
            data.get("receipt_number", "unknown"),
            data.get("date", "unknown"),
            format_items(data.get("items", [])),
            data.get("subtotal", "unknown"),
            data.get("tax", "unknown"),
            data.get("total_amount", "unknown"),
            data.get("currency", "unknown"),
            data.get("payment_method", "unknown"),
            processed_at,
        ]

        ws.append(row)
        wb.save(EXCEL_PATH)
        print(f"✅ Written to Excel: {data.get('vendor_name', 'unknown')}")
        return True

    except Exception as e:
        print(f"Excel write failed: {e}")
        return False