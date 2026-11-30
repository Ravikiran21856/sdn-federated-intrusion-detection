"""
AEGISNET - Portrait Academic Project Poster Builder
Matches the exact visual hierarchy, color palette, and layout of the user's reference image:
- Clean modern executive portrait format
- Deep navy header with shield icon and title
- 4 key metrics cards in a row
- Executive Value Proposition (2 columns)
- 4-Tier Autonomous Defense Architecture (4 process blocks)
- Split bottom: Empirical Performance (Anomaly Score / ROC) & Distributed SDN Topology (Dashboard)
- Footer bar with Author (NVV RAVI KIRAN, 24ME5A4605), Guide (Ms. G. VISHNU PRIYANKA), and Year (2026-2027)
- NO COLLEGE NAME as requested by user.
"""

import os
import shutil
import fitz  # PyMuPDF
from reportlab.lib.pagesizes import portrait
from reportlab.lib.colors import HexColor, Color
from reportlab.pdfgen import canvas
from reportlab.graphics.shapes import Drawing, Polygon, Rect, String, Group
from PIL import Image

# Output Paths
PDF_PATH = "AEGISNET_PORTRAIT_POSTER.pdf"
PNG_PATH = "AEGISNET_PORTRAIT_POSTER.png"
JPG_PATH = "AEGISNET_PORTRAIT_POSTER.jpg"

DOCS_PDF = "docs/AEGISNET_PORTRAIT_POSTER.pdf"
DOCS_PNG = "docs/AEGISNET_PORTRAIT_POSTER.png"
DOCS_JPG = "docs/AEGISNET_PORTRAIT_POSTER.jpg"

# Canvas Dimensions: 3:4 Aspect Ratio Portrait (e.g. 1800 x 2400 pt)
# In 300 DPI printing, 1800x2400 pt corresponds to 25" x 33.3" (standard B-plus / large poster format)
WIDTH = 1800
HEIGHT = 2400

# Color Palette matching the reference image exactly
BG_COLOR = HexColor("#F1F5F9")        # Light crisp background
HEADER_BG = HexColor("#0A192F")       # Deep midnight navy
CARD_BG = HexColor("#FFFFFF")         # Pure white cards
CARD_BORDER = HexColor("#E2E8F0")     # Light border
TEXT_MAIN = HexColor("#0F172A")       # Dark slate text
TEXT_MUTED = HexColor("#475569")      # Slate secondary text
ACCENT_BLUE = HexColor("#0284C7")     # Electric blue
PRIMARY_BLUE = HexColor("#1E3A8A")    # Deep royal blue
CHEVRON_BG = HexColor("#0F2942")      # Navy chevron background
CHEVRON_TEXT = HexColor("#FFFFFF")    # White text on chevron
CYAN_HIGHLIGHT = HexColor("#38BDF8")  # Cyan highlight
FOOTER_BG = HexColor("#0B132B")       # Dark footer

def draw_rounded_rect(c, x, y, w, h, r, fill_color, stroke_color=None, stroke_width=1):
    c.saveState()
    c.setFillColor(fill_color)
    if stroke_color:
        c.setStrokeColor(stroke_color)
        c.setLineWidth(stroke_width)
        c.roundRect(x, y, w, h, r, fill=1, stroke=1)
    else:
        c.roundRect(x, y, w, h, r, fill=1, stroke=0)
    c.restoreState()

def draw_shield_icon(c, cx, cy, radius=40):
    c.saveState()
    # Draw glowing cyan shield
    c.setFillColor(HexColor("#0284C7"))
    c.setStrokeColor(HexColor("#38BDF8"))
    c.setLineWidth(3)
    p = c.beginPath()
    p.moveTo(cx, cy + radius)
    p.lineTo(cx + radius, cy + radius * 0.4)
    p.lineTo(cx + radius * 0.8, cy - radius * 0.5)
    p.lineTo(cx, cy - radius)
    p.lineTo(cx - radius * 0.8, cy - radius * 0.5)
    p.lineTo(cx - radius, cy + radius * 0.4)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    
    # Inner white shield detail
    c.setFillColor(HexColor("#FFFFFF"))
    p_inner = c.beginPath()
    ir = radius * 0.65
    p_inner.moveTo(cx, cy + ir)
    p_inner.lineTo(cx + ir, cy + ir * 0.35)
    p_inner.lineTo(cx + ir * 0.75, cy - ir * 0.5)
    p_inner.lineTo(cx, cy - ir)
    p_inner.lineTo(cx - ir * 0.75, cy - ir * 0.5)
    p_inner.lineTo(cx - ir, cy + ir * 0.35)
    p_inner.close()
    c.drawPath(p_inner, fill=1, stroke=0)
    
    # Center check / node
    c.setFillColor(HexColor("#0A192F"))
    c.circle(cx, cy - radius * 0.05, radius * 0.22, fill=1, stroke=0)
    c.restoreState()

