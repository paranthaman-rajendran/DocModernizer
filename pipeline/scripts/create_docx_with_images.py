"""
create_docx_with_images.py
==========================
Generates a Word document with embedded flow diagram images to test
the docx_to_kb.py image extraction pipeline.

Diagrams are drawn programmatically using Pillow — no external files needed.

Usage:
    python pipeline/scripts/create_docx_with_images.py
Output:
    source-docs/oms-with-diagrams.docx
"""

import io
import textwrap
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image, ImageDraw, ImageFont


# ─────────────────────────────────────────────────────────────────────────────
# Diagram drawing helpers (Pillow)
# ─────────────────────────────────────────────────────────────────────────────

FONT_SIZE_TITLE  = 20
FONT_SIZE_BODY   = 14
FONT_SIZE_SMALL  = 11
BOX_FILL         = (52, 120, 196)    # blue
BOX_FILL_GREEN   = (34, 139, 34)
BOX_FILL_ORANGE  = (210, 105, 30)
BOX_FILL_RED     = (178, 34, 34)
BOX_FILL_GREY    = (100, 100, 110)
TEXT_WHITE       = (255, 255, 255)
TEXT_DARK        = (30, 30, 30)
ARROW_COLOR      = (60, 60, 60)
BG_COLOR         = (248, 250, 252)
LINE_COLOR       = (180, 190, 200)


def _try_font(size: int):
    """Load a font, falling back to default if none found."""
    try:
        return ImageFont.truetype("arial.ttf", size)
    except Exception:
        try:
            return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", size)
        except Exception:
            return ImageFont.load_default()


def draw_box(draw, x, y, w, h, label: str, fill=BOX_FILL, radius=10):
    """Draw a rounded rectangle with centred label."""
    draw.rounded_rectangle([x, y, x + w, y + h], radius=radius, fill=fill, outline="white", width=2)
    font = _try_font(FONT_SIZE_BODY)
    # Wrap long labels
    lines = textwrap.wrap(label, width=18)
    line_h = FONT_SIZE_BODY + 4
    total_h = len(lines) * line_h
    ty = y + (h - total_h) // 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        draw.text((x + (w - tw) // 2, ty), line, fill=TEXT_WHITE, font=font)
        ty += line_h


def draw_arrow(draw, x1, y1, x2, y2, label: str = "", color=ARROW_COLOR):
    """Draw a line with an arrowhead."""
    draw.line([(x1, y1), (x2, y2)], fill=color, width=2)
    # Arrowhead (simple triangle pointing right or down)
    if x2 > x1:  # horizontal
        draw.polygon([(x2, y2), (x2 - 10, y2 - 6), (x2 - 10, y2 + 6)], fill=color)
    else:         # vertical
        draw.polygon([(x2, y2), (x2 - 6, y2 - 10), (x2 + 6, y2 - 10)], fill=color)
    if label:
        font = _try_font(FONT_SIZE_SMALL)
        mx, my = (x1 + x2) // 2, (y1 + y2) // 2 - 14
        draw.text((mx, my), label, fill=(80, 80, 80), font=font)


