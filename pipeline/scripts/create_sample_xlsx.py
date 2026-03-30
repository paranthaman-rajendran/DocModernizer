"""
create_sample_xlsx.py
Creates a sample Excel workbook with 7 sheets to demonstrate the xlsx_to_kb pipeline.

Each sheet exercises different content patterns:
  - Bold section headings (render as ## in Markdown)
  - Multi-column data tables
  - Single-column descriptive text
  - Mixed blocks: heading above a table
  - Blank-row block separators
  - Merged cells

Usage:
    python pipeline/scripts/create_sample_xlsx.py
"""

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


# ---------------------------------------------------------------------------
# Style helpers
# ---------------------------------------------------------------------------

HEADER_FONT   = Font(name="Arial", bold=True, color="FFFFFF", size=11)
HEADER_FILL   = PatternFill("solid", start_color="1F4E79")   # dark blue
HEADING_FONT  = Font(name="Arial", bold=True, size=12)
SUBHEAD_FONT  = Font(name="Arial", bold=True, size=11)
BODY_FONT     = Font(name="Arial", size=10)
THIN_BORDER   = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"),  bottom=Side(style="thin"),
)
CENTER = Alignment(horizontal="center", vertical="center")
WRAP   = Alignment(wrap_text=True, vertical="top")


def _set(ws, row, col, value, font=None, fill=None, alignment=None, border=None):
    cell = ws.cell(row=row, column=col, value=value)
    if font:      cell.font      = font
    if fill:      cell.fill      = fill
    if alignment: cell.alignment = alignment
    if border:    cell.border    = border
    return cell


def _heading(ws, row, col, text):
    _set(ws, row, col, text, font=HEADING_FONT)


def _subheading(ws, row, col, text):
    _set(ws, row, col, text, font=SUBHEAD_FONT)


def _table_header(ws, row, cols: list):
    for i, label in enumerate(cols, start=1):
        _set(ws, row, i, label, font=HEADER_FONT, fill=HEADER_FILL,
             alignment=CENTER, border=THIN_BORDER)


def _table_row(ws, row, values: list):
    for i, val in enumerate(values, start=1):
        _set(ws, row, i, val, font=BODY_FONT, alignment=WRAP, border=THIN_BORDER)


def _col_widths(ws, widths: list):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


# ---------------------------------------------------------------------------
# Sheet 1 — Overview
# ---------------------------------------------------------------------------

def sheet_overview(wb):
    ws = wb.active
    ws.title = "Overview"

    r = 1
    _heading(ws, r, 1, "Order Management System — Legacy Configuration Workbook")
    ws.merge_cells(f"A{r}:F{r}")
    ws.cell(r, 1).alignment = CENTER

    r += 2
    _set(ws, r, 1,
         "This workbook contains the legacy functional specification and configuration for the "
         "Order Management System (OMS). Each sheet covers a distinct domain. Use xlsx_to_kb.py "
         "to convert all sheets into Markdown files for the knowledge base.",
         font=BODY_FONT, alignment=WRAP)
    ws.merge_cells(f"A{r}:F{r}")
    ws.row_dimensions[r].height = 48

    r += 2
    _heading(ws, r, 1, "Sheet Directory")
    r += 1
    _table_header(ws, r, ["Sheet", "Domain", "Owner", "Status", "Last Updated", "Notes"])
    r += 1
    rows = [
        ("Overview",        "General",      "Platform Team",  "Current",    "2026-03-30", "This sheet"),
        ("API Endpoints",   "Integration",  "Backend Team",   "Current",    "2026-03-28", "REST endpoints"),
        ("Data Dictionary", "Data",         "Data Team",      "Current",    "2026-03-25", "Field definitions"),
        ("Business Rules",  "Logic",        "Product Team",   "Review",     "2026-03-20", "Needs sign-off"),
        ("Configuration",   "Infra",        "DevOps Team",    "Current",    "2026-03-29", "Env vars & flags"),
        ("Error Codes",     "Support",      "Backend Team",   "Current",    "2026-03-15", "Error catalogue"),
        ("Change Log",      "Governance",   "Platform Team",  "Current",    "2026-03-30", "Version history"),
    ]
    for vals in rows:
        _table_row(ws, r, list(vals))
        r += 1

    r += 1
    _heading(ws, r, 1, "System Summary")
    r += 1
    summary = [
        ("System Name",       "Order Management System (OMS)"),
        ("Version",           "4.2.1"),
        ("Primary Language",  "Java 21 / Spring Boot 3"),
        ("Database",          "PostgreSQL 16"),
        ("Message Broker",    "Apache Kafka 3.7"),
        ("Deployment Target", "Kubernetes (AWS EKS)"),
        ("SLA",               "99.9% uptime, p99 latency < 200 ms"),
    ]
    _table_header(ws, r, ["Property", "Value"])
    r += 1
    for k, v in summary:
        _table_row(ws, r, [k, v])
        r += 1

    _col_widths(ws, [22, 30, 18, 12, 16, 26])


