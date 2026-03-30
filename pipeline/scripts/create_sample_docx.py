"""
create_sample_docx.py
Creates a sample Word document to demonstrate the docx_to_kb pipeline.

Usage:
    python pipeline/scripts/create_sample_docx.py
"""

from pathlib import Path
from docx import Document
from docx.shared import Pt


def create_sample():
    doc = Document()

    # Title / H1 sections
    doc.add_heading("Payment Service", level=1)
    doc.add_paragraph(
        "The Payment Service handles all financial transactions across the platform. "
        "It is owned by the Payments Team and serves the checkout, subscription, and refund flows."
    )

    doc.add_heading("Architecture", level=1)
    doc.add_paragraph(
        "The service is built on Python/FastAPI and communicates via REST and Kafka events."
    )
    doc.add_heading("Key Components", level=2)
    doc.add_paragraph("API Gateway — receives and validates incoming payment requests.")
    doc.add_paragraph("Transaction Engine — processes charges and updates ledger.")
    doc.add_paragraph("Event Publisher — emits payment.completed and payment.failed Kafka events.")

    # Table
    doc.add_heading("Tech Stack", level=2)
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "Layer"
    hdr[1].text = "Technology"
    hdr[2].text = "Version"
    rows = [
        ("Language", "Python", "3.12"),
        ("Framework", "FastAPI", "0.115"),
        ("Database", "PostgreSQL", "16"),
        ("Message Bus", "Kafka", "3.7"),
    ]
    for layer, tech, ver in rows:
        row = table.add_row().cells
        row[0].text = layer
        row[1].text = tech
        row[2].text = ver

    doc.add_heading("Data Model", level=1)
    doc.add_paragraph(
        "The core entity is the Transaction record, which captures every payment attempt."
    )

    doc.add_heading("Transaction", level=2)
    t2 = doc.add_table(rows=1, cols=3)
    t2.style = "Table Grid"
    h2 = t2.rows[0].cells
    h2[0].text = "Field"
    h2[1].text = "Type"
    h2[2].text = "Description"
    fields = [
        ("id", "UUID", "Primary key"),
        ("amount", "DECIMAL(12,2)", "Transaction amount"),
        ("currency", "CHAR(3)", "ISO 4217 currency code"),
        ("status", "ENUM", "pending | completed | failed | refunded"),
        ("created_at", "TIMESTAMPTZ", "UTC creation timestamp"),
    ]
    for name, typ, desc in fields:
        r = t2.add_row().cells
        r[0].text = name
        r[1].text = typ
        r[2].text = desc

    doc.add_heading("API Reference", level=1)
    doc.add_paragraph("All endpoints require Bearer token authentication.")

    doc.add_heading("POST /transactions", level=2)
    doc.add_paragraph("Creates a new payment transaction.")

    para = doc.add_paragraph()
    run = para.add_run("Request Body Fields:")
    run.bold = True

    for item in ["amount (required) — decimal charge amount", "currency (required) — ISO 4217 code", "customer_id (required) — UUID of the customer"]:
        p = doc.add_paragraph(item, style="List Bullet")

    doc.add_heading("GET /transactions/{id}", level=2)
    doc.add_paragraph("Returns the full transaction record for the given ID.")

    output = Path("source-docs/payment-service-sample.docx")
    output.parent.mkdir(exist_ok=True)
    doc.save(str(output))
    print(f"Sample document created: {output}")


if __name__ == "__main__":
    create_sample()