def draw_diamond(draw, cx, cy, w, h, label: str, fill=BOX_FILL_ORANGE):
    """Draw a decision diamond."""
    pts = [(cx, cy - h // 2), (cx + w // 2, cy),
           (cx, cy + h // 2), (cx - w // 2, cy)]
    draw.polygon(pts, fill=fill, outline="white")
    font = _try_font(FONT_SIZE_SMALL)
    lines = textwrap.wrap(label, width=12)
    total_h = len(lines) * (FONT_SIZE_SMALL + 3)
    ty = cy - total_h // 2
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        tw = bbox[2] - bbox[0]
        draw.text((cx - tw // 2, ty), line, fill=TEXT_WHITE, font=font)
        ty += FONT_SIZE_SMALL + 3


def title_text(draw, img_w, text: str, y=18):
    font = _try_font(FONT_SIZE_TITLE)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text(((img_w - tw) // 2, y), text, fill=TEXT_DARK, font=font)


def to_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


# ─────────────────────────────────────────────────────────────────────────────
# Specific diagrams
# ─────────────────────────────────────────────────────────────────────────────

def make_order_lifecycle_diagram() -> bytes:
    """Linear flow: Statuses in the order lifecycle."""
    W, H = 1100, 260
    img = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)
    title_text(draw, W, "Order Lifecycle — Status Flow")

    states = [
        ("Created",       BOX_FILL),
        ("Confirmed",     BOX_FILL),
        ("Pending\nPayment", BOX_FILL),
        ("Paid",          BOX_FILL_GREEN),
        ("In Fulfilment", BOX_FILL_GREEN),
        ("Shipped",       BOX_FILL_GREEN),
        ("Delivered",     BOX_FILL_GREEN),
        ("Completed",     BOX_FILL_GREY),
    ]
    bw, bh = 110, 55
    gap = 20
    start_x = 20
    y = 110

    for i, (label, color) in enumerate(states):
        x = start_x + i * (bw + gap)
        draw_box(draw, x, y, bw, bh, label, fill=color)
        if i < len(states) - 1:
            ax = x + bw
            draw_arrow(draw, ax, y + bh // 2, ax + gap, y + bh // 2)

    # Cancelled branch
    cancel_y = 195
    cx = start_x + 2 * (bw + gap) + bw // 2
    draw.line([(cx, y + bh), (cx, cancel_y)], fill=(178, 34, 34), width=2)
    draw_box(draw, cx - bw // 2, cancel_y, bw, bh, "Cancelled", fill=BOX_FILL_RED)

    return to_bytes(img)


def make_architecture_diagram() -> bytes:
    """Layered architecture: Client -> Gateway -> Services -> DB."""
    W, H = 900, 520
    img = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)
    title_text(draw, W, "OMS High-Level Architecture")

    # Layer labels
    layers = [
        (50,  "Client Layer"),
        (155, "API Gateway"),
        (270, "Core Services"),
        (420, "Data Layer"),
    ]
    for y_pos, label in layers:
        font = _try_font(FONT_SIZE_SMALL)
        draw.text((10, y_pos + 15), label, fill=(100, 100, 120), font=font)
        draw.line([(110, y_pos + 22), (W - 20, y_pos + 22)], fill=LINE_COLOR, width=1)

    # Clients
    clients = ["Web Browser", "Mobile App", "POS Terminal", "Partner API"]
    bw, bh = 140, 40
    for i, c in enumerate(clients):
        x = 120 + i * (bw + 20)
        draw_box(draw, x, 50, bw, bh, c, fill=(80, 100, 160))
        draw_arrow(draw, x + bw // 2, 90, x + bw // 2, 148)

    # Gateway
    draw_box(draw, 200, 150, 500, 50, "API Gateway  (Auth · Rate Limiting · Routing)", fill=(60, 80, 140))
    draw_arrow(draw, 450, 200, 450, 258)

    # Services row
    services = [
        ("order-service",    BOX_FILL),
        ("payment-adapter",  BOX_FILL_ORANGE),
        ("fulfilment-svc",   BOX_FILL_GREEN),
        ("notification-svc", BOX_FILL_GREY),
    ]
    bw2 = 150
    sx = 80
    for i, (svc, color) in enumerate(services):
        x = sx + i * (bw2 + 20)
        draw_box(draw, x, 260, bw2, 50, svc, fill=color)
        draw_arrow(draw, x + bw2 // 2, 310, x + bw2 // 2, 405)

    # Data layer
    stores = [
        ("PostgreSQL\n(Orders DB)", (52, 120, 196)),
        ("Redis\n(Cache)", (178, 70, 70)),
        ("Kafka\n(Events)", (70, 140, 70)),
        ("Elasticsearch\n(Search)", (130, 90, 180)),
    ]
    for i, (s, color) in enumerate(stores):
        x = sx + i * (bw2 + 20)
        draw_box(draw, x, 408, bw2, 65, s, fill=color, radius=6)

    return to_bytes(img)


def make_payment_flow_diagram() -> bytes:
    """Decision-tree style payment processing flow."""
    W, H = 700, 560
    img = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)
    title_text(draw, W, "Payment Processing Flow")

    bw, bh = 200, 45

    # Start
    cx = W // 2
    draw_box(draw, cx - bw // 2, 50, bw, bh, "Order Confirmed", fill=BOX_FILL)
    draw_arrow(draw, cx, 95, cx, 135)

    # Tokenise
    draw_box(draw, cx - bw // 2, 135, bw, bh, "Tokenise Payment\nMethod", fill=BOX_FILL)
    draw_arrow(draw, cx, 180, cx, 215)

    # Decision: 3DS required?
    draw_diamond(draw, cx, 238, 200, 60, "3DS Required?", fill=BOX_FILL_ORANGE)
    draw_arrow(draw, cx, 268, cx, 305, label="No")

    # 3DS branch
    draw.line([(cx + 100, 238), (550, 238)], fill=ARROW_COLOR, width=2)
    draw_arrow(draw, 550, 238, 550, 305, label="Yes")
    draw_box(draw, 450, 305, 160, 45, "3DS Challenge", fill=BOX_FILL_ORANGE)
    draw_arrow(draw, 530, 350, 530, 380)
    draw_box(draw, 450, 380, 160, 45, "3DS Result", fill=BOX_FILL_ORANGE)
    draw.line([(530, 402), (530, 422), (cx, 422), (cx, 400)], fill=ARROW_COLOR, width=2)

    # Authorise
    draw_box(draw, cx - bw // 2, 305, bw, bh, "Authorise with\nGateway", fill=BOX_FILL)
    draw_arrow(draw, cx, 350, cx, 385)

    # Decision: Authorised?
    draw_diamond(draw, cx, 408, 200, 60, "Authorised?", fill=BOX_FILL_ORANGE)

    # Yes
    draw_arrow(draw, cx, 438, cx, 475, label="Yes")
    draw_box(draw, cx - bw // 2, 475, bw, bh, "Capture & Emit\norder.paid", fill=BOX_FILL_GREEN)

    # No
    draw.line([(cx - 100, 408), (120, 408)], fill=ARROW_COLOR, width=2)
    draw_arrow(draw, 120, 408, 120, 475, label="No")
    draw_box(draw, 20, 475, 190, 45, "Emit payment.failed\nNotify Customer", fill=BOX_FILL_RED)

    return to_bytes(img)


def make_kafka_event_flow() -> bytes:
    """Producer → Kafka topic → Multiple consumers."""
    W, H = 900, 380
    img = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)
    title_text(draw, W, "Kafka Domain Event Flow — order.paid")

    # Producer
    draw_box(draw, 30, 150, 160, 55, "order-service\n(Producer)", fill=BOX_FILL)
    draw_arrow(draw, 190, 177, 280, 177, label="order.paid")

    # Kafka broker
    draw_box(draw, 280, 140, 160, 75, "Kafka Topic\norder.paid\n(32 partitions)", fill=(70, 140, 70))
    draw_arrow(draw, 440, 177, 510, 177)

    # Fan-out line
    for y_pos in [80, 177, 270]:
        draw.line([(510, 177), (510, y_pos), (560, y_pos)], fill=ARROW_COLOR, width=2)
        draw.polygon([(560, y_pos), (550, y_pos - 6), (550, y_pos + 6)], fill=ARROW_COLOR)

    # Consumers
    consumers = [
        ("fulfilment-service",   BOX_FILL_GREEN,  80),
        ("invoice-service",      BOX_FILL,       177),
        ("notification-service", BOX_FILL_ORANGE, 270),
    ]
    for label, color, y_pos in consumers:
        draw_box(draw, 560, y_pos - 25, 200, 50, label, fill=color)

    # Schema registry
    draw_box(draw, 280, 255, 160, 50, "Schema Registry\n(Avro)", fill=BOX_FILL_GREY)
    draw.line([(360, 215), (360, 255)], fill=(150, 150, 150), width=1, )
    font = _try_font(FONT_SIZE_SMALL)
    draw.text((310, 240), "validate schema", fill=(100, 100, 100), font=font)

    return to_bytes(img)


def make_deployment_diagram() -> bytes:
    """Kubernetes pod deployment topology."""
    W, H = 860, 420
    img = Image.new("RGB", (W, H), BG_COLOR)
    draw = ImageDraw.Draw(img)
    title_text(draw, W, "Kubernetes Deployment Topology — Production (US-East)")

    # Cluster border
    draw.rounded_rectangle([20, 50, W - 20, H - 20], radius=12,
                            outline=(52, 120, 196), width=2)
    font = _try_font(FONT_SIZE_SMALL)
    draw.text((30, 56), "EKS Cluster  (us-east-1)", fill=(52, 120, 196), font=font)

    # Namespaces
    ns = [
        ("oms namespace", 40, 80, 390, H - 40),
        ("platform namespace", 440, 80, W - 40, H - 40),
    ]
    for label, x1, y1, x2, y2 in ns:
        draw.rounded_rectangle([x1, y1, x2, y2], radius=8,
                                outline=(100, 100, 120), width=1)
        draw.text((x1 + 8, y1 + 4), label, fill=(80, 80, 100), font=font)

    # OMS pods
    pods_oms = [
        ("order-service\nx3 pods", BOX_FILL,        60,  105),
        ("payment-adapter\nx2 pods", BOX_FILL_ORANGE, 200, 105),
        ("fulfilment-svc\nx2 pods", BOX_FILL_GREEN,  60,  210),
        ("invoice-svc\nx1 pod",    BOX_FILL_GREY,   200, 210),
        ("notification-svc\nx2 pods", (100, 60, 160), 60, 315),
    ]
    for label, color, x, y in pods_oms:
        draw_box(draw, x, y, 130, 65, label, fill=color, radius=8)

    # Platform pods
    pods_platform = [
        ("API Gateway\n(Istio Ingress)", (40, 80, 140), 460, 105),
        ("Redis Cluster\nx6 nodes",     (178, 70, 70), 620, 105),
        ("Prometheus\n+ Grafana",       (100, 130, 60), 460, 240),
        ("Vault Agent\nInjector",       (80, 80, 90), 620, 240),
    ]
    for label, color, x, y in pods_platform:
        draw_box(draw, x, y, 150, 65, label, fill=color, radius=8)

    # HPA annotation
    hpa_font = _try_font(FONT_SIZE_SMALL)
    draw.text((60, 380), "HPA: scales 3-12 replicas on CPU > 60%",
              fill=(80, 80, 100), font=hpa_font)

    return to_bytes(img)


# ─────────────────────────────────────────────────────────────────────────────
# Build the Word document
# ─────────────────────────────────────────────────────────────────────────────

def add_diagram(doc, img_bytes: bytes, width_inches: float, caption: str):
    """Insert image + caption paragraph into the document."""
    stream = io.BytesIO(img_bytes)
    doc.add_picture(stream, width=Inches(width_inches))
    # Centre the picture
    last_para = doc.paragraphs[-1]
    last_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # Caption
    cap = doc.add_paragraph(caption, style="Caption")
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER


def h1(doc, t): doc.add_heading(t, level=1)
def h2(doc, t): doc.add_heading(t, level=2)
def h3(doc, t): doc.add_heading(t, level=3)
def para(doc, t): doc.add_paragraph(t)
def bullet(doc, t): doc.add_paragraph(t, style="List Bullet")


def build_document():
    doc = Document()

    # ── Cover ──────────────────────────────────────────────────────────────
    cover_para = doc.add_paragraph()
    cover_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = cover_para.add_run("OMS — Visual Architecture & Flow Guide")
    run.bold = True
    run.font.size = Pt(24)
    run.font.color.rgb = RGBColor(0x2E, 0x75, 0xB6)
    doc.add_paragraph()
    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sub.add_run("Diagrams and technical flows for engineering, architecture, and operations teams.")
    doc.add_page_break()

    # ── Section 1: Order Lifecycle ─────────────────────────────────────────
    h1(doc, "Order Lifecycle")
    para(doc,
        "The Order Management System manages orders through a well-defined state machine. "
        "Each status transition is atomic, logged as an immutable event, and triggers "
        "downstream domain events on Kafka. The diagram below illustrates the full "
        "lifecycle including the cancellation branch.")
    para(doc,
        "State transitions are enforced in the order-service domain layer. No external "
        "system can skip states or move an order backwards through the lifecycle. "
        "Terminal states (Completed, Cancelled) are irreversible.")

    doc.add_paragraph()
    add_diagram(doc, make_order_lifecycle_diagram(), width_inches=6.2,
                caption="Figure 1 – Order status lifecycle with cancellation branch")
    doc.add_paragraph()

    h2(doc, "Key Lifecycle Rules")
    for rule in [
        "An order can only be cancelled before it reaches In Fulfilment status.",
        "The Paid status is set atomically with the payment.captured Kafka event.",
        "Delivered is set by the shipment-service when the carrier confirms delivery.",
        "Completed is a manual or automated terminal close — no further changes allowed.",
    ]:
        bullet(doc, rule)

    h2(doc, "Status Transition Events")
    para(doc,
        "Every status transition publishes a Kafka domain event. Consumers should "
        "process events idempotently as at-least-once delivery is guaranteed.")
    doc.add_page_break()

    # ── Section 2: Architecture ────────────────────────────────────────────
    h1(doc, "System Architecture")
    para(doc,
        "The OMS follows a microservices architecture with strict bounded context isolation. "
        "All external traffic enters via the API Gateway, which handles authentication, "
        "rate limiting, and request routing. Internal service communication uses REST for "
        "synchronous operations and Kafka for asynchronous event propagation.")

    doc.add_paragraph()
    add_diagram(doc, make_architecture_diagram(), width_inches=6.2,
                caption="Figure 2 – OMS high-level architecture: clients, gateway, services, data layer")
    doc.add_paragraph()

    h2(doc, "Architectural Decisions")
    for item in [
        "No shared database — each service owns its data store exclusively.",
        "API Gateway enforces OAuth 2.0 authentication for all external calls.",
        "Istio service mesh provides mTLS between all internal services.",
        "Stateless services — session state held in Redis, not in-process.",
    ]:
        bullet(doc, item)

    h2(doc, "Service Boundaries")
    para(doc,
        "Each box in the architecture diagram represents an independently deployable "
        "service with its own repository, CI/CD pipeline, and Kubernetes Deployment. "
        "Services do not share code libraries except for the shared-contracts module "
        "which contains Avro schema definitions.")
    doc.add_page_break()

    # ── Section 3: Payment Flow ────────────────────────────────────────────
    h1(doc, "Payment Processing Flow")
    para(doc,
        "Payment processing is handled by the payment-adapter service, which abstracts "
        "multiple payment gateway providers behind a unified interface. The flow below "
        "covers the full authorisation path including 3D Secure (3DS) challenge handling "
        "and the success/failure branching logic.")

    doc.add_paragraph()
    add_diagram(doc, make_payment_flow_diagram(), width_inches=5.0,
                caption="Figure 3 – Payment processing decision flow with 3DS branch")
    doc.add_paragraph()

    h2(doc, "3D Secure Handling")
    para(doc,
        "3DS is triggered based on the card's issuing bank requirement and the "
        "risk score returned by the gateway. When 3DS is required, the customer "
        "is redirected to their bank's authentication page. The result is passed "
        "back to the payment-adapter before the authorisation attempt proceeds.")

    h2(doc, "Retry Policy")
    for item in [
        "Payment authorisation is attempted once only (no automatic retry).",
        "Retries are manual — initiated by the customer re-entering payment details.",
        "All attempts (success and failure) are recorded in payment_attempts table.",
        "Idempotency keys prevent duplicate charges on network-level retries.",
    ]:
        bullet(doc, item)

    h2(doc, "Supported Gateways")
    para(doc,
        "The payment-adapter currently supports: Stripe (primary), Adyen (EU/APAC), "
        "PayPal (wallet), and Braintree (legacy). Gateway selection is configurable "
        "per region and per payment method type.")
    doc.add_page_break()

    # ── Section 4: Kafka Event Flow ────────────────────────────────────────
    h1(doc, "Kafka Event Architecture")
    para(doc,
        "All state-change notifications within the OMS platform are propagated via "
        "Apache Kafka domain events. The OMS publishes to twelve topics covering the "
        "full order lifecycle. Consumers subscribe to only the topics relevant to their "
        "bounded context. The diagram below illustrates the fan-out pattern for the "
        "order.paid event, which triggers fulfilment, invoicing, and customer notification.")

    doc.add_paragraph()
    add_diagram(doc, make_kafka_event_flow(), width_inches=6.2,
                caption="Figure 4 – Kafka event fan-out: order.paid topic consumer topology")
    doc.add_paragraph()

    h2(doc, "Schema Registry")
    para(doc,
        "All Kafka topics use Avro schemas registered in the Confluent Schema Registry. "
        "Schema compatibility is set to BACKWARD for most topics, ensuring new producers "
        "can add optional fields without breaking existing consumers.")

    h2(doc, "Consumer Groups")
    for item in [
        "Each consuming service uses a dedicated consumer group ID.",
        "Consumer group IDs follow the pattern: <service-name>-<topic-name>-consumer.",
        "Partition assignment uses the cooperative sticky assignor for stable distribution.",
        "Dead Letter Queue (DLQ) topics capture unprocessable messages for investigation.",
    ]:
        bullet(doc, item)

    h2(doc, "Event Ordering Guarantee")
    para(doc,
        "Events for the same order_id are always published to the same Kafka partition "
        "(order_id is the partition key). This guarantees that consumers process events "
        "for a given order in the order they were published, even at high throughput.")
    doc.add_page_break()

    # ── Section 5: Deployment Topology ────────────────────────────────────
    h1(doc, "Deployment Topology")
    para(doc,
        "All OMS services are deployed to Amazon EKS (Elastic Kubernetes Service). "
        "The cluster is divided into namespaces by concern. The oms namespace hosts "
        "all domain services. The platform namespace hosts shared infrastructure "
        "components including the API Gateway, Redis cluster, monitoring stack, "
        "and Vault agent injector.")

    doc.add_paragraph()
    add_diagram(doc, make_deployment_diagram(), width_inches=6.2,
                caption="Figure 5 – Kubernetes pod topology for production US-East region")
    doc.add_paragraph()

    h2(doc, "Horizontal Pod Autoscaling")
    para(doc,
        "The order-service, payment-adapter, and fulfilment-service are configured "
        "with Horizontal Pod Autoscalers (HPA). Scaling is triggered when average CPU "
        "utilisation across the pod group exceeds 60% over a 90-second window. "
        "Minimum replicas are set to 3 to ensure availability during single-node failures.")

    h2(doc, "Resource Limits")
    para(doc,
        "All pods have explicit resource requests and limits defined in their Helm charts. "
        "Memory limits prevent OOMKill cascades. CPU limits are intentionally not set on "
        "the order-service to allow burst capacity during peak traffic.")

    h2(doc, "Multi-Region Deployment")
    para(doc,
        "The same Helm charts are deployed to four regions: US-East, EU-West, "
        "AP-Southeast, and CA-Central. Region-specific values (endpoint URLs, "
        "database hostnames, secret paths) are stored in region-scoped Vault paths "
        "and injected at pod startup by the Vault Agent Injector sidecar.")

    doc.add_page_break()

    # ── Section 6: Monitoring ──────────────────────────────────────────────
    h1(doc, "Monitoring and Alerting")
    para(doc,
        "All OMS services emit metrics in Prometheus format via the /actuator/prometheus "
        "endpoint. Datadog agents scrape these endpoints every 15 seconds. Distributed "
        "traces are exported via OpenTelemetry OTLP to the Datadog APM backend. "
        "Logs are structured JSON streamed to Datadog Logs.")

    h2(doc, "Dashboard Overview")
    para(doc,
        "The OMS Datadog workspace contains five primary dashboards, each scoped to a "
        "specific operational concern:")
    for item in [
        "Orders Overview — creation rate, status distribution, grand total histogram",
        "Payment Health — authorisation success rate, gateway latency, decline codes",
        "Service Health — P50/P95/P99 latency, error rate, saturation per service",
        "Kafka Health — consumer lag per group, broker throughput, partition distribution",
        "Infrastructure — pod count, CPU/memory per namespace, DB connection pool usage",
    ]:
        bullet(doc, item)

    h2(doc, "SLO Burn Rate Alerts")
    para(doc,
        "Alerting is structured around SLO burn rate — rather than raw thresholds. "
        "A fast-burn alert fires when the error budget is consumed at 14x the normal "
        "rate over the past hour. A slow-burn alert fires at 3x over the past 6 hours. "
        "Both must be acknowledged within 15 minutes of firing.")

    return doc


def main():
    print("Generating flow diagram images...")
    doc = build_document()

    output = Path("source-docs/oms-with-diagrams.docx")
    output.parent.mkdir(exist_ok=True)
    doc.save(str(output))

    size_kb = output.stat().st_size / 1024
    print(f"Document saved: {output}  ({size_kb:.1f} KB)")
    print(f"Contains 5 embedded flow diagrams across 6 sections")
    print("\nNext step:")
    print("  python pipeline/scripts/docx_to_kb.py source-docs/oms-with-diagrams.docx \\")
    print("      --app oms-diagrams --domain commerce --owner oms-platform-team")


if __name__ == "__main__":
    main()