# ---------------------------------------------------------------------------
# Sheet 2 — API Endpoints
# ---------------------------------------------------------------------------

def sheet_api_endpoints(wb):
    ws = wb.create_sheet("API Endpoints")

    r = 1
    _heading(ws, r, 1, "REST API Endpoints")
    r += 2

    _set(ws, r, 1,
         "All endpoints are prefixed with /api/v1. Authentication via Bearer token (OAuth 2.0). "
         "Rate limit: 1000 req/min per client. Responses are JSON.",
         font=BODY_FONT, alignment=WRAP)
    ws.merge_cells(f"A{r}:G{r}")
    ws.row_dimensions[r].height = 36
    r += 2

    _subheading(ws, r, 1, "Order Endpoints")
    r += 1
    _table_header(ws, r, ["Method", "Path", "Description", "Auth Required", "Request Body", "Response", "Notes"])
    r += 1
    order_eps = [
        ("POST",   "/orders",              "Create a new order",               "Yes", "OrderRequest",  "201 OrderResponse", "Triggers order.created event"),
        ("GET",    "/orders/{id}",         "Fetch order by ID",                "Yes", "—",             "200 OrderResponse", ""),
        ("GET",    "/orders",              "List orders with filters",         "Yes", "—",             "200 OrderPage",     "Supports ?status, ?from, ?to"),
        ("PATCH",  "/orders/{id}/status",  "Update order status",              "Yes", "StatusRequest", "200 OrderResponse", "Allowed transitions only"),
        ("DELETE", "/orders/{id}",         "Cancel an order",                  "Yes", "—",             "204 No Content",    "Soft-delete; sets status=CANCELLED"),
    ]
    for row in order_eps:
        _table_row(ws, r, list(row))
        r += 1

    r += 1
    _subheading(ws, r, 1, "Fulfilment Endpoints")
    r += 1
    _table_header(ws, r, ["Method", "Path", "Description", "Auth Required", "Request Body", "Response", "Notes"])
    r += 1
    ful_eps = [
        ("POST",  "/fulfilments",          "Trigger fulfilment for an order",  "Yes", "FulfilRequest", "202 Accepted",      "Async; webhook on completion"),
        ("GET",   "/fulfilments/{id}",     "Get fulfilment status",            "Yes", "—",             "200 FulfilResponse",""),
        ("POST",  "/fulfilments/{id}/retry","Retry failed fulfilment",         "Yes", "—",             "202 Accepted",      "Max 3 retries"),
    ]
    for row in ful_eps:
        _table_row(ws, r, list(row))
        r += 1

    r += 1
    _subheading(ws, r, 1, "Webhook Events")
    r += 1
    _table_header(ws, r, ["Event Name", "Trigger", "Payload Schema", "Retry Policy"])
    r += 1
    events = [
        ("order.created",      "New order accepted",           "OrderEvent v2",      "3 retries, exponential backoff"),
        ("order.status_changed","Status transition occurred",  "StatusEvent v1",     "3 retries, exponential backoff"),
        ("fulfilment.completed","Warehouse confirms despatch", "FulfilEvent v1",     "5 retries, 30 s interval"),
        ("fulfilment.failed",  "Warehouse reports failure",    "FulfilFailEvent v1", "3 retries, then dead-letter"),
    ]
    for row in events:
        _table_row(ws, r, list(row))
        r += 1

    _col_widths(ws, [10, 30, 36, 14, 22, 20, 30])


# ---------------------------------------------------------------------------
# Sheet 3 — Data Dictionary
# ---------------------------------------------------------------------------

