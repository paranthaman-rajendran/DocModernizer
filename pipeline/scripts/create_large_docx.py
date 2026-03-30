"""
create_large_docx.py
====================
Generates a realistic enterprise-grade Word document (~100+ pages)
for the Order Management System (OMS), covering all documentation layers:
architecture, data model, API, security, deployment, monitoring, and more.

Usage:
    python pipeline/scripts/create_large_docx.py
Output:
    source-docs/order-management-system.docx
"""

from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

def set_cell_bg(cell, hex_color: str):
    """Apply background colour to a table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def add_table(doc, headers: list[str], rows: list[list[str]], col_widths: list[float] | None = None):
    """Add a styled table with a coloured header row."""
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Header row
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = h
        hdr_cells[i].paragraphs[0].runs[0].bold = True
        hdr_cells[i].paragraphs[0].runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        set_cell_bg(hdr_cells[i], "2E75B6")

    # Data rows
    for row_data in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row_data):
            cells[i].text = str(val)

    # Column widths
    if col_widths:
        for row in table.rows:
            for i, cell in enumerate(row.cells):
                cell.width = Inches(col_widths[i])

    doc.add_paragraph()


def add_note(doc, text: str):
    """Add an indented note paragraph."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.4)
    run = p.add_run(f"Note: {text}")
    run.italic = True
    run.font.color.rgb = RGBColor(0x44, 0x44, 0x44)


