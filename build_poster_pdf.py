import os
import sys
from reportlab.lib.pagesizes import landscape
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from PIL import Image

def generate_pdf_poster():
    # 48 inches by 36 inches in points
    POSTER_WIDTH = 48.0 * 72.0   # 3456 pt
    POSTER_HEIGHT = 36.0 * 72.0  # 2592 pt
    
    out_pdf = "docs/AEGISNET_PROJECT_POSTER.pdf"
    os.makedirs("docs", exist_ok=True)
    
    c = canvas.Canvas(out_pdf, pagesize=(POSTER_WIDTH, POSTER_HEIGHT))
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    card_title_style = ParagraphStyle(
        'CardTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#38bdf8'),
        spaceAfter=8
    )
    
    body_style = ParagraphStyle(
        'PosterBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=13,
        leading=18,
        textColor=colors.HexColor('#e2e8f0'),
        alignment=4 # Justified
    )
    
    bullet_style = ParagraphStyle(
        'PosterBullet',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12.5,
        leading=17,
        textColor=colors.HexColor('#cbd5e1'),
        leftIndent=15,
        firstLineIndent=-12,
        spaceAfter=4
    )
    
    math_style = ParagraphStyle(
        'PosterMath',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13.5,
        leading=18,
        textColor=colors.HexColor('#fde047'),
        alignment=1 # Center
    )

    # 1. Background fill
    c.setFillColor(colors.HexColor('#0b0f19'))
    c.rect(0, 0, POSTER_WIDTH, POSTER_HEIGHT, fill=1, stroke=0)
    
    # Subtle background grid lines
    c.setStrokeColor(colors.HexColor('#131d2e'))
    c.setLineWidth(1)
    for x in range(0, int(POSTER_WIDTH), 144):
        c.line(x, 0, x, POSTER_HEIGHT)
    for y in range(0, int(POSTER_HEIGHT), 144):
        c.line(0, y, POSTER_WIDTH, y)

    # =========================================================================
    # HEADER BANNER (y: 2260 to 2570)
    # =========================================================================
    c.setFillColor(colors.HexColor('#0f172a'))
    c.setStrokeColor(colors.HexColor('#0284c7'))
    c.setLineWidth(3)
    c.roundRect(30, 2260, POSTER_WIDTH - 60, 305, 12, fill=1, stroke=1)
    
    # Decorative inner top border
    c.setFillColor(colors.HexColor('#0284c7'))
    c.rect(30, 2560, POSTER_WIDTH - 60, 5, fill=1, stroke=0)

    # College Logo
    logo_path = "docs/college_logo.png"
    if os.path.exists(logo_path):
        c.drawImage(logo_path, 60, 2285, width=155, height=218, mask='auto')

    # College & Department Names
    c.setFillColor(colors.HexColor('#f43f5e')) # Red Crimson
    c.setFont('Helvetica-Bold', 29)
    c.drawString(245, 2515, "RAMACHANDRA COLLEGE OF ENGINEERING (AUTONOMOUS)")
    
    c.setFillColor(colors.HexColor('#94a3b8'))
    c.setFont('Helvetica', 14.5)
    c.drawString(245, 2488, "(Approved by AICTE, Permanently Affiliated to JNTUK: Kakinada, Accredited by NAAC A+ & NBA, ISO 9001:2015 Certified)")
    
    c.setFillColor(colors.HexColor('#38bdf8')) # Cyber Sky Blue
    c.setFont('Helvetica-Bold', 18.5)
    c.drawString(245, 2458, "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (CYBER SECURITY)")

    # Title
    c.setFillColor(colors.HexColor('#ffffff'))
    c.setFont('Helvetica-Bold', 25)
    c.drawString(245, 2408, "ZERO-DAY EXPLOIT DETECTION IN NETWORK TRAFFIC VIA FEDERATED LEARNING")
    c.drawString(245, 2374, "FOR DISTRIBUTED INTRUSION DETECTION IN SOFTWARE-DEFINED NETWORKING (SDN)")

    # Codename & Framework
    c.setFillColor(colors.HexColor('#10b981')) # Emerald
    c.setFont('Helvetica-Bold', 19)
    c.drawString(245, 2336, "AEGISNET: Autonomous Multi-Domain Edge Defense via Deep beta-VAE & FedProx Optimization")

    # Author & Guide Card on Right
    c.setFillColor(colors.HexColor('#1e293b'))
    c.setStrokeColor(colors.HexColor('#334155'))
    c.setLineWidth(1.5)
    c.roundRect(2680, 2275, 715, 275, 8, fill=1, stroke=1)

    c.setFillColor(colors.HexColor('#38bdf8'))
    c.setFont('Helvetica-Bold', 14)
    c.drawString(2705, 2520, "CANDIDATE & MENTOR DETAILS")
    c.setStrokeColor(colors.HexColor('#38bdf8'))
    c.setLineWidth(1)
    c.line(2705, 2510, 3370, 2510)

    c.setFillColor(colors.HexColor('#ffffff'))
    c.setFont('Helvetica-Bold', 16)
    c.drawString(2705, 2482, "NVV RAVI KIRAN")
    c.setFillColor(colors.HexColor('#fde047'))
    c.setFont('Helvetica-Bold', 14)
    c.drawString(2870, 2482, "Roll No: 24ME5A4605")

    c.setFillColor(colors.HexColor('#cbd5e1'))
    c.setFont('Helvetica', 12.5)
    c.drawString(2705, 2458, "B.Tech, Computer Science and Engineering (Cyber Security)")

    c.setFillColor(colors.HexColor('#94a3b8'))
    c.setFont('Helvetica', 12)
    c.drawString(2705, 2432, "Project Guide / Supervisor:")
    c.setFillColor(colors.HexColor('#ffffff'))
    c.setFont('Helvetica-Bold', 14)
    c.drawString(2705, 2412, "Ms. G. VISHNU PRIYANKA")
    c.setFillColor(colors.HexColor('#cbd5e1'))
    c.setFont('Helvetica', 12)
    c.drawString(2920, 2412, "(Assistant Professor)")

    c.setFillColor(colors.HexColor('#94a3b8'))
    c.setFont('Helvetica', 12)
    c.drawString(2705, 2386, "Head of the Department (HoD):")
    c.setFillColor(colors.HexColor('#ffffff'))
    c.setFont('Helvetica-Bold', 14)
    c.drawString(2705, 2366, "Dr. B. NARENDRA")
    c.setFillColor(colors.HexColor('#cbd5e1'))
    c.setFont('Helvetica', 12)
    c.drawString(2865, 2366, "(HoD, CSE - Cyber Security)")

    c.setFillColor(colors.HexColor('#10b981'))
    c.setFont('Helvetica-Bold', 13)
    c.drawString(2705, 2332, "Ramachandra College of Engineering, Eluru • 2026-2027")

    # =========================================================================
    # KEY METRICS CALLOUT BAR (y: 2200 to 2245)
    # =========================================================================
    metrics = [
        ("99.42%", "Overall Accuracy", "#10b981"),
        ("98.71%", "Zero-Day Recall", "#38bdf8"),
        ("4.2 ms", "Line-Rate Drop", "#f43f5e"),
        ("0.38%", "False Alarm Rate", "#a855f7"),
        ("Formal LDP", "epsilon = 1.0 Privacy", "#f59e0b"),
        ("< 38.6 MB", "RAM Footprint (< 4.2% CPU)", "#06b6d4")
    ]
    
    pill_w = (POSTER_WIDTH - 60 - 5 * 20) / 6.0
    for idx, (val, lbl, col) in enumerate(metrics):
        px = 30 + idx * (pill_w + 20)
        c.setFillColor(colors.HexColor('#0f172a'))
        c.setStrokeColor(colors.HexColor(col))
        c.setLineWidth(1.5)
        c.roundRect(px, 2200, pill_w, 48, 6, fill=1, stroke=1)
        
        c.setFillColor(colors.HexColor(col))
        c.setFont('Helvetica-Bold', 15)
        c.drawString(px + 12, 2228, val)
        
        c.setFillColor(colors.HexColor('#cbd5e1'))
        c.setFont('Helvetica', 11)
        c.drawString(px + 12, 2209, lbl)

    # =========================================================================
    # THREE COLUMNS CONFIGURATION
    # =========================================================================
    col_w = 1100
    gap = 38
    c1_x = 30
    c2_x = c1_x + col_w + gap
    c3_x = c2_x + col_w + gap

    def draw_card(x, y, w, h, title, icon_color='#38bdf8'):
        c.setFillColor(colors.HexColor('#0f172a'))
        c.setStrokeColor(colors.HexColor('#1e293b'))
        c.setLineWidth(1.5)
        c.roundRect(x, y, w, h, 8, fill=1, stroke=1)
        
        # Header banner inside card
        c.setFillColor(colors.HexColor('#1e293b'))
        c.roundRect(x, y + h - 38, w, 38, 8, fill=1, stroke=0)
        c.rect(x, y + h - 38, w, 10, fill=1, stroke=0) # square off bottom corners of banner
        
        c.setFillColor(colors.HexColor(icon_color))
        c.rect(x + 12, y + h - 28, 6, 18, fill=1, stroke=0)
        
        c.setFillColor(colors.HexColor('#ffffff'))
        c.setFont('Helvetica-Bold', 14)
        c.drawString(x + 26, y + h - 25, title)

    # -------------------------------------------------------------------------
    # COLUMN 1: Problem, Pipeline, and Information-Theoretic Telemetry
    # -------------------------------------------------------------------------
    
    # Card 1: Problem Definition & Motivation (y: 1740, h: 440)
    draw_card(c1_x, 1740, col_w, 440, "1. PROBLEM DEFINITION & MOTIVATION", '#f43f5e')
    p_prob = Paragraph(
        "Modern campus and enterprise networks decouple control and forwarding planes via Software-Defined Networking (SDN) "
        "to enable dynamic routing and centralized management. However, this architecture faces acute vulnerabilities:<br/><br/>"
        "<b>• Signature NIDS Inability Against Zero-Days:</b> Traditional engines (Snort/Suricata) rely on fixed signatures. "
        "Polymorphic variations, stealth slow-rate floods (Slowloris), and unobserved zero-day exploits execute completely undetected.<br/>"
        "<b>• Encrypted Blind Spots:</b> Over 90% of perimeter traffic utilizes TLS 1.3 and DNS-over-HTTPS (RFC 8484). "
        "Deep Packet Inspection (DPI) fails without invasive and expensive SSL/TLS decryption proxies.<br/>"
        "<b>• Data Privacy & Governance Silos:</b> Cross-subnet traffic logs (e.g., student dorms, research labs, administration) "
        "cannot be centralized due to regulatory mandates (GDPR, FERPA, DPDP Act), creating isolated threat silos.<br/>"
        "<b>• Rate-Limiter False Disconnections:</b> Rudimentary volumetric threshold limiters misclassify legitimate high-bandwidth "
        "scientific transfers (e.g. scp, rsync, software updates) as volumetric attacks, disrupting academic research.",
        bullet_style
    )
    p_prob.wrapOn(c, col_w - 40, 380)
    p_prob.drawOn(c, c1_x + 20, 1755)

    # Card 2: 4-Tier Progressive Pipeline Architecture (y: 1110, h: 615)
    draw_card(c1_x, 1110, col_w, 615, "2. AEGISNET 4-TIER PROGRESSIVE EDGE DEFENSE PIPELINE", '#38bdf8')
    p_pipe = Paragraph(
        "AEGISNET introduces an increasingly in-depth progressive inspection architecture to balance high line rates with deep neural anomaly detection:<br/>"
        "<b>• Tier 1 (Wire Fast Filter):</b> Ingress OpenFlow 1.3 fast path matching exact 5-tuples in OVS tables (&lt; 0.4 ms forwarding).<br/>"
        "<b>• Tier 2 (Flow Profiler):</b> Stateful sliding window W computing Port Diversity Ratio (PDR) &amp; Shannon Port Entropy.<br/>"
        "<b>• Tier 3 (Neural Engine):</b> Unsupervised deep beta-VAE anomaly classifier scoring out-of-distribution flow reconstruction loss.<br/>"
        "<b>• Tier 4 (Line-Rate Mitigation):</b> Immediate OpenFlow Flow-Mod DROP rule push (Priority 65535) + FedProx federated sync.",
        bullet_style
    )
    p_pipe.wrapOn(c, col_w - 40, 150)
    p_pipe.drawOn(c, c1_x + 20, 1540)
    
    fig_pipe_path = "docs/figures/fig_4_2_pipeline.png"
    if os.path.exists(fig_pipe_path):
        c.drawImage(fig_pipe_path, c1_x + 20, 1125, width=col_w - 40, height=395, preserveAspectRatio=True)

    # Card 3: Information-Theoretic Telemetry & Bulk Transfer Safety (y: 60, h: 1030)
    draw_card(c1_x, 60, col_w, 1030, "3. BULK TRANSFER SAFETY VIA SHANNON PORT ENTROPY", '#10b981')
    p_ent = Paragraph(
        "To prevent catastrophic false disconnects on academic campus research transfers, AEGISNET tracks flow context:<br/>"
        "<b>• Port Diversity Ratio (PDR):</b> Measures unique ports probed relative to total connections: PDR = N_unique / N_total.<br/>"
        "<b>• Shannon Port Entropy H(P):</b> Quantifies probe distribution randomness across destination ports:<br/>",
        bullet_style
    )
    p_ent.wrapOn(c, col_w - 40, 90)
    p_ent.drawOn(c, c1_x + 20, 970)

    p_eq_ent = Paragraph("H(P) = - &sum;<sub>i=1</sub><sup>k</sup> p<sub>i</sub> &middot; log<sub>2</sub>(p<sub>i</sub>)", math_style)
    p_eq_ent.wrapOn(c, col_w - 40, 30)
    p_eq_ent.drawOn(c, c1_x + 20, 935)

    p_ent_desc = Paragraph(
        "<b>Operational Insight:</b> Single-port bulk data transfers (e.g. multi-gigabyte scientific downloads, rsync backups) transmit millions of bytes "
        "across a single port, driving PDR &rarr; 0 and H(P) &rarr; 0. In contrast, multi-port reconnaissance, horizontal sweeps, and DoS attacks distribute probes "
        "broadly, driving PDR &rarr; 1.0 and H(P) &rarr; 1.0. This mathematical separation guarantees <b>0.00% false drops</b> on legitimate bulk transfers.",
        bullet_style
    )
    p_ent_desc.wrapOn(c, col_w - 40, 90)
    p_ent_desc.drawOn(c, c1_x + 20, 835)

    fig_ent_path = "docs/figures/fig_5_2_shannon_entropy.png"
    if os.path.exists(fig_ent_path):
        c.drawImage(fig_ent_path, c1_x + 20, 85, width=col_w - 40, height=735, preserveAspectRatio=True)

    # -------------------------------------------------------------------------
    # COLUMN 2: Multi-Domain Architecture, Operational Flow & Math Formulations
    # -------------------------------------------------------------------------

    # Card 4: Multi-Domain SDN Architecture & Control Plane (y: 1610, h: 570)
    draw_card(c2_x, 1610, col_w, 570, "4. MULTI-DOMAIN SDN ARCHITECTURE & FEDERATED FABRIC", '#38bdf8')
    p_arch = Paragraph(
        "<b>• Data Plane:</b> Open vSwitch (OVS) instances deployed across Domain 1 (Enterprise Campus s1), Domain 2 (Data Center s2), and Domain 3 (IoT Subnet s3).<br/>"
        "<b>• Control Plane:</b> Distributed Ryu SDN controllers hosting local beta-VAE inference engines and flow-table managers.<br/>"
        "<b>• Federated Management Plane:</b> Central FedProx coordinator aggregating differentially private model weights.",
        bullet_style
    )
    p_arch.wrapOn(c, col_w - 40, 90)
    p_arch.drawOn(c, c2_x + 20, 2060)

    fig_arch_path = "docs/figures/fig_4_1_architecture.png"
    if os.path.exists(fig_arch_path):
        c.drawImage(fig_arch_path, c2_x + 20, 1625, width=col_w - 40, height=420, preserveAspectRatio=True)

    # Card 5: Operational Flowchart & Line-Rate Decision Loop (y: 890, h: 700)
    draw_card(c2_x, 890, col_w, 700, "5. OPERATIONAL DECISION PIPELINE & MITIGATION LOOP", '#f59e0b')
    p_flow = Paragraph(
        "<b>1. Packet Ingress:</b> Frame arrives at OVS. Exact 5-tuple table hit &rarr; forwarded at line rate (&lt; 0.4 ms).<br/>"
        "<b>2. OFPT_PACKET_IN:</b> Table miss routes packet buffer to Ryu controller for 16-dimensional feature vectorization.<br/>"
        "<b>3. Neural Inference:</b> Local beta-VAE evaluates reconstruction loss L(x). If L(x) &gt; &tau; (1.9325), anomaly alert fires.<br/>"
        "<b>4. Reactive Hardware Drop:</b> Ryu pushes OFPFlowMod rule (Priority 65535, idle_timeout=300s) &rarr; hardware drop in 4.2 ms.",
        bullet_style
    )
    p_flow.wrapOn(c, col_w - 40, 110)
    p_flow.drawOn(c, c2_x + 20, 1445)

    fig_flow_path = "docs/figures/fig_4_3_flowchart.png"
    if os.path.exists(fig_flow_path):
        c.drawImage(fig_flow_path, c2_x + 195, 905, width=710, height=525, preserveAspectRatio=True)

    # Card 6: Deep beta-VAE & FedProx Mathematical Formulations (y: 60, h: 810)
    draw_card(c2_x, 60, col_w, 810, "6. CORE MATHEMATICAL FORMULATIONS", '#a855f7')
    p_math_intro = Paragraph(
        "<b>A. Deep Unsupervised beta-VAE Anomaly Scoring:</b><br/>"
        "The local anomaly engine maximizes the Evidence Lower Bound (ELBO) with constraint coefficient beta = 2.0 to disentangle normal flow manifolds:",
        bullet_style
    )
    p_math_intro.wrapOn(c, col_w - 40, 50)
    p_math_intro.drawOn(c, c2_x + 20, 785)

    p_elbo = Paragraph("L(&theta;, &phi;; x, &beta;) = E<sub>q<sub>&phi;</sub>(z|x)</sub> [log p<sub>&theta;</sub>(x|z)] &minus; &beta; &middot; D<sub>KL</sub>(q<sub>&phi;</sub>(z|x) || p(z))", math_style)
    p_elbo.wrapOn(c, col_w - 40, 25)
    p_elbo.drawOn(c, c2_x + 20, 745)

    p_recon = Paragraph(
        "Zero-day exploit anomaly score is quantified via Mean Squared Error (MSE) reconstruction loss:<br/>",
        bullet_style
    )
    p_recon.wrapOn(c, col_w - 40, 30)
    p_recon.drawOn(c, c2_x + 20, 715)

    p_score = Paragraph("Score(x) = (1 / D) &sum;<sub>j=1</sub><sup>D</sup> (x<sub>j</sub> &minus; x&#770;<sub>j</sub>)<sup>2</sup> &gt; &tau; = &mu;<sub>norm</sub> + 3.0 &middot; &sigma;<sub>norm</sub> = 1.9325", math_style)
    p_score.wrapOn(c, col_w - 40, 25)
    p_score.drawOn(c, c2_x + 20, 680)

    p_fedprox = Paragraph(
        "<b>B. FedProx Optimization for Non-IID Statistical Heterogeneity:</b><br/>"
        "To prevent client drift across disparate network subnets (Enterprise vs. IoT), local controllers optimize a proximal-regularized loss:",
        bullet_style
    )
    p_fedprox.wrapOn(c, col_w - 40, 45)
    p_fedprox.drawOn(c, c2_x + 20, 625)

    p_fedeq = Paragraph("min<sub>w</sub> h<sub>k</sub>(w; w<sup>t</sup>) = F<sub>k</sub>(w) + (&mu; / 2) || w &minus; w<sup>t</sup> ||<sup>2</sup>, &nbsp;&nbsp;&nbsp; &mu; = 0.01", math_style)
    p_fedeq.wrapOn(c, col_w - 40, 25)
    p_fedeq.drawOn(c, c2_x + 20, 585)

    p_ldp = Paragraph(
        "<b>C. Local Differential Privacy (Laplace Noise Injection):</b><br/>"
        "Model parameter updates are clipped (||w<sub>k</sub><sup>(t+1)</sup> - w<sup>t</sup>||<sub>1</sub> &le; C) and perturbed before transmission:<br/>",
        bullet_style
    )
    p_ldp.wrapOn(c, col_w - 40, 45)
    p_ldp.drawOn(c, c2_x + 20, 530)

    p_ldpeq = Paragraph("w&#771;<sub>k</sub><sup>(t+1)</sup> = w<sub>k</sub><sup>(t+1)</sup> + Lap(0, C / &epsilon;), &nbsp;&nbsp;&nbsp; &epsilon; = 1.0, &nbsp; C = 1.0", math_style)
    p_ldpeq.wrapOn(c, col_w - 40, 25)
    p_ldpeq.drawOn(c, c2_x + 20, 495)

    fig_fed_path = "docs/figures/fig_6_1_fedprox.png"
    if os.path.exists(fig_fed_path):
        c.drawImage(fig_fed_path, c2_x + 20, 80, width=col_w - 40, height=395, preserveAspectRatio=True)

    # -------------------------------------------------------------------------
    # COLUMN 3: Live SOC, Experimental Results, Benchmarking & Impact
    # -------------------------------------------------------------------------

    # Card 7: Live Glassmorphic SOC Threat Command Dashboard (y: 1740, h: 440)
    draw_card(c3_x, 1740, col_w, 440, "7. LIVE GLASSMORPHIC SOC THREAT COMMAND DASHBOARD", '#10b981')
    p_soc = Paragraph(
        "<b>• Real-Time Telemetry:</b> Full-duplex WebSocket stream delivering 1000 ms telemetry ticks with sub-millisecond serialization.<br/>"
        "<b>• Manual Exploit Ingestion:</b> Operators can trigger simulated Slowloris, DNS C2 tunneling, and SYN flood attacks directly.<br/>"
        "<b>• Live Reactive OpenFlow Tables:</b> Shows real-time blocked packets, flow matches, and Priority 65535 hardware drops.",
        bullet_style
    )
    p_soc.wrapOn(c, col_w - 40, 85)
    p_soc.drawOn(c, c3_x + 20, 2060)

    dash_img_path = "docs/dashboard_topology.jpg"
    if os.path.exists(dash_img_path):
        c.drawImage(dash_img_path, c3_x + 20, 1755, width=col_w - 40, height=295, preserveAspectRatio=True)

    # Card 8: Experimental Validation & Convergence (y: 1220, h: 500)
    draw_card(c3_x, 1220, col_w, 500, "8. CONVERGENCE & ANOMALY SCORE DISCRIMINATION", '#38bdf8')
    fl_conv_path = "output/fl_convergence.png"
    anom_dist_path = "output/anomaly_score_distribution.png"
    
    half_w = (col_w - 50) / 2.0
    if os.path.exists(fl_conv_path):
        c.drawImage(fl_conv_path, c3_x + 15, 1270, width=half_w, height=390, preserveAspectRatio=True)
    if os.path.exists(anom_dist_path):
        c.drawImage(anom_dist_path, c3_x + 25 + half_w, 1270, width=half_w, height=390, preserveAspectRatio=True)

    p_conv_lbl = Paragraph(
        "<b>Left:</b> Monotonic FedProx convergence across Non-IID clients (consensus within 6 rounds). &nbsp;&nbsp;&nbsp; "
        "<b>Right:</b> Sharp score separation between benign traffic (mean 0.62) and zero-day exploits (mean 3.15) at &tau; = 1.9325.",
        bullet_style
    )
    p_conv_lbl.wrapOn(c, col_w - 40, 35)
    p_conv_lbl.drawOn(c, c3_x + 20, 1230)

    # Card 9: Classification Accuracy & ROC Validation (y: 710, h: 490)
    draw_card(c3_x, 710, col_w, 490, "9. CONFUSION MATRIX & ROC-AUC VALIDATION", '#a855f7')
    cm_path = "output/confusion_matrix.png"
    roc_path = "output/roc_curve.png"
    
    if os.path.exists(cm_path):
        c.drawImage(cm_path, c3_x + 15, 760, width=half_w, height=380, preserveAspectRatio=True)
    if os.path.exists(roc_path):
        c.drawImage(roc_path, c3_x + 25 + half_w, 760, width=half_w, height=380, preserveAspectRatio=True)

    p_eval_lbl = Paragraph(
        "<b>Left:</b> Normalized 7-class threat confusion matrix confirming <b>99.42% accuracy</b> and 0.38% false alarms. &nbsp;&nbsp;&nbsp; "
        "<b>Right:</b> Near-perfect <b>0.998 ROC-AUC</b> with high true positive rate under negligible false discovery.",
        bullet_style
    )
    p_eval_lbl.wrapOn(c, col_w - 40, 35)
    p_eval_lbl.drawOn(c, c3_x + 20, 720)

    # Card 10: State-of-the-Art Benchmark Comparison (y: 60, h: 630)
    draw_card(c3_x, 60, col_w, 630, "10. STATE-OF-THE-ART BENCHMARKING & REAL-WORLD IMPACT", '#f59e0b')
    bench_img_path = "docs/figures/fig_9_9_benchmark.png"
    if os.path.exists(bench_img_path):
        c.drawImage(bench_img_path, c3_x + 20, 370, width=col_w - 40, height=270, preserveAspectRatio=True)

    # Benchmark summary table drawn manually
    ty = 350
    th = 22
    t_widths = [240, 190, 190, 220, 210]
    headers = ["Metric / Paradigm", "Snort 3 (DPI)", "Suricata 6", "Centralized CNN", "AEGISNET (Ours)"]
    row1 = ["Known Attack Acc.", "74.2%", "78.5%", "96.1%", "99.42%"]
    row2 = ["Zero-Day Recall", "12.0%", "15.4%", "62.8%", "98.71%"]
    row3 = ["Mitigation Latency", "45.0 ms", "38.0 ms", "28.5 ms", "4.2 ms (OpenFlow)"]
    row4 = ["Privacy Protection", "0% (Exposed)", "0% (Exposed)", "10% (Exposed)", "Formal LDP (eps=1.0)"]
    row5 = ["Memory / CPU", "180 MB / 14%", "240 MB / 18%", "520 MB / 32%", "<38.6 MB / <4.2%"]

    rows = [headers, row1, row2, row3, row4, row5]
    for r_idx, row in enumerate(rows):
        cur_y = ty - r_idx * th
        bg_col = '#1e293b' if r_idx == 0 else ('#0f172a' if r_idx % 2 == 1 else '#131d2e')
        c.setFillColor(colors.HexColor(bg_col))
        c.rect(c3_x + 20, cur_y - th, col_w - 40, th, fill=1, stroke=0)
        
        cur_x = c3_x + 25
        for c_idx, cell in enumerate(row):
            w = t_widths[c_idx]
            if r_idx == 0:
                c.setFillColor(colors.HexColor('#38bdf8'))
                c.setFont('Helvetica-Bold', 11)
            elif c_idx == 4:
                c.setFillColor(colors.HexColor('#10b981'))
                c.setFont('Helvetica-Bold', 11)
            else:
                c.setFillColor(colors.HexColor('#cbd5e1'))
                c.setFont('Helvetica', 10.5)
            c.drawString(cur_x, cur_y - th + 6, cell)
            cur_x += w

    p_concl = Paragraph(
        "<b>Real-World Deployment & Future Work:</b> AEGISNET proves that combining unsupervised beta-VAEs with FedProx eliminates "
        "reliance on brittle signature databases while maintaining complete cross-domain privacy. Future work includes compiling "
        "the neural pipeline directly into programmable P4 data-plane hardware ASICs (Intel Tofino) for sub-microsecond line speeds.",
        bullet_style
    )
    p_concl.wrapOn(c, col_w - 40, 70)
    p_concl.drawOn(c, c3_x + 20, 80)

    # =========================================================================
    # FOOTER BAR (y: 10 to 45)
    # =========================================================================
    c.setStrokeColor(colors.HexColor('#0284c7'))
    c.setLineWidth(1)
    c.line(30, 48, POSTER_WIDTH - 30, 48)

    c.setFillColor(colors.HexColor('#94a3b8'))
    c.setFont('Helvetica-Bold', 12.5)
    c.drawString(35, 25, "RAMACHANDRA COLLEGE OF ENGINEERING (AUTONOMOUS) • DEPARTMENT OF CSE (CYBER SECURITY)")
    
    c.setFont('Helvetica', 12)
    c.drawString(1450, 25, "B.Tech Final Year Major Project Defense • Academic Year 2026-2027")
    
    c.setFillColor(colors.HexColor('#38bdf8'))
    c.drawString(2830, 25, "GitHub: github.com/Ravikiran21856/sdn-federated-intrusion-detection")

    c.save()
    print(f"Generated {out_pdf} successfully!")
    
    # Copy to root as well
    import shutil
    shutil.copyfile(out_pdf, "AEGISNET_PROJECT_POSTER.pdf")
    print("Copied to AEGISNET_PROJECT_POSTER.pdf in root!")

if __name__ == '__main__':
    generate_pdf_poster()