def sheet_data_dictionary(wb):
    ws = wb.create_sheet("Data Dictionary")

    r = 1
    _heading(ws, r, 1, "Data Dictionary")
    r += 2

    _set(ws, r, 1,
         "Canonical field definitions for all OMS domain objects. "
         "Types follow PostgreSQL conventions. All timestamps are UTC.",
         font=BODY_FONT, alignment=WRAP)
    ws.merge_cells(f"A{r}:G{r}")
    ws.row_dimensions[r].height = 30
    r += 2

    entities = [
        ("Order", [
            ("id",           "UUID",            "PK",  "NOT NULL", "Primary key",                          "Generated server-side"),
            ("customer_id",  "UUID",            "FK",  "NOT NULL", "References customers.id",              ""),
            ("status",       "VARCHAR(20)",     "",    "NOT NULL", "PENDING|CONFIRMED|SHIPPED|CANCELLED",  "State machine enforced"),
            ("total_amount", "DECIMAL(12,2)",   "",    "NOT NULL", "Order total inclusive of tax",         ""),
            ("currency",     "CHAR(3)",         "",    "NOT NULL", "ISO 4217 code",                        "Default: GBP"),
            ("created_at",   "TIMESTAMPTZ",     "",    "NOT NULL", "Creation timestamp",                   ""),
            ("updated_at",   "TIMESTAMPTZ",     "",    "NOT NULL", "Last modification timestamp",          "Auto-updated by trigger"),
            ("metadata",     "JSONB",           "",    "NULL",     "Arbitrary key-value store",            ""),
        ]),
        ("Order Item", [
            ("id",           "UUID",            "PK",  "NOT NULL", "Primary key",                          ""),
            ("order_id",     "UUID",            "FK",  "NOT NULL", "References orders.id",                 "Cascade delete"),
            ("sku",          "VARCHAR(50)",     "",    "NOT NULL", "Product SKU",                          ""),
            ("quantity",     "INTEGER",         "",    "NOT NULL", "Units ordered",                        "Must be > 0"),
            ("unit_price",   "DECIMAL(10,2)",   "",    "NOT NULL", "Price per unit at time of order",      "Snapshot — not live price"),
            ("discount_pct", "DECIMAL(5,2)",    "",    "NULL",     "Line-item discount percentage",        "0.00–100.00"),
        ]),
        ("Fulfilment", [
            ("id",           "UUID",            "PK",  "NOT NULL", "Primary key",                          ""),
            ("order_id",     "UUID",            "FK",  "NOT NULL", "References orders.id",                 ""),
            ("warehouse_id", "VARCHAR(10)",     "",    "NOT NULL", "Warehouse location code",              "e.g. UK-LON-01"),
            ("status",       "VARCHAR(20)",     "",    "NOT NULL", "PENDING|PICKING|SHIPPED|FAILED",       ""),
            ("shipped_at",   "TIMESTAMPTZ",     "",    "NULL",     "Despatch confirmation timestamp",      ""),
            ("tracking_ref", "VARCHAR(100)",    "",    "NULL",     "Carrier tracking reference",           ""),
        ]),
    ]

    cols = ["Field", "Type", "Key", "Nullable", "Description", "Notes"]
    for entity_name, fields in entities:
        _subheading(ws, r, 1, entity_name)
        r += 1
        _table_header(ws, r, cols)
        r += 1
        for field in fields:
            _table_row(ws, r, list(field))
            r += 1
        r += 1

    _col_widths(ws, [18, 18, 6, 10, 38, 30])


# ---------------------------------------------------------------------------
# Sheet 4 — Business Rules
# ---------------------------------------------------------------------------