def add_code(doc, code: str):
    """Add a code block paragraph."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(code)
    run.font.name = "Courier New"
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor(0x1A, 0x1A, 0x2E)


def h1(doc, text): doc.add_heading(text, level=1)
def h2(doc, text): doc.add_heading(text, level=2)
def h3(doc, text): doc.add_heading(text, level=3)
def h4(doc, text): doc.add_heading(text, level=4)
def para(doc, text): doc.add_paragraph(text)
def bullet(doc, text): doc.add_paragraph(text, style="List Bullet")
def numbered(doc, text): doc.add_paragraph(text, style="List Number")
def page_break(doc): doc.add_page_break()


LOREM = (
    "The Order Management System (OMS) is the central backbone of the enterprise commerce "
    "platform, orchestrating the full lifecycle of every customer order from initial placement "
    "through fulfilment, invoicing, and post-sale support. It integrates with over twenty "
    "downstream systems including inventory, warehouse management, payment gateways, logistics "
    "providers, and customer-facing portals. Designed for high availability and horizontal "
    "scalability, the system processes an average of 85,000 orders per day with peak throughput "
    "exceeding 1,200 transactions per second during promotional events."
)

ARCH_PARA = (
    "The architecture follows a microservices pattern, with each bounded context encapsulated "
    "in an independently deployable service. Services communicate asynchronously via Apache Kafka "
    "for event-driven workflows and synchronously via REST/gRPC for real-time queries. All services "
    "are containerised using Docker and orchestrated by Kubernetes running on AWS EKS. A dedicated "
    "API Gateway layer handles authentication, rate limiting, request routing, and observability "
    "across all public-facing endpoints."
)

SECURITY_PARA = (
    "Security is enforced at multiple layers. All inter-service communication is encrypted using "
    "mTLS. External API access requires OAuth 2.0 Bearer tokens issued by the centralised identity "
    "provider (Keycloak). Role-Based Access Control (RBAC) governs what actions each principal "
    "may perform. Sensitive fields such as payment card data are encrypted at rest using AES-256 "
    "and never stored in plain text. All audit events are streamed to an immutable append-only log "
    "retained for a minimum of seven years to satisfy PCI-DSS and SOX compliance requirements."
)

# ─────────────────────────────────────────────────────────────
# Section builders
# ─────────────────────────────────────────────────────────────

def build_cover(doc):
    doc.add_paragraph()
    doc.add_paragraph()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("Order Management System")
    run.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = RGBColor(0x2E, 0x75, 0xB6)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = sub.add_run("Enterprise Technical Documentation")
    r2.font.size = Pt(16)
    r2.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    doc.add_paragraph()
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run("Version 4.2  |  Classification: Internal  |  Last Reviewed: 2026-03-29")
    page_break(doc)


def build_toc_placeholder(doc):
    h1(doc, "Table of Contents")
    para(doc, "[This section would be auto-generated by Word's Table of Contents feature. "
              "Right-click and select 'Update Field' after opening in Microsoft Word.]")
    page_break(doc)


def build_executive_summary(doc):
    h1(doc, "Executive Summary")
    para(doc, LOREM)
    para(doc,
        "This document serves as the authoritative technical reference for all engineering, "
        "operations, and integration teams working with or on the OMS platform. It covers "
        "system architecture, service design, data models, API contracts, security posture, "
        "operational runbooks, and strategic roadmap considerations.")
    para(doc,
        "Key metrics for the current production release (v4.2) are summarised below.")
    add_table(doc,
        ["Metric", "Value", "Notes"],
        [
            ["Daily order volume (avg)", "85,000", "Weekday average"],
            ["Peak TPS", "1,200", "Observed Black Friday 2025"],
            ["System availability SLA", "99.95%", "Measured over trailing 12 months"],
            ["P99 API latency", "< 180 ms", "Excluding downstream payment gateway"],
            ["Active integrations", "23", "Live production integrations"],
            ["Microservices count", "14", "Independently deployable units"],
            ["Data retention period", "7 years", "Regulatory minimum (SOX / PCI-DSS)"],
            ["Supported regions", "4", "US-East, EU-West, AP-Southeast, CA-Central"],
        ],
        col_widths=[2.2, 1.6, 3.0]
    )
    page_break(doc)


def build_system_overview(doc):
    h1(doc, "System Overview")
    h2(doc, "Purpose and Scope")
    para(doc,
        "The OMS is the system of record for all commercial transactions within the enterprise. "
        "It owns the Order aggregate and is the single authoritative source for order state. "
        "No other system may mutate order state directly; all state transitions are initiated "
        "through the OMS API or by consuming well-defined OMS-published domain events.")
    para(doc,
        "The system scope includes: order creation and validation, pricing and tax calculation, "
        "payment authorisation, fulfilment orchestration, shipment tracking, returns and refunds, "
        "invoicing, and customer communication triggers.")

    h2(doc, "Out of Scope")
    para(doc, "The following capabilities are explicitly outside OMS boundaries:")
    for item in [
        "Product catalogue management (owned by the Product Information Service)",
        "Inventory reservation and allocation (owned by the Inventory Service)",
        "Payment processing and settlement (owned by the Payment Gateway Adapter)",
        "Customer identity and authentication (owned by the Identity Provider)",
        "Warehouse pick, pack, and ship operations (owned by the WMS)",
    ]:
        bullet(doc, item)

    h2(doc, "Stakeholders")
    add_table(doc,
        ["Role", "Team", "Primary Interest"],
        [
            ["Product Owner", "Commerce Platform", "Feature roadmap and business rules"],
            ["Engineering Lead", "OMS Squad", "Technical design and delivery"],
            ["Solution Architect", "Enterprise Architecture", "Integration standards and governance"],
            ["Security Engineer", "InfoSec", "Compliance, threat modelling"],
            ["SRE Lead", "Platform Engineering", "Reliability, SLOs, alerting"],
            ["Data Engineer", "Data Platform", "Event schemas, analytics pipelines"],
            ["Integration Lead", "Partner Engineering", "Third-party connector contracts"],
            ["Finance Analyst", "Finance Operations", "Invoicing accuracy, reconciliation"],
        ],
        col_widths=[2.0, 2.0, 3.0]
    )

    h2(doc, "Technology Stack")
    add_table(doc,
        ["Layer", "Technology", "Version", "Justification"],
        [
            ["Primary Language", "Java", "21 LTS", "Strong ecosystem, performance, type safety"],
            ["Secondary Language", "Python", "3.12", "ETL scripts, ML pipelines, tooling"],
            ["Web Framework", "Spring Boot", "3.2", "Industry standard, mature observability"],
            ["API Style", "REST + gRPC", "HTTP/2", "REST for external; gRPC for internal"],
            ["Message Bus", "Apache Kafka", "3.7", "Ordered, durable, high-throughput events"],
            ["Primary DB", "PostgreSQL", "16", "ACID, JSONB support, mature tooling"],
            ["Cache", "Redis", "7.2", "Session, rate-limit counters, ephemeral state"],
            ["Search", "Elasticsearch", "8.13", "Order search, analytics queries"],
            ["Object Store", "AWS S3", "—", "Invoice PDFs, document archive"],
            ["Container Runtime", "Docker", "25", "Consistent build and deployment unit"],
            ["Orchestration", "Kubernetes (EKS)", "1.30", "Auto-scaling, self-healing, GitOps"],
            ["Service Mesh", "Istio", "1.21", "mTLS, traffic management, telemetry"],
            ["CI/CD", "GitHub Actions + ArgoCD", "—", "Git-triggered pipelines + GitOps deploy"],
            ["Secrets", "HashiCorp Vault", "1.16", "Dynamic secrets, PKI, audit trail"],
            ["Observability", "Datadog", "—", "Metrics, traces, logs, dashboards"],
        ],
        col_widths=[1.8, 1.8, 1.0, 2.6]
    )
    page_break(doc)


def build_architecture(doc):
    h1(doc, "Architecture")
    h2(doc, "Architecture Principles")
    para(doc, ARCH_PARA)
    principles = [
        ("Single Responsibility", "Each service owns exactly one bounded context and its data store."),
        ("Event-Driven by Default", "State changes are propagated via domain events; polling is prohibited."),
        ("API-First", "All capabilities are exposed via versioned, documented APIs before implementation begins."),
        ("Fail Fast", "Services validate inputs at the boundary and reject invalid requests immediately."),
        ("Design for Failure", "Every downstream call has a timeout, retry policy, and circuit breaker."),
        ("Observability First", "Every service emits structured logs, metrics, and distributed traces from day one."),
        ("Security by Default", "Zero-trust networking; least-privilege IAM; secrets never in code or config files."),
        ("Immutable Infrastructure", "Servers are never patched in place; new AMIs/images replace old ones."),
    ]
    add_table(doc,
        ["Principle", "Description"],
        [[p, d] for p, d in principles],
        col_widths=[2.2, 4.8]
    )

    h2(doc, "High-Level System Diagram")
    para(doc,
        "[Insert architecture diagram here — recommended tool: draw.io or Miro export. "
        "The diagram should show: API Gateway, all 14 microservices, Kafka cluster, "
        "PostgreSQL instances, Redis clusters, Elasticsearch, S3, and external integrations.]")

    h2(doc, "Service Inventory")
    add_table(doc,
        ["Service", "Language", "Owns", "Exposes", "Consumes Events"],
        [
            ["order-service", "Java", "Order aggregate", "REST + gRPC", "inventory.reserved, payment.captured"],
            ["pricing-service", "Java", "Price rules, promotions", "REST", "catalogue.price_updated"],
            ["tax-service", "Java", "Tax calculation", "REST", "—"],
            ["payment-adapter", "Java", "Payment state", "REST", "order.confirmed"],
            ["inventory-client", "Java", "Reservation state", "gRPC", "order.created"],
            ["fulfilment-service", "Java", "Fulfilment workflow", "REST + gRPC", "order.paid"],
            ["shipment-service", "Java", "Shipment tracking", "REST", "fulfilment.dispatched"],
            ["notification-service", "Python", "Notification dispatch", "REST", "order.*, shipment.*"],
            ["invoice-service", "Java", "Invoice generation", "REST", "order.completed"],
            ["returns-service", "Java", "Returns/RMA workflow", "REST", "order.delivered"],
            ["search-indexer", "Python", "Elasticsearch index", "—", "order.*"],
            ["reporting-service", "Python", "Aggregated reports", "REST", "order.*, invoice.*"],
            ["audit-service", "Java", "Immutable audit log", "REST (read-only)", "all topics"],
            ["gateway-service", "Java", "Auth, routing, rate-limit", "REST (public)", "—"],
        ],
        col_widths=[1.6, 0.9, 1.8, 1.4, 2.0]
    )

    h2(doc, "Communication Patterns")
    h3(doc, "Synchronous (REST / gRPC)")
    para(doc,
        "Synchronous calls are used exclusively for read queries and for operations where the "
        "caller requires an immediate response before proceeding (e.g., pricing calculation during "
        "checkout). All synchronous calls are governed by the following SLOs:")
    add_table(doc,
        ["Operation Type", "Timeout", "Retry Policy", "Circuit Breaker Threshold"],
        [
            ["Read (query)", "500 ms", "3 attempts, exponential backoff", "50% errors in 10 s window"],
            ["Write (command)", "2,000 ms", "1 attempt (idempotency key required)", "25% errors in 10 s window"],
            ["Bulk / batch", "30,000 ms", "1 attempt", "10% errors in 60 s window"],
        ],
        col_widths=[2.0, 1.2, 2.2, 2.4]
    )

    h3(doc, "Asynchronous (Kafka)")
    para(doc,
        "All state-change notifications are published as domain events to Kafka. "
        "Consumers are responsible for idempotent processing. Every event envelope follows "
        "the CloudEvents 1.0 specification.")
    add_table(doc,
        ["Topic", "Producer", "Key Consumers", "Retention", "Partitions"],
        [
            ["order.created", "order-service", "inventory-client, pricing-service, audit-service", "7 days", "32"],
            ["order.confirmed", "order-service", "payment-adapter, notification-service", "7 days", "32"],
            ["order.paid", "order-service", "fulfilment-service, invoice-service", "7 days", "32"],
            ["order.completed", "order-service", "invoice-service, reporting-service", "30 days", "16"],
            ["order.cancelled", "order-service", "inventory-client, notification-service, audit-service", "7 days", "16"],
            ["payment.captured", "payment-adapter", "order-service", "7 days", "32"],
            ["payment.failed", "payment-adapter", "order-service, notification-service", "7 days", "16"],
            ["inventory.reserved", "inventory-client", "order-service", "3 days", "32"],
            ["fulfilment.dispatched", "fulfilment-service", "shipment-service, notification-service", "7 days", "16"],
            ["shipment.delivered", "shipment-service", "order-service, returns-service, notification-service", "30 days", "16"],
        ],
        col_widths=[1.7, 1.5, 2.8, 0.9, 1.0]
    )

    h2(doc, "Deployment Topology")
    para(doc,
        "All services are deployed to Kubernetes. Each service has a dedicated Helm chart stored "
        "in the platform/helm-charts repository. ArgoCD monitors the main branch and synchronises "
        "cluster state automatically. The following environments are maintained:")
    add_table(doc,
        ["Environment", "Purpose", "AWS Region", "Replicas (per service)", "Auto-scaling"],
        [
            ["development", "Local developer testing", "us-east-1", "1", "No"],
            ["integration", "CI pipeline validation", "us-east-1", "1", "No"],
            ["staging", "Pre-production verification", "us-east-1", "2", "No"],
            ["production-us", "US customer traffic", "us-east-1", "3–12", "Yes (HPA)"],
            ["production-eu", "EU customer traffic", "eu-west-1", "3–12", "Yes (HPA)"],
            ["production-ap", "APAC customer traffic", "ap-southeast-1", "2–8", "Yes (HPA)"],
            ["production-ca", "Canada customer traffic", "ca-central-1", "2–6", "Yes (HPA)"],
            ["dr-standby", "Disaster recovery", "us-west-2", "1", "No"],
        ],
        col_widths=[1.6, 2.0, 1.6, 1.6, 1.0]
    )
    page_break(doc)


def build_data_model(doc):
    h1(doc, "Data Model")
    h2(doc, "Overview")
    para(doc,
        "The OMS data model is owned exclusively by the order-service. No other service has "
        "direct database access. All reads by other services go through the OMS REST API or "
        "by consuming domain events from Kafka. The primary data store is PostgreSQL 16 with "
        "separate schemas per bounded context. JSONB columns are used for extensible metadata "
        "and for storing third-party payload snapshots.")

    entities = [
        ("orders", "Root aggregate representing a customer order"),
        ("order_lines", "Individual product line items within an order"),
        ("order_events", "Immutable event log for every state transition"),
        ("addresses", "Shipping and billing address snapshots"),
        ("promotions_applied", "Record of discount codes and promotions applied"),
        ("payment_attempts", "History of all payment authorisation attempts"),
        ("fulfilment_requests", "Outbound fulfilment instruction sent to WMS"),
        ("shipments", "Shipment records linked to fulfilment requests"),
        ("shipment_tracking", "Carrier tracking events per shipment"),
        ("invoices", "Invoice metadata and PDF storage reference"),
        ("credit_notes", "Credit notes issued against invoices"),
        ("returns", "Return merchandise authorisation (RMA) records"),
        ("return_lines", "Individual line items within a return"),
        ("refunds", "Refund records linked to returns or manual adjustments"),
        ("tax_snapshots", "Point-in-time tax calculation results"),
        ("price_snapshots", "Point-in-time pricing snapshots per order line"),
        ("notifications_sent", "Audit of customer communications dispatched"),
        ("tags", "Arbitrary key-value labels for operational tagging"),
    ]
    add_table(doc,
        ["Entity / Table", "Description"],
        entities,
        col_widths=[2.2, 5.0]
    )

    h2(doc, "orders")
    para(doc, "The central table. Each row represents one customer order at a point in time.")
    add_table(doc,
        ["Column", "Type", "Nullable", "Default", "Description"],
        [
            ["id", "UUID", "No", "gen_random_uuid()", "Primary key"],
            ["order_number", "VARCHAR(30)", "No", "generated", "Human-readable reference (e.g. ORD-20260329-00042)"],
            ["customer_id", "UUID", "No", "—", "Foreign key to identity provider customer record"],
            ["status", "order_status", "No", "created", "Current lifecycle state (see Status enum)"],
            ["channel", "VARCHAR(30)", "No", "—", "Sales channel: web, mobile, pos, api, marketplace"],
            ["currency", "CHAR(3)", "No", "—", "ISO 4217 currency code"],
            ["subtotal", "NUMERIC(14,4)", "No", "0", "Sum of line item prices before discounts"],
            ["discount_total", "NUMERIC(14,4)", "No", "0", "Total promotional discounts applied"],
            ["tax_total", "NUMERIC(14,4)", "No", "0", "Total tax calculated at time of order"],
            ["shipping_total", "NUMERIC(14,4)", "No", "0", "Shipping and handling charges"],
            ["grand_total", "NUMERIC(14,4)", "No", "0", "Final payable amount"],
            ["shipping_address_id", "UUID", "No", "—", "FK to addresses"],
            ["billing_address_id", "UUID", "No", "—", "FK to addresses"],
            ["locale", "VARCHAR(10)", "Yes", "NULL", "BCP 47 locale tag (e.g. en-US, de-DE)"],
            ["notes", "TEXT", "Yes", "NULL", "Internal operator notes"],
            ["metadata", "JSONB", "Yes", "'{}'", "Extensible key-value bag for channel-specific data"],
            ["ip_address", "INET", "Yes", "NULL", "Client IP at time of order placement"],
            ["user_agent", "TEXT", "Yes", "NULL", "Browser/app user-agent string"],
            ["created_at", "TIMESTAMPTZ", "No", "now()", "UTC creation timestamp"],
            ["updated_at", "TIMESTAMPTZ", "No", "now()", "Auto-updated on every write"],
            ["completed_at", "TIMESTAMPTZ", "Yes", "NULL", "Timestamp when order reached completed status"],
            ["cancelled_at", "TIMESTAMPTZ", "Yes", "NULL", "Timestamp when order was cancelled"],
            ["version", "INTEGER", "No", "1", "Optimistic locking version counter"],
        ],
        col_widths=[1.8, 1.6, 0.8, 1.6, 3.0]
    )

    h3(doc, "order_status Enum")
    add_table(doc,
        ["Status", "Description", "Allowed Transitions"],
        [
            ["created", "Order placed but not yet confirmed", "confirmed, cancelled"],
            ["confirmed", "Order validated and accepted", "pending_payment, cancelled"],
            ["pending_payment", "Awaiting payment authorisation", "paid, payment_failed, cancelled"],
            ["payment_failed", "Payment declined or errored", "pending_payment, cancelled"],
            ["paid", "Payment successfully captured", "in_fulfilment, cancelled"],
            ["in_fulfilment", "Sent to warehouse for processing", "partially_shipped, shipped, cancelled"],
            ["partially_shipped", "Some lines dispatched", "shipped"],
            ["shipped", "All lines dispatched", "delivered"],
            ["delivered", "Carrier confirmed delivery", "completed, return_requested"],
            ["return_requested", "Customer initiated a return", "return_in_progress"],
            ["return_in_progress", "Return authorised and in transit", "returned"],
            ["returned", "Items received back at warehouse", "refunded, completed"],
            ["refunded", "Refund issued to customer", "completed"],
            ["completed", "Terminal state — order lifecycle closed", "— (terminal)"],
            ["cancelled", "Order cancelled before fulfilment", "— (terminal)"],
        ],
        col_widths=[1.8, 2.6, 2.8]
    )

    h2(doc, "order_lines")
    add_table(doc,
        ["Column", "Type", "Nullable", "Description"],
        [
            ["id", "UUID", "No", "Primary key"],
            ["order_id", "UUID", "No", "FK to orders.id"],
            ["product_id", "UUID", "No", "Reference to Product catalogue (external)"],
            ["sku", "VARCHAR(80)", "No", "Stock-keeping unit at time of order"],
            ["product_name", "VARCHAR(255)", "No", "Snapshot of product name at order time"],
            ["quantity", "INTEGER", "No", "Ordered quantity (minimum 1)"],
            ["unit_price", "NUMERIC(14,4)", "No", "Price per unit at time of order (pre-discount)"],
            ["discount_amount", "NUMERIC(14,4)", "No", "Per-line discount amount"],
            ["tax_amount", "NUMERIC(14,4)", "No", "Per-line tax amount"],
            ["line_total", "NUMERIC(14,4)", "No", "Computed: (unit_price * quantity) - discount + tax"],
            ["status", "line_status", "No", "Line-level fulfilment status"],
            ["weight_kg", "NUMERIC(8,3)", "Yes", "Product weight snapshot for shipping calculation"],
            ["metadata", "JSONB", "Yes", "Custom attributes (e.g. gift wrapping, personalisation)"],
            ["created_at", "TIMESTAMPTZ", "No", "Row creation timestamp"],
        ],
        col_widths=[1.8, 1.6, 0.8, 4.0]
    )

    h2(doc, "payment_attempts")
    add_table(doc,
        ["Column", "Type", "Nullable", "Description"],
        [
            ["id", "UUID", "No", "Primary key"],
            ["order_id", "UUID", "No", "FK to orders.id"],
            ["gateway", "VARCHAR(60)", "No", "Payment gateway used (stripe, adyen, paypal, braintree)"],
            ["gateway_reference", "VARCHAR(120)", "Yes", "Gateway-assigned transaction ID"],
            ["amount", "NUMERIC(14,4)", "No", "Amount submitted for authorisation"],
            ["currency", "CHAR(3)", "No", "ISO 4217 currency"],
            ["method", "VARCHAR(40)", "No", "card, bank_transfer, wallet, bnpl, gift_card"],
            ["card_last4", "CHAR(4)", "Yes", "Last 4 digits (never store full PAN)"],
            ["card_brand", "VARCHAR(20)", "Yes", "visa, mastercard, amex, discover"],
            ["status", "payment_status", "No", "pending, authorised, captured, declined, error, refunded"],
            ["failure_code", "VARCHAR(60)", "Yes", "Gateway-specific decline code"],
            ["failure_message", "TEXT", "Yes", "Human-readable decline message"],
            ["three_ds_status", "VARCHAR(20)", "Yes", "3DS challenge result"],
            ["initiated_at", "TIMESTAMPTZ", "No", "When the attempt was initiated"],
            ["resolved_at", "TIMESTAMPTZ", "Yes", "When a terminal status was received"],
            ["idempotency_key", "VARCHAR(120)", "No", "Unique key for safe retries"],
            ["raw_response", "JSONB", "Yes", "Full gateway response (masked)"],
        ],
        col_widths=[1.8, 1.6, 0.8, 4.0]
    )

    h2(doc, "Database Indexes")
    add_table(doc,
        ["Table", "Index Name", "Columns", "Type", "Reason"],
        [
            ["orders", "idx_orders_customer", "customer_id, created_at DESC", "BTree", "Customer order history queries"],
            ["orders", "idx_orders_status", "status, created_at DESC", "BTree", "Status-based filtering"],
            ["orders", "idx_orders_number", "order_number", "BTree UNIQUE", "Human-readable lookup"],
            ["orders", "idx_orders_created", "created_at DESC", "BTree", "Chronological listing"],
            ["orders", "idx_orders_metadata", "metadata", "GIN", "JSONB key-value search"],
            ["order_lines", "idx_lines_order", "order_id", "BTree", "All lines for an order"],
            ["order_lines", "idx_lines_sku", "sku, created_at DESC", "BTree", "SKU-based analytics"],
            ["payment_attempts", "idx_pay_order", "order_id, initiated_at DESC", "BTree", "Payment history per order"],
            ["payment_attempts", "idx_pay_idempotency", "idempotency_key", "BTree UNIQUE", "Duplicate prevention"],
            ["order_events", "idx_events_order", "order_id, occurred_at ASC", "BTree", "Event timeline per order"],
            ["shipments", "idx_shipments_order", "order_id", "BTree", "Shipments per order"],
            ["shipment_tracking", "idx_tracking_shipment", "shipment_id, event_time DESC", "BTree", "Tracking timeline"],
        ],
        col_widths=[1.4, 1.8, 2.4, 1.2, 2.4]
    )
    page_break(doc)


def build_api_reference(doc):
    h1(doc, "API Reference")
    h2(doc, "General Conventions")
    para(doc,
        "All OMS REST API endpoints conform to the following conventions. Deviations are "
        "documented inline within the relevant endpoint section.")
    add_table(doc,
        ["Convention", "Value"],
        [
            ["Base URL (production)", "https://api.oms.example.com/v4"],
            ["Base URL (staging)", "https://api-staging.oms.example.com/v4"],
            ["Protocol", "HTTPS only (TLS 1.2 minimum, TLS 1.3 preferred)"],
            ["Authentication", "Bearer token (OAuth 2.0) in Authorization header"],
            ["Content-Type", "application/json for all request and response bodies"],
            ["Date format", "ISO 8601 with UTC timezone (e.g. 2026-03-29T14:30:00Z)"],
            ["Pagination", "Cursor-based; parameters: cursor, limit (max 200, default 20)"],
            ["Versioning", "URI path versioning (/v4/). Deprecation notice: 6 months minimum"],
            ["Rate limiting", "1,000 req/min per client_id; headers: X-RateLimit-Remaining"],
            ["Idempotency", "POST / PATCH accept Idempotency-Key header (UUID v4)"],
            ["Error format", "RFC 7807 Problem Details (application/problem+json)"],
            ["Compression", "gzip accepted and returned when Accept-Encoding: gzip is sent"],
        ],
        col_widths=[2.2, 5.0]
    )

    h2(doc, "Authentication")
    h3(doc, "Obtaining a Token")
    para(doc,
        "Tokens are issued by the Keycloak identity provider. Machine-to-machine clients use "
        "the client_credentials grant. User-context calls (e.g. from the customer portal) use "
        "the authorization_code flow with PKCE.")
    add_code(doc, "POST https://auth.example.com/realms/commerce/protocol/openid-connect/token")
    add_code(doc, "Content-Type: application/x-www-form-urlencoded\n\ngrant_type=client_credentials&client_id=<ID>&client_secret=<SECRET>")
    add_table(doc,
        ["Response Field", "Type", "Description"],
        [
            ["access_token", "string", "JWT Bearer token — include in Authorization header"],
            ["expires_in", "integer", "Token lifetime in seconds (typically 3600)"],
            ["token_type", "string", "Always 'Bearer'"],
            ["scope", "string", "Space-delimited list of granted OAuth scopes"],
        ],
        col_widths=[1.8, 0.8, 4.6]
    )

    h2(doc, "Orders")
    endpoints = [
        ("POST",   "/orders",                  "Create a new order"),
        ("GET",    "/orders",                  "List orders (paginated, filterable)"),
        ("GET",    "/orders/{id}",             "Retrieve a single order by ID"),
        ("GET",    "/orders/number/{number}",  "Retrieve a single order by order number"),
        ("PATCH",  "/orders/{id}",             "Update mutable order fields"),
        ("POST",   "/orders/{id}/confirm",     "Confirm a created order"),
        ("POST",   "/orders/{id}/cancel",      "Cancel an order"),
        ("GET",    "/orders/{id}/events",      "Get full event history for an order"),
        ("GET",    "/orders/{id}/lines",       "List all line items"),
        ("POST",   "/orders/{id}/lines",       "Add a line item (pre-confirmation only)"),
        ("DELETE", "/orders/{id}/lines/{lid}", "Remove a line item (pre-confirmation only)"),
        ("GET",    "/orders/{id}/payments",    "List payment attempts"),
        ("GET",    "/orders/{id}/shipments",   "List shipments for an order"),
        ("GET",    "/orders/{id}/invoices",    "List invoices for an order"),
        ("GET",    "/orders/{id}/returns",     "List returns for an order"),
        ("POST",   "/orders/{id}/tags",        "Add or update operational tags"),
        ("DELETE", "/orders/{id}/tags/{key}",  "Remove a tag"),
    ]
    add_table(doc,
        ["Method", "Path", "Description"],
        endpoints,
        col_widths=[0.9, 2.8, 3.5]
    )

    # Detail two endpoints
    h3(doc, "POST /orders — Create Order")
    para(doc, "Creates a new order in created status. Returns the full order object.")
    add_table(doc,
        ["Field", "Type", "Required", "Description"],
        [
            ["customer_id", "UUID", "Yes", "The customer placing the order"],
            ["channel", "string", "Yes", "Sales channel: web | mobile | pos | api | marketplace"],
            ["currency", "string", "Yes", "ISO 4217 code (e.g. USD, GBP, EUR)"],
            ["shipping_address", "Address", "Yes", "See Address object schema"],
            ["billing_address", "Address", "No", "Defaults to shipping_address if omitted"],
            ["lines", "Line[]", "Yes", "Minimum one line item required"],
            ["locale", "string", "No", "BCP 47 locale. Default: en-US"],
            ["notes", "string", "No", "Internal notes (not visible to customer)"],
            ["metadata", "object", "No", "Arbitrary key-value pairs (string values only)"],
            ["idempotency_key", "UUID", "Recommended", "Prevents duplicate order creation on retries"],
        ],
        col_widths=[1.8, 1.0, 1.0, 3.4]
    )
    add_table(doc,
        ["HTTP Status", "Meaning"],
        [
            ["201 Created", "Order successfully created. Body contains full Order object."],
            ["400 Bad Request", "Validation failure. Body contains problem details with field-level errors."],
            ["401 Unauthorized", "Missing or invalid Bearer token."],
            ["409 Conflict", "Idempotency key already used for a different request payload."],
            ["422 Unprocessable Entity", "Business rule violation (e.g. product not purchasable in requested currency)."],
            ["429 Too Many Requests", "Rate limit exceeded. Retry after X-RateLimit-Reset timestamp."],
            ["500 Internal Server Error", "Unexpected server error. Retry with exponential backoff."],
        ],
        col_widths=[1.8, 5.4]
    )

    h3(doc, "GET /orders — List Orders")
    para(doc, "Returns a paginated list of orders matching the supplied filters.")
    add_table(doc,
        ["Query Parameter", "Type", "Description"],
        [
            ["cursor", "string", "Opaque pagination cursor from previous response"],
            ["limit", "integer", "Page size 1–200 (default: 20)"],
            ["customer_id", "UUID", "Filter by customer"],
            ["status", "string", "Filter by order status (comma-separated for multiple)"],
            ["channel", "string", "Filter by sales channel"],
            ["currency", "string", "Filter by currency code"],
            ["created_from", "datetime", "ISO 8601 lower bound for created_at"],
            ["created_to", "datetime", "ISO 8601 upper bound for created_at"],
            ["order_number", "string", "Prefix or exact match search on order_number"],
            ["sort", "string", "Sort field: created_at (default), updated_at, grand_total"],
            ["order", "string", "Sort direction: desc (default) | asc"],
            ["tag", "string", "Filter by tag key=value (e.g. tag=region:EMEA)"],
        ],
        col_widths=[1.8, 0.9, 4.5]
    )

    h2(doc, "Returns")
    return_endpoints = [
        ("POST",   "/returns",                           "Initiate a return (RMA) request"),
        ("GET",    "/returns",                           "List returns (paginated, filterable)"),
        ("GET",    "/returns/{id}",                      "Retrieve a single return"),
        ("POST",   "/returns/{id}/approve",              "Approve a pending return"),
        ("POST",   "/returns/{id}/reject",               "Reject a pending return"),
        ("POST",   "/returns/{id}/receive",              "Mark returned items as received"),
        ("POST",   "/returns/{id}/refund",               "Issue refund against received return"),
        ("GET",    "/returns/{id}/lines",                "List line items in a return"),
    ]
    add_table(doc,
        ["Method", "Path", "Description"],
        return_endpoints,
        col_widths=[0.9, 2.8, 3.5]
    )

    h2(doc, "Webhooks")
    para(doc,
        "The OMS supports outbound webhooks for real-time event notification to registered "
        "external systems. Webhooks are delivered via HTTPS POST with HMAC-SHA256 signatures "
        "in the X-OMS-Signature header.")
    add_table(doc,
        ["Event", "Trigger", "Payload"],
        [
            ["order.created", "New order is placed", "Full Order object"],
            ["order.confirmed", "Order confirmed", "Order id, status, timestamp"],
            ["order.paid", "Payment captured", "Order id, payment_attempt_id, amount"],
            ["order.cancelled", "Order cancelled", "Order id, reason, cancelled_at"],
            ["order.completed", "Order lifecycle closed", "Order id, completed_at"],
            ["shipment.dispatched", "Shipment leaves warehouse", "Shipment id, carrier, tracking_number"],
            ["shipment.delivered", "Carrier confirms delivery", "Shipment id, delivered_at"],
            ["return.requested", "Customer requests return", "Return id, order_id, lines[]"],
            ["return.received", "Warehouse receives returned goods", "Return id, received_at"],
            ["refund.issued", "Refund processed", "Refund id, amount, method"],
            ["invoice.generated", "Invoice PDF ready", "Invoice id, pdf_url, order_id"],
        ],
        col_widths=[1.8, 2.0, 3.4]
    )
    page_break(doc)


def build_security(doc):
    h1(doc, "Security")
    h2(doc, "Security Posture Overview")
    para(doc, SECURITY_PARA)

    h2(doc, "Authentication and Authorisation")
    h3(doc, "OAuth 2.0 Scopes")
    add_table(doc,
        ["Scope", "Description", "Typical Grantee"],
        [
            ["oms:orders:read", "Read any order", "Reporting tools, support agents"],
            ["oms:orders:write", "Create and update orders", "Checkout service, POS app"],
            ["oms:orders:cancel", "Cancel orders", "CS portal, automated cancellation service"],
            ["oms:payments:read", "View payment attempts", "Finance team, reconciliation service"],
            ["oms:returns:write", "Create and manage returns", "CS portal, returns portal"],
            ["oms:invoices:read", "Download invoices", "Finance, customer portal"],
            ["oms:admin", "Full access including config changes", "Platform engineers only"],
            ["oms:webhooks:manage", "Register and manage webhook endpoints", "Integration partners"],
        ],
        col_widths=[2.0, 2.6, 2.4]
    )

    h2(doc, "Threat Model Summary")
    add_table(doc,
        ["Threat", "Category", "Mitigation"],
        [
            ["SQL injection", "Injection", "Parameterised queries via JPA/Hibernate; no dynamic SQL"],
            ["Broken auth", "Authentication", "OAuth 2.0 with short-lived tokens; no API keys in URLs"],
            ["Excessive data exposure", "Authorisation", "Field-level filtering in API layer; PII masked in logs"],
            ["Mass assignment", "Input validation", "Explicit allowlist DTOs; no entity binding from request"],
            ["SSRF via webhooks", "Server-side request", "Egress firewall; domain allowlist for webhook targets"],
            ["Event replay attack", "Integrity", "Event IDs are monotonic UUIDs; duplicates detected and rejected"],
            ["Insider threat", "Access control", "Break-glass procedure; all admin actions in audit log"],
            ["DDoS", "Availability", "AWS Shield Advanced; WAF rules; rate limiting at API Gateway"],
            ["Data exfiltration", "Confidentiality", "VPC-isolated RDS; no public DB endpoints; S3 bucket policies"],
            ["Secrets exposure", "Credential management", "HashiCorp Vault; no secrets in env vars or config files"],
        ],
        col_widths=[2.0, 1.4, 3.8]
    )

    h2(doc, "Data Classification")
    add_table(doc,
        ["Classification", "Examples in OMS", "Handling Requirements"],
        [
            ["Public", "Order statuses, tracking numbers (anonymous)", "No restrictions"],
            ["Internal", "Order IDs, SKUs, fulfilment timestamps", "Internal network only"],
            ["Confidential", "Customer name, email, shipping address", "Encrypted in transit and at rest; access logged"],
            ["Restricted", "Payment card details, bank account numbers", "Never stored in OMS; tokenised reference only"],
            ["Regulated (PII)", "Name, email, address, IP address", "GDPR / CCPA subject rights; deletion on request"],
        ],
        col_widths=[1.6, 2.6, 3.0]
    )
    page_break(doc)


def build_configuration(doc):
    h1(doc, "Configuration")
    h2(doc, "Environment Variables")
    para(doc,
        "All service configuration is managed via environment variables injected at runtime "
        "by Kubernetes ConfigMaps (non-sensitive) and Vault Agent Injector (secrets). "
        "Never set secret values in ConfigMaps or Helm values files.")

    add_table(doc,
        ["Variable", "Required", "Default", "Description"],
        [
            ["SERVER_PORT", "No", "8080", "HTTP listener port"],
            ["DB_HOST", "Yes", "—", "PostgreSQL hostname"],
            ["DB_PORT", "No", "5432", "PostgreSQL port"],
            ["DB_NAME", "Yes", "—", "Database name"],
            ["DB_USER", "Yes", "—", "Database username"],
            ["DB_PASSWORD", "Yes (secret)", "—", "Database password (injected by Vault)"],
            ["DB_POOL_MIN", "No", "5", "Minimum connection pool size"],
            ["DB_POOL_MAX", "No", "50", "Maximum connection pool size"],
            ["KAFKA_BROKERS", "Yes", "—", "Comma-separated Kafka broker list"],
            ["KAFKA_GROUP_ID", "No", "order-service", "Consumer group identifier"],
            ["KAFKA_AUTO_OFFSET_RESET", "No", "earliest", "Offset reset policy: earliest | latest"],
            ["REDIS_HOST", "Yes", "—", "Redis primary hostname"],
            ["REDIS_PORT", "No", "6379", "Redis port"],
            ["REDIS_PASSWORD", "Yes (secret)", "—", "Redis auth password"],
            ["VAULT_ADDR", "Yes", "—", "HashiCorp Vault address"],
            ["VAULT_ROLE", "Yes", "—", "Kubernetes auth role"],
            ["AUTH_JWKS_URI", "Yes", "—", "JWKS endpoint of identity provider"],
            ["AUTH_AUDIENCE", "Yes", "—", "Expected JWT audience claim"],
            ["PAYMENT_ADAPTER_URL", "Yes", "—", "Internal URL of payment-adapter service"],
            ["INVENTORY_CLIENT_URL", "Yes", "—", "Internal URL of inventory-client service"],
            ["FULFILMENT_SERVICE_URL", "Yes", "—", "Internal URL of fulfilment-service"],
            ["NOTIFICATION_SERVICE_URL", "Yes", "—", "Internal URL of notification-service"],
            ["LOG_LEVEL", "No", "INFO", "Log level: DEBUG | INFO | WARN | ERROR"],
            ["TRACING_ENABLED", "No", "true", "Enable distributed tracing via OpenTelemetry"],
            ["OTEL_EXPORTER_ENDPOINT", "No", "—", "OTLP gRPC endpoint for trace export"],
            ["METRICS_ENABLED", "No", "true", "Enable Prometheus metrics endpoint at /actuator/prometheus"],
            ["FEATURE_SPLIT_SHIPMENTS", "No", "false", "Enable partial/split shipment support"],
            ["FEATURE_MULTI_CURRENCY", "No", "true", "Enable multi-currency order placement"],
            ["MAX_LINES_PER_ORDER", "No", "200", "Hard limit on line items per order"],
            ["ORDER_NUMBER_PREFIX", "No", "ORD", "Prefix for generated order numbers"],
        ],
        col_widths=[2.4, 1.0, 1.4, 3.4]
    )
    page_break(doc)


def build_integration_guide(doc):
    h1(doc, "Integration Guide")
    h2(doc, "Overview")
    para(doc,
        "This section provides integration patterns, best practices, and worked examples for "
        "teams connecting external systems to the OMS. All integrations must be reviewed by "
        "the Platform Architecture team before going to production.")

    h2(doc, "Integration Patterns")
    add_table(doc,
        ["Pattern", "When to Use", "Latency", "Consistency"],
        [
            ["Synchronous REST", "Real-time reads, order creation", "Low (< 500 ms)", "Strong"],
            ["Webhook subscription", "React to order state changes", "Near real-time", "At-least-once"],
            ["Kafka consumer", "High-volume event stream processing", "Near real-time", "At-least-once"],
            ["Bulk export (S3)", "Large data backfills, reporting", "Batch (hourly/daily)", "Eventual"],
            ["gRPC streaming", "High-frequency internal service calls", "Very low", "Strong"],
        ],
        col_widths=[2.0, 2.4, 1.4, 1.4]
    )

    h2(doc, "Partner Connector Checklist")
    for item in [
        "Register a dedicated OAuth client in Keycloak with minimum required scopes",
        "Request a rate limit increase if expected volume exceeds 1,000 req/min",
        "Implement exponential backoff with jitter for all retry logic",
        "Store and send Idempotency-Key header on all POST/PATCH requests",
        "Subscribe to relevant webhook events via the /webhooks management API",
        "Verify HMAC-SHA256 signature on every inbound webhook delivery",
        "Implement idempotent webhook handler (webhooks may be delivered more than once)",
        "Configure a dead-letter queue or retry store for failed webhook processing",
        "Test in the staging environment with realistic order volumes before go-live",
        "Provide an on-call contact and escalation path to the OMS Platform team",
    ]:
        numbered(doc, item)

    h2(doc, "Error Handling Best Practices")
    add_table(doc,
        ["Scenario", "Recommended Handling"],
        [
            ["HTTP 400 Bad Request", "Log error details, alert engineering. Do not retry — fix the request."],
            ["HTTP 401 Unauthorized", "Refresh the OAuth token and retry once. If it fails again, alert."],
            ["HTTP 409 Conflict (idempotency)", "The original request succeeded. Use the original response."],
            ["HTTP 422 Unprocessable Entity", "Business rule violation — do not retry. Surface to operator."],
            ["HTTP 429 Too Many Requests", "Back off until X-RateLimit-Reset, then retry."],
            ["HTTP 500 / 503", "Retry with exponential backoff (max 3 attempts). Alert if persistent."],
            ["Webhook delivery failure", "OMS retries up to 5 times with exponential backoff over 24 hours."],
            ["Kafka consumer lag", "Scale consumer replicas; check for deserialization errors in DLQ."],
        ],
        col_widths=[2.4, 4.8]
    )
    page_break(doc)


def build_deployment(doc):
    h1(doc, "Deployment Guide")
    h2(doc, "Prerequisites")
    for item in [
        "kubectl configured with cluster credentials (run: aws eks update-kubeconfig --name oms-prod)",
        "Helm 3.14+ installed",
        "ArgoCD CLI installed and authenticated",
        "AWS CLI configured with deployment IAM role",
        "Access to GitHub repository: example-org/oms-platform",
        "Vault CLI installed and authenticated for secret verification",
    ]:
        bullet(doc, item)

    h2(doc, "Deployment Pipeline")
    add_table(doc,
        ["Stage", "Trigger", "Actions", "Gate"],
        [
            ["Build", "Push to feature branch", "Compile, unit tests, SAST scan, Docker build", "All tests green"],
            ["Integration", "Pull request opened", "Integration tests, API contract tests, DAST scan", "100% pass rate"],
            ["Staging deploy", "Merge to main", "ArgoCD sync to staging cluster", "Automated smoke tests"],
            ["Performance test", "Post staging deploy", "k6 load test (10 min, 500 VUs)", "P99 < 200 ms, error < 0.1%"],
            ["Production deploy", "Manual approval in ArgoCD", "Rolling update with health checks", "All replicas healthy"],
            ["Post-deploy verify", "Automatic", "Synthetic transactions, dashboard check", "Error rate baseline"],
        ],
        col_widths=[1.4, 1.8, 2.8, 1.8]
    )

    h2(doc, "Rollback Procedure")
    para(doc,
        "In the event of a failed production deployment, follow these steps in order:")
    for i, step in enumerate([
        "Identify the issue — check Datadog dashboards, error rate alerts, and pod logs.",
        "If error rate exceeds 1% or P99 latency exceeds 500 ms, initiate rollback immediately.",
        "Execute: argocd app rollback oms-order-service --revision <previous-revision>",
        "Confirm rollback: kubectl rollout status deployment/order-service -n oms",
        "Verify synthetic transactions are passing in the post-deploy monitor.",
        "File a post-incident report within 24 hours using the PIR template.",
    ], 1):
        numbered(doc, step)

    h2(doc, "Health Check Endpoints")
    add_table(doc,
        ["Endpoint", "Purpose", "Expected Response"],
        [
            ["/actuator/health/liveness", "Kubernetes liveness probe", '200 OK {"status":"UP"}'],
            ["/actuator/health/readiness", "Kubernetes readiness probe", '200 OK {"status":"UP"} (includes DB + Kafka checks)'],
            ["/actuator/info", "Build and version info", "200 OK with version, git SHA, build time"],
            ["/actuator/prometheus", "Prometheus metrics scrape", "200 OK with metric exposition"],
        ],
        col_widths=[2.4, 2.0, 2.8]
    )
    page_break(doc)


def build_monitoring(doc):
    h1(doc, "Monitoring and Observability")
    h2(doc, "Key Metrics")
    add_table(doc,
        ["Metric", "Type", "Alert Threshold", "Dashboard"],
        [
            ["order_created_total", "Counter", "—", "Orders Overview"],
            ["order_create_duration_seconds", "Histogram", "P99 > 2 s", "Orders Overview"],
            ["order_status_transitions_total", "Counter", "—", "Order Lifecycle"],
            ["payment_attempt_total", "Counter", "—", "Payments Dashboard"],
            ["payment_success_rate", "Gauge", "< 97%", "Payments Dashboard"],
            ["kafka_consumer_lag", "Gauge", "> 10,000", "Kafka Health"],
            ["db_connection_pool_active", "Gauge", "> 45 (of 50)", "Infrastructure"],
            ["db_query_duration_seconds", "Histogram", "P99 > 500 ms", "Infrastructure"],
            ["http_server_requests_seconds", "Histogram", "P99 > 1 s", "Service Health"],
            ["http_error_rate", "Gauge", "> 1%", "Service Health"],
            ["jvm_memory_used_bytes", "Gauge", "> 90% heap", "JVM Health"],
            ["circuit_breaker_state", "Gauge", "OPEN state", "Dependencies"],
        ],
        col_widths=[2.4, 1.2, 1.8, 1.8]
    )

    h2(doc, "Log Standards")
    para(doc,
        "All services emit structured JSON logs. Every log line includes the following fields:")
    add_table(doc,
        ["Field", "Type", "Description"],
        [
            ["timestamp", "ISO 8601 string", "UTC log time"],
            ["level", "string", "DEBUG | INFO | WARN | ERROR"],
            ["service", "string", "Service name (e.g. order-service)"],
            ["version", "string", "Deployed image tag"],
            ["trace_id", "string", "OpenTelemetry trace ID (W3C format)"],
            ["span_id", "string", "OpenTelemetry span ID"],
            ["order_id", "UUID | null", "Order context if applicable (never log PAN or secrets)"],
            ["customer_id", "UUID | null", "Customer context if applicable"],
            ["message", "string", "Human-readable log message"],
            ["error.type", "string | null", "Exception class name"],
            ["error.message", "string | null", "Exception message"],
            ["error.stack", "string | null", "Stack trace (ERROR level only)"],
            ["duration_ms", "integer | null", "Operation duration where applicable"],
        ],
        col_widths=[1.6, 1.6, 4.0]
    )

    h2(doc, "Alerting Runbook Summary")
    add_table(doc,
        ["Alert Name", "Severity", "First Response Action"],
        [
            ["OMS_ErrorRateHigh", "Critical", "Check recent deployments. Rollback if correlated with deploy."],
            ["OMS_P99LatencyHigh", "High", "Check DB slow query log and Kafka consumer lag."],
            ["OMS_KafkaConsumerLagHigh", "High", "Scale consumer deployment or check for poison messages in DLQ."],
            ["OMS_DBConnectionPoolExhausted", "Critical", "Check for connection leaks; restart pods if needed; page DBA."],
            ["OMS_PaymentSuccessRateLow", "Critical", "Check payment-adapter logs; verify gateway status page."],
            ["OMS_CircuitBreakerOpen", "High", "Identify failing downstream; check its health dashboards."],
            ["OMS_PodCrashLooping", "Critical", "kubectl logs <pod>; check OOMKilled flag; review heap settings."],
            ["OMS_DiskUsageHigh", "Medium", "Check slow WAL archiving; trigger manual vacuum if needed."],
        ],
        col_widths=[2.4, 1.0, 3.8]
    )
    page_break(doc)


def build_error_codes(doc):
    h1(doc, "Error Codes Reference")
    h2(doc, "Standard Error Response Format")
    para(doc,
        "All error responses conform to RFC 7807 Problem Details. "
        "The response body always contains at minimum: type, title, status, detail, and instance.")
    add_code(doc,
        '{\n'
        '  "type": "https://errors.oms.example.com/validation-error",\n'
        '  "title": "Validation Error",\n'
        '  "status": 400,\n'
        '  "detail": "The currency field must be a valid ISO 4217 code.",\n'
        '  "instance": "/v4/orders",\n'
        '  "errors": [\n'
        '    { "field": "currency", "code": "INVALID_CURRENCY", "message": "\'XYZ\' is not a supported currency." }\n'
        '  ]\n'
        '}'
    )

    h2(doc, "Business Error Codes")
    add_table(doc,
        ["Code", "HTTP Status", "Description", "Resolution"],
        [
            ["ORDER_NOT_FOUND", "404", "No order with the supplied ID exists", "Verify ID from order creation response"],
            ["ORDER_IMMUTABLE", "409", "Order is in a terminal state and cannot be modified", "No action — order is complete/cancelled"],
            ["INVALID_STATUS_TRANSITION", "422", "Requested state change is not permitted", "Check allowed transitions in Data Model section"],
            ["INVALID_CURRENCY", "400", "Currency code not supported", "Use a supported ISO 4217 code"],
            ["CUSTOMER_NOT_FOUND", "422", "Supplied customer_id does not exist in the identity provider", "Verify customer_id before creating order"],
            ["LINE_MINIMUM", "400", "Order must contain at least one line item", "Add at least one product line"],
            ["LINE_LIMIT_EXCEEDED", "422", "Order exceeds MAX_LINES_PER_ORDER configuration limit", "Split into multiple orders"],
            ["PRODUCT_NOT_PURCHASABLE", "422", "Product is inactive, discontinued, or restricted in the order currency/region", "Check product catalogue status"],
            ["PRICE_CHANGED", "409", "Product price changed since order was created; re-price required", "Recalculate the order pricing"],
            ["INSUFFICIENT_STOCK", "422", "Inventory reservation failed — insufficient stock", "Reduce quantity or select alternative SKU"],
            ["PAYMENT_DECLINED", "402", "Payment gateway declined the transaction", "See failure_code in payment_attempts"],
            ["PAYMENT_DUPLICATE", "409", "Idempotency key matches existing payment attempt", "Retrieve existing attempt — do not retry"],
            ["RETURN_WINDOW_EXPIRED", "422", "Return requested outside the permitted return window", "Escalate to CS for manual override"],
            ["RETURN_NOT_ELIGIBLE", "422", "Line item is not eligible for return (e.g. digital goods)", "Check product return policy"],
            ["REFUND_EXCEEDS_PAID", "422", "Requested refund amount exceeds total paid amount", "Reduce refund amount"],
            ["WEBHOOK_URL_NOT_ALLOWED", "422", "Webhook target URL not in permitted domain allowlist", "Register domain with OMS platform team"],
            ["RATE_LIMIT_EXCEEDED", "429", "Client has exceeded rate limit quota", "Back off and retry after X-RateLimit-Reset"],
            ["IDEMPOTENCY_MISMATCH", "409", "Idempotency key reused with different request body", "Generate a new idempotency key"],
            ["FEATURE_DISABLED", "403", "Requested feature is not enabled for this tenant", "Contact platform team to enable the feature flag"],
            ["INTERNAL_ERROR", "500", "Unexpected internal service error", "Retry with backoff; raise support ticket if persistent"],
        ],
        col_widths=[2.0, 0.9, 2.4, 2.4]
    )
    page_break(doc)


def build_performance(doc):
    h1(doc, "Performance and Scalability")
    h2(doc, "SLOs")
    add_table(doc,
        ["Endpoint / Operation", "P50", "P95", "P99", "Availability"],
        [
            ["POST /orders", "45 ms", "120 ms", "180 ms", "99.95%"],
            ["GET /orders/{id}", "8 ms", "25 ms", "60 ms", "99.99%"],
            ["GET /orders (list)", "15 ms", "55 ms", "140 ms", "99.99%"],
            ["POST /orders/{id}/confirm", "80 ms", "220 ms", "400 ms", "99.95%"],
            ["POST /orders/{id}/cancel", "30 ms", "90 ms", "160 ms", "99.95%"],
            ["Kafka event publish (order.*)", "< 5 ms", "< 12 ms", "< 30 ms", "99.99%"],
            ["Kafka event consume (payment.*)", "< 50 ms E2E", "< 120 ms", "< 300 ms", "99.95%"],
        ],
        col_widths=[2.8, 0.8, 0.8, 0.8, 1.4]
    )

    h2(doc, "Scaling Strategy")
    add_table(doc,
        ["Dimension", "Strategy", "Trigger"],
        [
            ["Horizontal Pod Autoscaler", "Scale order-service pods 3 → 12", "CPU > 60% or RPS > 300/pod"],
            ["Kafka partitions", "32 partitions on high-volume topics", "Allows up to 32 parallel consumers"],
            ["DB read replicas", "3 read replicas per region", "Route 80% of GET traffic to replicas"],
            ["Redis cluster", "6-node cluster (3 primary + 3 replica)", "Shard by key prefix"],
            ["Connection pool", "50 connections per pod (configurable)", "Limit via DB_POOL_MAX"],
            ["Circuit breaker", "Open at 50% error rate in 10 s window", "Istio + Resilience4j"],
        ],
        col_widths=[2.0, 2.6, 2.6]
    )
    page_break(doc)


def build_runbooks(doc):
    h1(doc, "Operational Runbooks")

    scenarios = [
        (
            "High Error Rate on POST /orders",
            [
                "Check Datadog dashboard: OMS > Service Health > Error Rate.",
                "Identify error type distribution: 4xx vs 5xx.",
                "If predominantly 5xx: check recent deployments in ArgoCD. Rollback if correlated.",
                "Check order-service pod logs: kubectl logs -l app=order-service -n oms --tail=500",
                "Look for database connection errors, Kafka producer failures, or downstream timeouts.",
                "If DB connection pool exhausted: restart pods to release connections, page DBA.",
                "If Kafka producer failing: check broker health in MSK console.",
                "Page the on-call engineer if error rate exceeds 2% for more than 5 minutes.",
            ]
        ),
        (
            "Kafka Consumer Lag Growing",
            [
                "Identify the affected consumer group: check Datadog kafka_consumer_lag metric.",
                "Determine the topic and partition with the highest lag.",
                "Check for poison messages in the consumer logs (deserialization errors).",
                "If poison messages found: move them to the DLQ topic manually using kafka-consumer-groups.sh.",
                "Scale consumer pods if processing is healthy but throughput is insufficient.",
                "kubectl scale deployment fulfilment-service --replicas=6 -n oms",
                "Monitor lag reduction over the next 10 minutes.",
                "If lag does not reduce, escalate to the owning service team.",
            ]
        ),
        (
            "Database Failover Recovery",
            [
                "AWS RDS Multi-AZ failover is automatic. DNS propagation typically takes 60–90 seconds.",
                "Monitor order-service readiness probe — it will fail during failover and recover automatically.",
                "Check active DB connections after recovery: SELECT count(*) FROM pg_stat_activity;",
                "If connection pool is not recovering: rolling restart of order-service pods.",
                "kubectl rollout restart deployment/order-service -n oms",
                "Verify post-failover: run the synthetic order placement test.",
                "Notify the data platform team — they will need to re-point read replicas.",
            ]
        ),
    ]

    for title, steps in scenarios:
        h2(doc, title)
        for step in steps:
            numbered(doc, step)
        doc.add_paragraph()

    page_break(doc)


def build_adr_section(doc):
    h1(doc, "Architecture Decision Records")
    para(doc,
        "This section documents significant architectural decisions made during the design "
        "and evolution of the OMS. Each record captures the context, the decision taken, "
        "and the consequences — both positive and negative.")

    adrs = [
        (
            "ADR-001: PostgreSQL as the Primary Data Store",
            "Accepted",
            "The OMS requires ACID transactions for order state transitions, support for JSONB "
            "metadata, and strong tooling for operational queries and auditing.",
            "PostgreSQL 16 with Multi-AZ RDS shall be the primary data store for all OMS entities.",
            ["ACID guarantees ensure order state consistency.", "JSONB provides flexibility for metadata without schema migrations.", "Mature operational tooling (pgAdmin, pg_stat_statements)."],
            ["Horizontal write scaling requires careful sharding strategy at high volumes.", "RDS Multi-AZ adds cost vs single-AZ."]
        ),
        (
            "ADR-002: Kafka for Domain Event Publishing",
            "Accepted",
            "Multiple downstream services need to react to order state changes. Point-to-point REST "
            "callbacks would create tight coupling and complicate failure handling.",
            "Apache Kafka shall be the message bus for all OMS domain events. Events are at-least-once; "
            "consumers must implement idempotent handlers.",
            ["Decouples producers from consumers.", "Kafka's durable log enables event replay for new consumers.", "Supports high throughput (>1M events/day)."],
            ["Consumers must handle duplicates.", "Kafka cluster adds operational overhead."]
        ),
        (
            "ADR-003: Cursor-Based Pagination for List Endpoints",
            "Accepted",
            "Offset-based pagination degrades at large offsets and produces inconsistent results "
            "when new records are inserted between pages.",
            "All list endpoints use opaque cursor-based pagination. Offset pagination is not supported.",
            ["Consistent results regardless of concurrent writes.", "O(1) query cost regardless of page depth."],
            ["Clients cannot jump to an arbitrary page number.", "Cursor is opaque — no human-readable page index."]
        ),
        (
            "ADR-004: No Direct Database Access by External Services",
            "Accepted",
            "Allowing multiple services to write directly to the orders database creates an implicit "
            "shared database anti-pattern, making schema changes impossible to coordinate safely.",
            "The order-service is the sole writer to the OMS database. All other services interact "
            "via the REST/gRPC API or via Kafka events.",
            ["Clear ownership of the Order aggregate.", "Schema changes can be made without coordinating all consumers.", "Audit trail is centralised."],
            ["Adds API round-trip latency vs direct DB access.", "order-service becomes a potential bottleneck."]
        ),
    ]

    for title, status, context, decision, pros, cons in adrs:
        h2(doc, title)
        add_table(doc, ["Field", "Value"], [["Status", status]], col_widths=[1.5, 5.5])
        h3(doc, "Context")
        para(doc, context)
        h3(doc, "Decision")
        para(doc, decision)
        h3(doc, "Consequences")
        p = doc.add_paragraph()
        p.add_run("Positive:").bold = True
        for item in pros:
            bullet(doc, item)
        p2 = doc.add_paragraph()
        p2.add_run("Negative:").bold = True
        for item in cons:
            bullet(doc, item)
        doc.add_paragraph()

    page_break(doc)


def build_glossary(doc):
    h1(doc, "Glossary")
    terms = [
        ("ADR", "Architecture Decision Record — a short document capturing a significant architectural decision, its context, and consequences."),
        ("BCP 47", "IETF language tag standard used for locale codes (e.g. en-US, de-DE)."),
        ("Bounded Context", "A DDD pattern where a domain model and its language are valid within a specific boundary."),
        ("Circuit Breaker", "A resilience pattern that stops calls to a failing downstream service to allow recovery."),
        ("CloudEvents", "A CNCF specification for describing event data in a common format."),
        ("DDD", "Domain-Driven Design — a software design approach that models software to match business domains."),
        ("DLQ", "Dead Letter Queue — a Kafka topic to which messages that cannot be processed are moved."),
        ("DSAT", "Dynamic Application Security Testing — automated security scanning of running applications."),
        ("EKS", "Elastic Kubernetes Service — managed Kubernetes on AWS."),
        ("HMAC", "Hash-Based Message Authentication Code — used to verify webhook payload integrity."),
        ("HPA", "Horizontal Pod Autoscaler — Kubernetes controller that scales pods based on metrics."),
        ("Idempotency Key", "A unique identifier sent with a request to allow safe retries without duplicate effects."),
        ("ISO 4217", "International standard for currency codes (e.g. USD, EUR, GBP)."),
        ("mTLS", "Mutual TLS — both client and server authenticate each other using certificates."),
        ("OMS", "Order Management System — this system."),
        ("Optimistic Locking", "A concurrency control pattern using a version field to detect conflicting updates."),
        ("PAN", "Primary Account Number — the full payment card number. Never stored by OMS."),
        ("PCI-DSS", "Payment Card Industry Data Security Standard — compliance framework for card data."),
        ("PIR", "Post-Incident Report — a blameless document analysing the cause and remediation of an incident."),
        ("PKCE", "Proof Key for Code Exchange — OAuth 2.0 extension preventing authorisation code interception."),
        ("RMA", "Return Merchandise Authorisation — the process of approving and tracking a customer return."),
        ("SAST", "Static Application Security Testing — analysis of source code for vulnerabilities."),
        ("SKU", "Stock-Keeping Unit — a unique identifier for a product variant."),
        ("SLO", "Service Level Objective — a measurable target for service reliability or performance."),
        ("SOX", "Sarbanes-Oxley Act — US legislation requiring accurate financial records and audit trails."),
        ("TPS", "Transactions Per Second — a measure of system throughput."),
        ("VPC", "Virtual Private Cloud — an isolated network environment within AWS."),
        ("WAF", "Web Application Firewall — a security layer that filters and monitors HTTP traffic."),
        ("WMS", "Warehouse Management System — manages physical stock and fulfilment operations."),
    ]
    add_table(doc,
        ["Term", "Definition"],
        terms,
        col_widths=[1.4, 5.8]
    )
    page_break(doc)


def build_appendix(doc):
    h1(doc, "Appendix A — Supported Currencies")
    para(doc, "The following ISO 4217 currency codes are supported in production as of v4.2.")
    currencies = [
        ["USD", "US Dollar", "Yes", "Stripe, Adyen, PayPal"],
        ["EUR", "Euro", "Yes", "Stripe, Adyen"],
        ["GBP", "British Pound Sterling", "Yes", "Stripe, Adyen"],
        ["CAD", "Canadian Dollar", "Yes", "Stripe, Adyen"],
        ["AUD", "Australian Dollar", "Yes", "Stripe, Adyen"],
        ["SGD", "Singapore Dollar", "Yes", "Adyen"],
        ["JPY", "Japanese Yen", "Yes", "Adyen"],
        ["CHF", "Swiss Franc", "Yes", "Stripe, Adyen"],
        ["SEK", "Swedish Krona", "Yes", "Stripe, Adyen"],
        ["NOK", "Norwegian Krone", "Yes", "Stripe, Adyen"],
        ["DKK", "Danish Krone", "Yes", "Stripe, Adyen"],
        ["NZD", "New Zealand Dollar", "Yes", "Stripe"],
        ["HKD", "Hong Kong Dollar", "Yes", "Adyen"],
        ["MXN", "Mexican Peso", "No", "Adyen (coming Q3 2026)"],
        ["BRL", "Brazilian Real", "No", "Planned Q4 2026"],
    ]
    add_table(doc,
        ["Code", "Name", "Live", "Supported Gateways"],
        currencies,
        col_widths=[0.8, 2.0, 0.7, 3.5]
    )

    h1(doc, "Appendix B — Kafka Topic Schema Registry")
    para(doc,
        "All OMS Kafka topics use Avro schemas registered in the Confluent Schema Registry at "
        "https://schema-registry.internal.example.com. Consumers must use the Schema Registry "
        "deserializer — raw JSON consumers will fail.")
    add_table(doc,
        ["Topic", "Schema Name", "Version", "Compatibility"],
        [
            ["order.created", "OrderCreatedEvent", "7", "BACKWARD"],
            ["order.confirmed", "OrderConfirmedEvent", "4", "BACKWARD"],
            ["order.paid", "OrderPaidEvent", "5", "BACKWARD"],
            ["order.completed", "OrderCompletedEvent", "3", "FULL"],
            ["order.cancelled", "OrderCancelledEvent", "4", "BACKWARD"],
            ["payment.captured", "PaymentCapturedEvent", "6", "BACKWARD"],
            ["payment.failed", "PaymentFailedEvent", "4", "BACKWARD"],
            ["fulfilment.dispatched", "FulfilmentDispatchedEvent", "3", "BACKWARD"],
            ["shipment.delivered", "ShipmentDeliveredEvent", "2", "BACKWARD"],
        ],
        col_widths=[2.0, 2.0, 0.9, 1.4]
    )

    h1(doc, "Appendix C — Change Log")
    add_table(doc,
        ["Version", "Date", "Author", "Summary of Changes"],
        [
            ["4.2", "2026-03-29", "Platform Team", "Added multi-currency support; updated Kafka schema versions; new ADR-004"],
            ["4.1", "2025-12-15", "Platform Team", "Split shipment support (feature flag); APAC region deployment; ADR-003 update"],
            ["4.0", "2025-09-01", "Platform Team", "Major rewrite: Spring Boot 3.2; Java 21; PostgreSQL 16; cursor pagination"],
            ["3.5", "2025-05-20", "Commerce Team", "Returns and refunds API; credit note support"],
            ["3.4", "2025-02-10", "Commerce Team", "Webhook management API; HMAC signature validation"],
            ["3.3", "2024-11-01", "Commerce Team", "Elasticsearch order search; reporting service integration"],
            ["3.2", "2024-08-15", "Commerce Team", "Tax service integration; tax_snapshots table"],
            ["3.1", "2024-05-30", "Commerce Team", "Payment retry logic; payment_attempts history"],
            ["3.0", "2024-02-01", "Platform Team", "Microservices split from monolith; Kafka event bus introduced"],
            ["2.x", "2022–2023", "Legacy Team", "Monolithic Rails application (archived)"],
        ],
        col_widths=[0.8, 1.2, 1.6, 4.0]
    )


# ─────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────

def main():
    doc = Document()

    # Page margins — 1 inch all sides
    for section in doc.sections:
        section.top_margin    = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin   = Inches(1)
        section.right_margin  = Inches(1)

    print("Building document sections...")
    build_cover(doc)
    print("  [1/15] Cover page")
    build_toc_placeholder(doc)
    print("  [2/15] Table of contents")
    build_executive_summary(doc)
    print("  [3/15] Executive summary")
    build_system_overview(doc)
    print("  [4/15] System overview")
    build_architecture(doc)
    print("  [5/15] Architecture")
    build_data_model(doc)
    print("  [6/15] Data model")
    build_api_reference(doc)
    print("  [7/15] API reference")
    build_security(doc)
    print("  [8/15] Security")
    build_configuration(doc)
    print("  [9/15] Configuration")
    build_integration_guide(doc)
    print(" [10/15] Integration guide")
    build_deployment(doc)
    print(" [11/15] Deployment guide")
    build_monitoring(doc)
    print(" [12/15] Monitoring")
    build_error_codes(doc)
    print(" [13/15] Error codes")
    build_performance(doc)
    print(" [14/15] Performance")
    build_runbooks(doc)
    print(" [15/15] Runbooks")
    build_adr_section(doc)
    print(" [16/16] ADRs")
    build_glossary(doc)
    print(" [17/17] Glossary")
    build_appendix(doc)
    print(" [18/18] Appendices")

    output = Path("source-docs/order-management-system.docx")
    output.parent.mkdir(exist_ok=True)
    doc.save(str(output))
    print(f"\nDocument saved: {output}")

    # Rough page count estimate
    para_count = len(doc.paragraphs)
    table_count = len(doc.tables)
    print(f"Paragraphs: {para_count} | Tables: {table_count}")
    print("Estimated pages: 100+ (open in Word to confirm exact count)")


if __name__ == "__main__":
    main()