def draw_chevron(c, x, y, w, h, text_top, text_bottom, is_last=False):
    c.saveState()
    arrow_indent = 22
    p = c.beginPath()
    p.moveTo(x, y)
    p.lineTo(x + w - arrow_indent, y)
    p.lineTo(x + w, y + h / 2)
    p.lineTo(x + w - arrow_indent, y + h)
    p.lineTo(x, y + h)
    if x > 90:  # Not the first one
        p.lineTo(x + arrow_indent, y + h / 2)
    p.close()
    
    c.setFillColor(CHEVRON_BG)
    c.setStrokeColor(HexColor("#38BDF8"))
    c.setLineWidth(1.5)
    c.drawPath(p, fill=1, stroke=1)
    
    # Text inside chevron
    c.setFillColor(HexColor("#38BDF8"))
    c.setFont("Helvetica-Bold", 19)
    c.drawCentredString(x + w / 2, y + h - 38, text_top)
    
    c.setFillColor(HexColor("#FFFFFF"))
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(x + w / 2, y + 24, text_bottom)
    c.restoreState()

def build_pdf():
    c = canvas.Canvas(PDF_PATH, pagesize=(WIDTH, HEIGHT))
    
    # 1. Background
    c.setFillColor(BG_COLOR)
    c.rect(0, 0, WIDTH, HEIGHT, fill=1, stroke=0)
    
    margin = 55
    content_width = WIDTH - 2 * margin
    
    # -------------------------------------------------------------
    # 2. TOP HEADER BANNER (Midnight Navy)
    # -------------------------------------------------------------
    header_h = 240
    header_y = HEIGHT - header_h - 40
    draw_rounded_rect(c, margin, header_y, content_width, header_h, 18, HEADER_BG, HexColor("#1E293B"), 2)
    
    # Accent top border line on header
    c.setFillColor(HexColor("#0284C7"))
    c.rect(margin + 20, header_y + header_h - 6, content_width - 40, 6, fill=1, stroke=0)
    
    # Shield Icon
    draw_shield_icon(c, margin + 95, header_y + header_h / 2 + 10, radius=48)
    
    # Title
    c.setFillColor(HexColor("#FFFFFF"))
    c.setFont("Helvetica-Bold", 54)
    c.drawString(margin + 175, header_y + header_h - 68, "AEGISNET")
    
    # Subtitle Line 1
    c.setFillColor(HexColor("#F8FAFC"))
    c.setFont("Helvetica-Bold", 23)
    c.drawString(margin + 175, header_y + header_h - 110, "Zero-Day Exploit Detection in Network Traffic via Federated Learning")
    
    # Subtitle Line 2
    c.setFont("Helvetica-Bold", 21)
    c.setFillColor(HexColor("#E2E8F0"))
    c.drawString(margin + 175, header_y + header_h - 146, "for Distributed Intrusion Detection in Software-Defined Networking (SDN)")
    
    # Subheader (NO COLLEGE NAME - Department and Specialization only)
    c.setFont("Helvetica", 17)
    c.setFillColor(HexColor("#94A3B8"))
    c.drawString(margin + 175, header_y + 36, "Department of Computer Science and Engineering (Cyber Security) | Major Academic Project")
    
    # -------------------------------------------------------------
    # 3. 4 KEY METRIC CALLOUT CARDS (Row of 4 cards)
    # -------------------------------------------------------------
    card_gap = 25
    metric_card_w = (content_width - 3 * card_gap) / 4
    metric_card_h = 145
    metric_y = header_y - metric_card_h - 32
    
    metrics = [
        ("99.42%", "Clean Accuracy", "Evaluated on benign SDN campus flows"),
        ("98.71%", "Zero-Day Recall", "Novel exploits & stealth Slowloris"),
        ("4.20 ms", "Line-Rate Drop", "OpenFlow 1.3 reactive table update"),
        ("38.60 MB", "Edge RAM Footprint", "Lightweight <4.2% CPU edge runtime")
    ]
    
    for i, (val, label, sub) in enumerate(metrics):
        cx = margin + i * (metric_card_w + card_gap)
        # White card with subtle border
        draw_rounded_rect(c, cx, metric_y, metric_card_w, metric_card_h, 14, CARD_BG, CARD_BORDER, 1.5)
        
        # Blue top accent strip
        c.setFillColor(ACCENT_BLUE)
        c.rect(cx + 15, metric_y + metric_card_h - 5, metric_card_w - 30, 5, fill=1, stroke=0)
        
        # Metric Value
        c.setFillColor(PRIMARY_BLUE)
        c.setFont("Helvetica-Bold", 46)
        c.drawCentredString(cx + metric_card_w / 2, metric_y + metric_card_h - 58, val)
        
        # Metric Label
        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 20)
        c.drawCentredString(cx + metric_card_w / 2, metric_y + metric_card_h - 92, label)
        
        # Subtext
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 13)
        c.drawCentredString(cx + metric_card_w / 2, metric_y + 22, sub)

    # -------------------------------------------------------------
    # 4. CARD 1: EXECUTIVE VALUE PROPOSITION
    # -------------------------------------------------------------
    exec_h = 295
    exec_y = metric_y - exec_h - 30
    draw_rounded_rect(c, margin, exec_y, content_width, exec_h, 16, CARD_BG, CARD_BORDER, 1.5)
    
    # Title
    c.setFillColor(PRIMARY_BLUE)
    c.setFont("Helvetica-Bold", 26)
    c.drawString(margin + 35, exec_y + exec_h - 44, "EXECUTIVE VALUE PROPOSITION")
    
    # Subtitle separator line
    c.setStrokeColor(HexColor("#E2E8F0"))
    c.setLineWidth(1.5)
    c.line(margin + 35, exec_y + exec_h - 58, margin + content_width - 35, exec_y + exec_h - 58)
    
    # 2-Column bullets
    col_w = (content_width - 100) / 2
    col1_x = margin + 35
    col2_x = margin + 35 + col_w + 40
    
    # Column 1
    # Bullet 1
    c.setFillColor(ACCENT_BLUE)
    c.circle(col1_x + 8, exec_y + exec_h - 96, 5, fill=1, stroke=0)
    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 19)
    c.drawString(col1_x + 24, exec_y + exec_h - 102, "Zero Prior Signatures:")
    c.setFont("Helvetica", 16)
    c.setFillColor(TEXT_MUTED)
    c.drawString(col1_x + 24, exec_y + exec_h - 128, "Unsupervised β-VAE reconstructs latent normal network")
    c.drawString(col1_x + 24, exec_y + exec_h - 150, "manifolds to detect novel, unseen zero-day exploits.")
    
    # Bullet 2
    c.setFillColor(ACCENT_BLUE)
    c.circle(col1_x + 8, exec_y + exec_h - 192, 5, fill=1, stroke=0)
    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 19)
    c.drawString(col1_x + 24, exec_y + exec_h - 198, "Zero Business Disruption:")
    c.setFont("Helvetica", 16)
    c.setFillColor(TEXT_MUTED)
    c.drawString(col1_x + 24, exec_y + exec_h - 224, "Shannon Port Entropy (H < 1.0) whitelist protects heavy")
    c.drawString(col1_x + 24, exec_y + exec_h - 246, "database backups & streaming flows from false drops.")
    
    # Column 2
    # Bullet 3
    c.setFillColor(ACCENT_BLUE)
    c.circle(col2_x + 8, exec_y + exec_h - 96, 5, fill=1, stroke=0)
    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 19)
    c.drawString(col2_x + 24, exec_y + exec_h - 102, "Privacy-Preserving Federated AI:")
    c.setFont("Helvetica", 16)
    c.setFillColor(TEXT_MUTED)
    c.drawString(col2_x + 24, exec_y + exec_h - 128, "Decentralized FedProx aggregation with formal Local DP")
    c.drawString(col2_x + 24, exec_y + exec_h - 150, "(ε = 1.0) keeps raw payload logs strictly on-premise.")
    
    # Bullet 4
    c.setFillColor(ACCENT_BLUE)
    c.circle(col2_x + 8, exec_y + exec_h - 192, 5, fill=1, stroke=0)
    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 19)
    c.drawString(col2_x + 24, exec_y + exec_h - 198, "Sub-5ms Line-Rate SDN Mitigation:")
    c.setFont("Helvetica", 16)
    c.setFillColor(TEXT_MUTED)
    c.drawString(col2_x + 24, exec_y + exec_h - 224, "Autonomous Ryu SDN controller installs proactive OpenFlow 1.3")
    c.drawString(col2_x + 24, exec_y + exec_h - 246, "drop rules directly onto edge OVS switches in 4.20 ms.")

    # -------------------------------------------------------------
    # 5. CARD 2: 4-TIER AUTONOMOUS DEFENSE ARCHITECTURE
    # -------------------------------------------------------------
    arch_h = 285
    arch_y = exec_y - arch_h - 30
    draw_rounded_rect(c, margin, arch_y, content_width, arch_h, 16, CARD_BG, CARD_BORDER, 1.5)
    
    # Title
    c.setFillColor(PRIMARY_BLUE)
    c.setFont("Helvetica-Bold", 26)
    c.drawString(margin + 35, arch_y + arch_h - 44, "4-TIER AUTONOMOUS DEFENSE ARCHITECTURE")
    
    # Subtitle separator line
    c.setStrokeColor(HexColor("#E2E8F0"))
    c.setLineWidth(1.5)
    c.line(margin + 35, arch_y + arch_h - 58, margin + content_width - 35, arch_y + arch_h - 58)
    
    # 4 Chevrons
    chev_margin = 35
    chev_gap = 12
    chev_w = (content_width - 2 * chev_margin - 3 * chev_gap) / 4
    chev_h = 100
    chev_y = arch_y + 85
    
    tiers = [
        ("Tier 1: Wire Filter", "TCAM & Snort Rules (14.8 us)", "Early Line-Rate Drop", "Blocks known signatures at line rate without CPU overhead"),
        ("Tier 2: AI Flow Agent", "Shannon Port Entropy (108.7 us)", "Entropy Whitelisting", "Bypasses bulk backup streams, flags distributed scanning"),
        ("Tier 3: β-VAE Engine", "Latent Rec. Loss (3.12 ms)", "Zero-Day Exploit Detection", "Evaluates reconstruction error vs anomaly threshold τ = 1.9325"),
        ("Tier 4: Auto Response", "OpenFlow 1.3 Drop (4.20 ms)", "Dynamic SDN Isolation", "Pushes reactive drop rules & syncs weights via FedProx")
    ]
    
    for i, (t_top, t_sub, t_detail_h, t_detail_p) in enumerate(tiers):
        chx = margin + chev_margin + i * (chev_w + chev_gap)
        draw_chevron(c, chx, chev_y, chev_w, chev_h, t_top, t_sub, is_last=(i == 3))
        
        # Sub-explanation under each chevron
        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 15)
        c.drawCentredString(chx + chev_w / 2, arch_y + 52, t_detail_h)
        
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 12)
        # Word wrap detail
        words = t_detail_p.split()
        line1 = " ".join(words[:5])
        line2 = " ".join(words[5:])
        c.drawCentredString(chx + chev_w / 2, arch_y + 32, line1)
        c.drawCentredString(chx + chev_w / 2, arch_y + 16, line2)

    # -------------------------------------------------------------
    # 6. SPLIT CARDS (BOTTOM HALF)
    # -------------------------------------------------------------
    split_h = 810
    split_y = arch_y - split_h - 30
    split_w = (content_width - card_gap) / 2
    
    left_x = margin
    right_x = margin + split_w + card_gap
    
    # ------------------ LEFT CARD: EMPIRICAL PERFORMANCE ------------------
    draw_rounded_rect(c, left_x, split_y, split_w, split_h, 16, CARD_BG, CARD_BORDER, 1.5)
    
    # Title
    c.setFillColor(PRIMARY_BLUE)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(left_x + 30, split_y + split_h - 42, "EMPIRICAL PERFORMANCE & MODEL VALIDATION")
    
    c.setStrokeColor(HexColor("#E2E8F0"))
    c.setLineWidth(1.5)
    c.line(left_x + 30, split_y + split_h - 54, left_x + split_w - 30, split_y + split_h - 54)
    
    # Embed Performance Charts (Composite: Anomaly Score Distribution + Confusion Matrix)
    chart1_path = "docs/figures/anomaly_score_distribution.png"
    if os.path.exists(chart1_path):
        c.drawImage(chart1_path, left_x + 30, split_y + split_h - 390, width=split_w - 60, height=320, preserveAspectRatio=True)
    
    # Metric comparison table / mini-card inside Left Card
    table_y = split_y + split_h - 480
    draw_rounded_rect(c, left_x + 30, table_y, split_w - 60, 75, 8, HexColor("#F8FAFC"), HexColor("#CBD5E1"), 1)
    
    c.setFillColor(PRIMARY_BLUE)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(left_x + 45, table_y + 52, "METRIC BENCHMARK")
    c.drawString(left_x + 230, table_y + 52, "SNORT (SIG)")
    c.drawString(left_x + 410, table_y + 52, "CENTRAL VAE")
    c.drawString(left_x + 600, table_y + 52, "AEGISNET (OURS)")
    
    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica", 13)
    c.drawString(left_x + 45, table_y + 28, "Zero-Day Exploit Recall:")
    c.drawString(left_x + 230, table_y + 28, "0.00% (Blind)")
    c.drawString(left_x + 410, table_y + 28, "92.40%")
    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(HexColor("#0284C7"))
    c.drawString(left_x + 600, table_y + 28, "98.71% (+6.31%)")
    
    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica", 13)
    c.drawString(left_x + 45, table_y + 10, "False Positive Rate:")
    c.drawString(left_x + 230, table_y + 10, "4.85%")
    c.drawString(left_x + 410, table_y + 10, "1.82%")
    c.setFont("Helvetica-Bold", 13)
    c.setFillColor(HexColor("#0284C7"))
    c.drawString(left_x + 600, table_y + 10, "0.38% (Lowest)")

    # Key validation bullet points
    b_y = table_y - 32
    bullets_left = [
        ("Bimodal Latent Reconstruction Separation:", 
         "Normal benign traffic exhibits tight reconstruction error S(x) < 0.85, whereas novel zero-day attacks (Covert DNS, Slowloris) spike to S(x) > 2.50, establishing a clean cutoff at tau = 1.9325."),
        ("0.998 Multi-Domain ROC-AUC:", 
         "Validated across heterogeneous traffic from Enterprise LAN, Cloud Data Center, and Edge IoT subnets with zero disruption to high-throughput legitimate transfers."),
        ("Robust Non-IID FedProx Convergence:", 
         "Proximal parameter mu = 0.01 prevents client drift during federated updates, achieving 99.42% accuracy within 50 rounds under heterogeneous network loads.")
    ]
    
    for title, desc in bullets_left:
        c.setFillColor(ACCENT_BLUE)
        c.circle(left_x + 38, b_y + 4, 4, fill=1, stroke=0)
        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(left_x + 50, b_y, title)
        b_y -= 22
        
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 14)
        words = desc.split()
        lines = []
        cur = []
        for w in words:
            if len(" ".join(cur + [w])) < 78:
                cur.append(w)
            else:
                lines.append(" ".join(cur))
                cur = [w]
        if cur:
            lines.append(" ".join(cur))
            
        for l in lines:
            c.drawString(left_x + 50, b_y, l)
            b_y -= 19
        b_y -= 10

    # ------------------ RIGHT CARD: DISTRIBUTED SDN TOPOLOGY & SOC ------------------
    draw_rounded_rect(c, right_x, split_y, split_w, split_h, 16, CARD_BG, CARD_BORDER, 1.5)
    
    # Title
    c.setFillColor(PRIMARY_BLUE)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(right_x + 30, split_y + split_h - 42, "DISTRIBUTED SDN TOPOLOGY & LIVE SOC CONTROL")
    
    c.setStrokeColor(HexColor("#E2E8F0"))
    c.setLineWidth(1.5)
    c.line(right_x + 30, split_y + split_h - 54, right_x + split_w - 30, split_y + split_h - 54)
    
    # Embed Live SOC Dashboard Screenshot
    dash_path = "docs/dashboard_topology.jpg"
    if os.path.exists(dash_path):
        c.drawImage(dash_path, right_x + 30, split_y + split_h - 390, width=split_w - 60, height=320, preserveAspectRatio=True)
    
    # Mini architecture / operational telemetry box
    soc_box_y = split_y + split_h - 480
    draw_rounded_rect(c, right_x + 30, soc_box_y, split_w - 60, 75, 8, HexColor("#F8FAFC"), HexColor("#CBD5E1"), 1)
    
    c.setFillColor(PRIMARY_BLUE)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(right_x + 45, soc_box_y + 52, "SOC CONTROL PLANE")
    c.drawString(right_x + 250, soc_box_y + 52, "POLLING RATE")
    c.drawString(right_x + 440, soc_box_y + 52, "FLOW PROTOCOL")
    c.drawString(right_x + 630, soc_box_y + 52, "ISOLATION SPEED")
    
    c.setFillColor(TEXT_MAIN)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(right_x + 45, soc_box_y + 24, "Ryu SDN Controller")
    c.drawString(right_x + 250, soc_box_y + 24, "1000 ms (1 Hz)")
    c.drawString(right_x + 440, soc_box_y + 24, "OpenFlow 1.3")
    c.setFillColor(HexColor("#0284C7"))
    c.drawString(right_x + 630, soc_box_y + 24, "4.20 ms Line-Rate")

    # Key SDN operational bullet points
    b_y2 = soc_box_y - 32
    bullets_right = [
        ("Multi-Domain Federated Coordination Fabric:", 
         "Independent Ryu controllers govern Domain 1 (Enterprise Campus s1), Domain 2 (Cloud Data Center s2), and Domain 3 (IoT Subnet s3), exchanging model updates asynchronously via FedProx."),
        ("Real-Time Glassmorphic SOC Operations:", 
         "FastAPI WebSocket streaming renders live topology link health, per-second VAE reconstruction losses, and active OpenFlow reactive drop table enforcement with sub-second feedback."),
        ("Autonomous Tri-State Defense Actions:", 
         "Edge OVS switches execute tri-state flow decisions: immediate Forwarding for known legitimate traffic, Entropy Whitelisting for heavy data backups, and Quarantine Drop for zero-day anomalies.")
    ]
    
    for title, desc in bullets_right:
        c.setFillColor(ACCENT_BLUE)
        c.circle(right_x + 38, b_y2 + 4, 4, fill=1, stroke=0)
        c.setFillColor(TEXT_MAIN)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(right_x + 50, b_y2, title)
        b_y2 -= 22
        
        c.setFillColor(TEXT_MUTED)
        c.setFont("Helvetica", 14)
        words = desc.split()
        lines = []
        cur = []
        for w in words:
            if len(" ".join(cur + [w])) < 78:
                cur.append(w)
            else:
                lines.append(" ".join(cur))
                cur = [w]
        if cur:
            lines.append(" ".join(cur))
            
        for l in lines:
            c.drawString(right_x + 50, b_y2, l)
            b_y2 -= 19
        b_y2 -= 10

    # -------------------------------------------------------------
    # 7. FOOTER BAR (Midnight Navy)
    # -------------------------------------------------------------
    footer_h = 65
    footer_y = 35
    draw_rounded_rect(c, margin, footer_y, content_width, footer_h, 14, FOOTER_BG, HexColor("#1E293B"), 1.5)
    
    # Author & Guide Details (NO COLLEGE NAME!)
    footer_text = "Candidate: NVV RAVI KIRAN (Roll No: 24ME5A4605)   |   Project Guide: Ms. G. VISHNU PRIYANKA, Assistant Professor   |   Academic Year: 2026–2027"
    c.setFillColor(HexColor("#FFFFFF"))
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(WIDTH / 2, footer_y + 24, footer_text)
    
    # Finalize PDF
    c.save()
    print(f"Generated {PDF_PATH} successfully!")

def convert_pdf_to_images():
    print("Converting PDF to high-resolution PNG and JPG images...")
    doc = fitz.open(PDF_PATH)
    page = doc[0]
    
    # 2.0x zoom gives ~3600 x 4800 px (ultra crisp 300 DPI image)
    zoom = 2.0
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=False)
    
    pix.save(PNG_PATH)
    print(f"Saved {PNG_PATH} ({pix.width}x{pix.height})")
    
    # Also save JPG
    im = Image.open(PNG_PATH)
    im.save(JPG_PATH, quality=95)
    print(f"Saved {JPG_PATH}")
    
    # Copy to docs/
    shutil.copy(PDF_PATH, DOCS_PDF)
    shutil.copy(PNG_PATH, DOCS_PNG)
    shutil.copy(JPG_PATH, DOCS_JPG)
    print("All poster assets copied to docs/ successfully!")

if __name__ == "__main__":
    build_pdf()
    convert_pdf_to_images()