def sheet_business_rules(wb):
    ws = wb.create_sheet("Business Rules")

    r = 1
    _heading(ws, r, 1, "Business Rules")
    r += 2

    _set(ws, r, 1,
         "These rules govern order lifecycle transitions and fulfilment behaviour. "
         "Rules are enforced at the service layer. Violations return HTTP 422.",
         font=BODY_FONT, alignment=WRAP)
    ws.merge_cells(f"A{r}:F{r}")
    ws.row_dimensions[r].height = 36
    r += 2

    sections = [
        ("Order Validation Rules", [
            ("BR-001", "Minimum order value",       "order.total_amount >= 0.01",                          "Reject order",              "High",   "Product"),
            ("BR-002", "Currency whitelist",        "order.currency IN ('GBP','USD','EUR','AUD')",         "Reject order",              "High",   "Finance"),
            ("BR-003", "Max items per order",       "COUNT(order.items) <= 250",                           "Reject order",              "Medium", "Product"),
            ("BR-004", "Customer must be active",   "customer.status = 'ACTIVE'",                         "Reject order",              "High",   "Compliance"),
            ("BR-005", "No duplicate SKUs per order","COUNT(DISTINCT sku) = COUNT(sku) per order",        "Merge quantities instead",  "Low",    "Product"),
        ]),
        ("Status Transition Rules", [
            ("BR-010", "PENDING → CONFIRMED",       "Payment gateway returns success",                     "Emit order.confirmed event", "High",  "Payments"),
            ("BR-011", "CONFIRMED → SHIPPED",       "Fulfilment.status = SHIPPED",                        "Emit order.shipped event",  "High",   "Logistics"),
            ("BR-012", "Any state → CANCELLED",     "Cancellation before warehouse picks",                "Refund if already charged", "High",   "Compliance"),
            ("BR-013", "No reversal of SHIPPED",    "order.status = SHIPPED is terminal",                 "Return 422",                "High",   "Logistics"),
        ]),
        ("Pricing Rules", [
            ("BR-020", "Discount cap",              "discount_pct <= 70 per line item",                   "Reject; require approval",  "High",   "Finance"),
            ("BR-021", "Free shipping threshold",   "order.total_amount >= 50.00 (GBP)",                  "Set shipping_cost = 0",     "Medium", "Product"),
            ("BR-022", "Loyalty discount stacking", "Only one loyalty discount per order",                "Apply higher, discard rest","Low",    "Product"),
        ]),
    ]

    cols = ["Rule ID", "Rule Name", "Condition", "Action", "Priority", "Owner"]
    for section_name, rules in sections:
        _subheading(ws, r, 1, section_name)
        r += 1
        _table_header(ws, r, cols)
        r += 1
        for rule in rules:
            _table_row(ws, r, list(rule))
            r += 1
        r += 1

    _col_widths(ws, [10, 28, 48, 30, 10, 14])


# ---------------------------------------------------------------------------
# Sheet 5 — Configuration
# ---------------------------------------------------------------------------

def sheet_configuration(wb):
    ws = wb.create_sheet("Configuration")

    r = 1
    _heading(ws, r, 1, "System Configuration")
    r += 2

    _set(ws, r, 1,
         "Environment variables and feature flags. Values shown are production defaults. "
         "Secrets (marked *) must be injected via Vault — never commit plaintext values.",
         font=BODY_FONT, alignment=WRAP)
    ws.merge_cells(f"A{r}:F{r}")
    ws.row_dimensions[r].height = 36
    r += 2

    groups = [
        ("Database", [
            ("DB_HOST",              "oms-db.prod.internal",   "string",  "All",    "No",   "PostgreSQL primary host"),
            ("DB_PORT",              "5432",                   "integer", "All",    "No",   ""),
            ("DB_NAME",              "oms_production",         "string",  "All",    "No",   ""),
            ("DB_USER",              "oms_app",                "string",  "All",    "No",   ""),
            ("DB_PASSWORD",          "***",                    "string",  "All",    "Yes*", "Injected by Vault"),
            ("DB_POOL_SIZE",         "20",                     "integer", "All",    "No",   "Per pod connection pool"),
            ("DB_IDLE_TIMEOUT_SEC",  "300",                    "integer", "All",    "No",   ""),
        ]),
        ("Kafka", [
            ("KAFKA_BROKERS",        "kafka-1:9092,kafka-2:9092", "string", "All", "No",  "Comma-separated broker list"),
            ("KAFKA_GROUP_ID",       "oms-consumer-group",     "string",  "All",    "No",   ""),
            ("KAFKA_TOPIC_ORDERS",   "oms.orders.v2",          "string",  "All",    "No",   ""),
            ("KAFKA_TOPIC_EVENTS",   "oms.events.v1",          "string",  "All",    "No",   ""),
            ("KAFKA_RETRY_ATTEMPTS", "3",                      "integer", "All",    "No",   ""),
        ]),
        ("Feature Flags", [
            ("FF_LOYALTY_DISCOUNTS", "true",                   "boolean", "Prod",   "No",   "Enable loyalty pricing engine"),
            ("FF_NEW_CHECKOUT_FLOW", "false",                  "boolean", "Dev",    "No",   "Canary: new UI checkout"),
            ("FF_ASYNC_FULFILMENT",  "true",                   "boolean", "All",    "No",   "Use async fulfilment pipeline"),
            ("FF_RATE_LIMITING",     "true",                   "boolean", "Prod",   "No",   "Enable API rate limiting"),
            ("FF_AUDIT_LOGGING",     "true",                   "boolean", "All",    "No",   "Write audit log to S3"),
        ]),
        ("Observability", [
            ("LOG_LEVEL",            "INFO",                   "enum",    "All",    "No",   "DEBUG|INFO|WARN|ERROR"),
            ("OTEL_EXPORTER_ENDPOINT","http://otel:4317",      "string",  "All",    "No",   "OpenTelemetry collector"),
            ("METRICS_PORT",         "9090",                   "integer", "All",    "No",   "Prometheus scrape port"),
            ("SENTRY_DSN",           "***",                    "string",  "Prod",   "Yes*", "Error tracking DSN"),
        ]),
    ]

    cols = ["Key", "Default Value", "Type", "Environment", "Secret", "Description"]
    for group_name, params in groups:
        _subheading(ws, r, 1, group_name)
        r += 1
        _table_header(ws, r, cols)
        r += 1
        for param in params:
            _table_row(ws, r, list(param))
            r += 1
        r += 1

    _col_widths(ws, [28, 30, 10, 14, 8, 38])


# ---------------------------------------------------------------------------
# Sheet 6 — Error Codes
# ---------------------------------------------------------------------------

def sheet_error_codes(wb):
    ws = wb.create_sheet("Error Codes")

    r = 1
    _heading(ws, r, 1, "Error Code Catalogue")
    r += 2

    _set(ws, r, 1,
         "All API errors follow RFC 7807 Problem Details format. "
         "The 'code' field is stable and may be used for programmatic handling by API consumers.",
         font=BODY_FONT, alignment=WRAP)
    ws.merge_cells(f"A{r}:F{r}")
    ws.row_dimensions[r].height = 36
    r += 2

    categories = [
        ("4xx Client Errors", [
            ("ORD-400", 400, "INVALID_REQUEST",        "Request body failed schema validation",    "Fix the request payload per the API schema"),
            ("ORD-401", 401, "UNAUTHORIZED",           "Missing or invalid Bearer token",          "Re-authenticate and retry"),
            ("ORD-403", 403, "FORBIDDEN",              "Token valid but insufficient permissions", "Request elevated role from admin"),
            ("ORD-404", 404, "ORDER_NOT_FOUND",        "Order ID does not exist",                 "Verify the order ID"),
            ("ORD-409", 409, "STATUS_CONFLICT",        "Illegal status transition attempted",      "Check allowed transitions in BR-010–BR-013"),
            ("ORD-422", 422, "BUSINESS_RULE_VIOLATION","A business rule rejected the request",     "See rule_id in response body"),
            ("ORD-429", 429, "RATE_LIMIT_EXCEEDED",    "Client exceeded 1000 req/min",            "Implement exponential back-off"),
        ]),
        ("5xx Server Errors", [
            ("ORD-500", 500, "INTERNAL_ERROR",         "Unexpected server-side failure",           "Retry once; escalate if persistent"),
            ("ORD-502", 502, "UPSTREAM_FAILURE",       "Downstream service (payment/warehouse) unavailable", "Check dependency health dashboards"),
            ("ORD-503", 503, "SERVICE_UNAVAILABLE",    "OMS is in maintenance mode",              "Retry after Retry-After header interval"),
            ("ORD-504", 504, "GATEWAY_TIMEOUT",        "Upstream did not respond in time",        "Retry with idempotency key"),
        ]),
    ]

    cols = ["Error Code", "HTTP Status", "Machine Code", "Description", "Resolution"]
    for cat_name, errors in categories:
        _subheading(ws, r, 1, cat_name)
        r += 1
        _table_header(ws, r, cols)
        r += 1
        for err in errors:
            _table_row(ws, r, list(err))
            r += 1
        r += 1

    _col_widths(ws, [12, 12, 26, 46, 42])


# ---------------------------------------------------------------------------
# Sheet 7 — Change Log
# ---------------------------------------------------------------------------

def sheet_change_log(wb):
    ws = wb.create_sheet("Change Log")

    r = 1
    _heading(ws, r, 1, "Change Log")
    r += 2

    _set(ws, r, 1,
         "Records all significant changes to the OMS specification and configuration. "
         "Breaking changes are marked in the Type column. Authors use their team alias.",
         font=BODY_FONT, alignment=WRAP)
    ws.merge_cells(f"A{r}:F{r}")
    ws.row_dimensions[r].height = 36
    r += 2

    _subheading(ws, r, 1, "Version History")
    r += 1
    _table_header(ws, r, ["Version", "Date", "Author", "Type", "Sheet Affected", "Summary"])
    r += 1
    changes = [
        ("4.2.1", "2026-03-30", "platform-team",  "Fix",       "Configuration",   "Corrected DB_POOL_SIZE default from 10 to 20"),
        ("4.2.0", "2026-03-28", "backend-team",   "Feature",   "API Endpoints",   "Added /fulfilments/{id}/retry endpoint (BR-pending)"),
        ("4.1.3", "2026-03-20", "product-team",   "Rule",      "Business Rules",  "Added BR-022: loyalty discount stacking policy"),
        ("4.1.2", "2026-03-15", "backend-team",   "Fix",       "Error Codes",     "Added ORD-504 GATEWAY_TIMEOUT for async flows"),
        ("4.1.1", "2026-03-10", "devops-team",    "Config",    "Configuration",   "Added OTEL_EXPORTER_ENDPOINT for tracing"),
        ("4.1.0", "2026-02-28", "platform-team",  "Feature",   "All",             "Introduced feature flags (FF_*) section"),
        ("4.0.0", "2026-02-01", "platform-team",  "BREAKING",  "API Endpoints",   "Migrated all endpoints from /v0/ to /v1/ prefix"),
        ("3.9.2", "2026-01-18", "data-team",      "Schema",    "Data Dictionary", "Added metadata JSONB field to Order entity"),
        ("3.9.1", "2026-01-10", "compliance-team","Rule",      "Business Rules",  "BR-004: customer must be ACTIVE (regulatory req)"),
        ("3.9.0", "2025-12-05", "product-team",   "Feature",   "Business Rules",  "BR-021: free shipping threshold set to £50"),
        ("3.8.0", "2025-11-20", "backend-team",   "Feature",   "API Endpoints",   "Added webhook event catalogue"),
        ("3.7.0", "2025-10-15", "platform-team",  "Feature",   "Overview",        "Initial workbook creation; baseline OMS v3.7"),
    ]
    for row in changes:
        _table_row(ws, r, list(row))
        r += 1

    r += 1
    _subheading(ws, r, 1, "Pending Changes")
    r += 1
    _table_header(ws, r, ["Ticket", "Requested By", "Priority", "Sheet Affected", "Description", "Target Version"])
    r += 1
    pending = [
        ("OMS-1842", "product-team",    "High",   "Business Rules",  "Define BR for partial fulfilment splits",  "4.3.0"),
        ("OMS-1891", "compliance-team", "High",   "Data Dictionary", "Add GDPR retention_policy field to Order", "4.3.0"),
        ("OMS-1905", "backend-team",    "Medium", "API Endpoints",   "Bulk order creation endpoint POST /orders/batch", "4.4.0"),
        ("OMS-1923", "data-team",       "Low",    "Data Dictionary", "Document soft-delete fields (deleted_at)", "4.3.0"),
    ]
    for row in pending:
        _table_row(ws, r, list(row))
        r += 1

    _col_widths(ws, [10, 14, 16, 10, 22, 52, 16])


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def create_sample():
    wb = Workbook()

    sheet_overview(wb)
    sheet_api_endpoints(wb)
    sheet_data_dictionary(wb)
    sheet_business_rules(wb)
    sheet_configuration(wb)
    sheet_error_codes(wb)
    sheet_change_log(wb)

    output = Path("source-docs/oms-legacy-config.xlsx")
    output.parent.mkdir(exist_ok=True)
    wb.save(str(output))
    print(f"Sample workbook created: {output}")
    print(f"  Sheets: {wb.sheetnames}")


if __name__ == "__main__":
    create_sample()
