import os
import sys
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_deck(output_filename):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6] # completely blank layout

    # Color Palette Definitions
    COLOR_BG = RGBColor(10, 15, 30)         # Deep slate/navy #0a0f1e
    COLOR_CARD = RGBColor(18, 26, 47)       # Dark container #121a2f
    COLOR_CARD_BORDER = RGBColor(40, 54, 85)# Border #283655
    COLOR_TEXT_WHITE = RGBColor(255, 255, 255)
    COLOR_TEXT_MUTED = RGBColor(160, 174, 192) # #a0aec0
    COLOR_TEXT_CYAN = RGBColor(56, 189, 248)   # #38bdf8
    COLOR_ACCENT_RED = RGBColor(239, 68, 68)   # #ef4444
    COLOR_ACCENT_GREEN = RGBColor(16, 185, 129)# #10b981
    COLOR_ACCENT_GOLD = RGBColor(245, 158, 11) # #f59e0b

    def add_slide_base(prs, category_text, title_text, slide_num, total_slides=20):
        slide = prs.slides.add_slide(blank_layout)
        
        # 1. Full-screen background
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLOR_BG
        bg.line.color.rgb = COLOR_BG

        # 2. Header Bar Background
        header_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.4), Inches(12.133), Inches(0.9))
        header_bar.fill.solid()
        header_bar.fill.fore_color.rgb = RGBColor(15, 23, 42)
        header_bar.line.color.rgb = COLOR_CARD_BORDER

        # Header Text Box
        tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.42), Inches(11.7), Inches(0.85))
        tf = tx_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        # Category Paragraph
        p_cat = tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(9.5)
        p_cat.font.bold = True
        p_cat.font.color.rgb = COLOR_TEXT_CYAN
        p_cat.space_after = Pt(2)

        # Title Paragraph
        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = Pt(17)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_TEXT_WHITE

        # 3. Footer Bar
        footer_line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(7.05), Inches(12.133), Inches(0.02))
        footer_line.fill.solid()
        footer_line.fill.fore_color.rgb = RGBColor(30, 41, 59)
        footer_line.line.color.rgb = RGBColor(30, 41, 59)

        f_tx = slide.shapes.add_textbox(Inches(0.6), Inches(7.1), Inches(9.0), Inches(0.3))
        p_f = f_tx.text_frame.paragraphs[0]
        p_f.text = "AEGISNET • Zero-Day Exploit Detection in SDN via Federated Learning • NVV RAVI KIRAN (24ME5A4605)"
        p_f.font.size = Pt(8.5)
        p_f.font.color.rgb = RGBColor(100, 116, 139)

        f_page = slide.shapes.add_textbox(Inches(10.0), Inches(7.1), Inches(2.733), Inches(0.3))
        p_pg = f_page.text_frame.paragraphs[0]
        p_pg.alignment = PP_ALIGN.RIGHT
        p_pg.text = f"Slide {slide_num} of {total_slides}"
        p_pg.font.size = Pt(8.5)
        p_pg.font.bold = True
        p_pg.font.color.rgb = COLOR_TEXT_CYAN

        return slide

    def add_left_card(slide, title, bullets, badges=None):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.45), Inches(6.0), Inches(5.45))
        card.fill.solid()
        card.fill.fore_color.rgb = COLOR_CARD
        card.line.color.rgb = COLOR_CARD_BORDER
        card.line.width = Pt(1.2)

        tx_box = slide.shapes.add_textbox(Inches(0.85), Inches(1.65), Inches(5.5), Inches(5.0))
        tf = tx_box.text_frame
        tf.word_wrap = True

        p_ct = tf.paragraphs[0]
        p_ct.text = title
        p_ct.font.size = Pt(14)
        p_ct.font.bold = True
        p_ct.font.color.rgb = COLOR_TEXT_CYAN
        p_ct.space_after = Pt(10)

        for b_title, b_desc in bullets:
            p_b = tf.add_paragraph()
            p_b.text = f"•  {b_title}: "
            p_b.font.size = Pt(10)
            p_b.font.bold = True
            p_b.font.color.rgb = COLOR_TEXT_WHITE
            p_b.space_after = Pt(6)
            
            # Add description
            run = p_b.add_run()
            run.text = b_desc
            run.font.bold = False
            run.font.color.rgb = COLOR_TEXT_MUTED

        if badges:
            tf.add_paragraph().space_after = Pt(4)
            p_bdg = tf.add_paragraph()
            p_bdg.text = "KEY PERFORMANCE HIGHLIGHTS:"
            p_bdg.font.size = Pt(9)
            p_bdg.font.bold = True
            p_bdg.font.color.rgb = COLOR_ACCENT_GOLD
            p_bdg.space_after = Pt(4)

            for b_lbl, b_val in badges:
                p_bitem = tf.add_paragraph()
                p_bitem.text = f"   ▸ {b_lbl}: {b_val}"
                p_bitem.font.size = Pt(9.5)
                p_bitem.font.bold = True
                p_bitem.font.color.rgb = COLOR_ACCENT_GREEN
                p_bitem.space_after = Pt(2)

    def add_right_image_card(slide, img_path, caption_title, caption_text=""):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(1.45), Inches(5.933), Inches(5.45))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(13, 19, 36)
        card.line.color.rgb = COLOR_CARD_BORDER
        card.line.width = Pt(1.2)

        if os.path.exists(img_path):
            with Image.open(img_path) as im:
                w_px, h_px = im.size
            aspect = w_px / h_px

            max_w = 5.5
            max_h = 4.3

            if aspect > (max_w / max_h):
                fit_w = max_w
                fit_h = max_w / aspect
            else:
                fit_h = max_h
                fit_w = max_h * aspect

            x_pos = 6.8 + (5.933 - fit_w) / 2.0
            y_pos = 1.6 + (4.3 - fit_h) / 2.0

            slide.shapes.add_picture(img_path, Inches(x_pos), Inches(y_pos), width=Inches(fit_w), height=Inches(fit_h))

        # Caption text
        tx_box = slide.shapes.add_textbox(Inches(6.95), Inches(6.1), Inches(5.633), Inches(0.7))
        tf = tx_box.text_frame
        tf.word_wrap = True
        p_c1 = tf.paragraphs[0]
        p_c1.alignment = PP_ALIGN.CENTER
        p_c1.text = caption_title
        p_c1.font.size = Pt(9.5)
        p_c1.font.bold = True
        p_c1.font.color.rgb = COLOR_TEXT_WHITE

        if caption_text:
            p_c2 = tf.add_paragraph()
            p_c2.alignment = PP_ALIGN.CENTER
            p_c2.text = caption_text
            p_c2.font.size = Pt(8.5)
            p_c2.font.color.rgb = COLOR_TEXT_MUTED

    # =========================================================================
    # SLIDE 1: TITLE SLIDE
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = COLOR_BG
    bg1.line.color.rgb = COLOR_BG

    # College Gear Logo
    logo_path = 'docs/college_logo.png'
    if os.path.exists(logo_path):
        s1.shapes.add_picture(logo_path, Inches(0.9), Inches(0.6), height=Inches(1.3))

    # College Header
    tx_col = s1.shapes.add_textbox(Inches(2.2), Inches(0.55), Inches(10.2), Inches(1.3))
    tf_col = tx_col.text_frame
    tf_col.word_wrap = True
    p1 = tf_col.paragraphs[0]
    p1.text = "RAMACHANDRA COLLEGE OF ENGINEERING (AUTONOMOUS)"
    p1.font.size = Pt(17)
    p1.font.bold = True
    p1.font.color.rgb = COLOR_ACCENT_RED
    p2 = tf_col.add_paragraph()
    p2.text = "Approved by AICTE, Permanently Affiliated to JNTUK: Kakinada | Accredited by NAAC A+ & NBA"
    p2.font.size = Pt(10)
    p2.font.color.rgb = COLOR_TEXT_CYAN
    p3 = tf_col.add_paragraph()
    p3.text = "Department of Computer Science and Engineering (Cyber Security) • Academic Year 2026–2027"
    p3.font.size = Pt(9.5)
    p3.font.color.rgb = COLOR_TEXT_MUTED

    # Project Title Card
    t_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(2.1), Inches(11.533), Inches(2.35))
    t_card.fill.solid()
    t_card.fill.fore_color.rgb = RGBColor(15, 23, 42)
    t_card.line.color.rgb = COLOR_TEXT_CYAN
    t_card.line.width = Pt(1.5)

    tx_tit = s1.shapes.add_textbox(Inches(1.1), Inches(2.2), Inches(11.133), Inches(2.1))
    tf_tit = tx_tit.text_frame
    tf_tit.word_wrap = True
    p_tag = tf_tit.paragraphs[0]
    p_tag.text = "BACHELOR OF TECHNOLOGY • MAJOR PROJECT DISSERTATION"
    p_tag.font.size = Pt(10.5)
    p_tag.font.bold = True
    p_tag.font.color.rgb = COLOR_ACCENT_GOLD
    p_tag.space_after = Pt(4)

    p_maint = tf_tit.add_paragraph()
    p_maint.text = "ZERO-DAY EXPLOIT DETECTION IN NETWORK TRAFFIC VIA FEDERATED LEARNING FOR DISTRIBUTED INTRUSION DETECTION IN SOFTWARE-DEFINED NETWORKING ENVIRONMENTS"
    p_maint.font.size = Pt(17)
    p_maint.font.bold = True
    p_maint.font.color.rgb = COLOR_TEXT_WHITE
    p_maint.space_after = Pt(4)

    p_subt = tf_tit.add_paragraph()
    p_subt.text = "Framework: AEGISNET • Autonomous Deep β-VAE & FedProx Line-Rate OpenFlow 1.3 Mitigation Engine"
    p_subt.font.size = Pt(11)
    p_subt.font.color.rgb = COLOR_TEXT_CYAN

    # Candidate Card (Left)
    c_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(4.7), Inches(5.6), Inches(2.2))
    c_card.fill.solid()
    c_card.fill.fore_color.rgb = COLOR_CARD
    c_card.line.color.rgb = COLOR_CARD_BORDER
    c_card.line.width = Pt(1.2)

    tx_cand = s1.shapes.add_textbox(Inches(1.15), Inches(4.85), Inches(5.1), Inches(1.9))
    tf_cand = tx_cand.text_frame
    p_c_head = tf_cand.paragraphs[0]
    p_c_head.text = "SUBMITTED BY:"
    p_c_head.font.size = Pt(10)
    p_c_head.font.bold = True
    p_c_head.font.color.rgb = COLOR_TEXT_CYAN
    p_c_head.space_after = Pt(4)

    p_c_name = tf_cand.add_paragraph()
    p_c_name.text = "NVV RAVI KIRAN"
    p_c_name.font.size = Pt(15)
    p_c_name.font.bold = True
    p_c_name.font.color.rgb = COLOR_TEXT_WHITE

    p_c_roll = tf_cand.add_paragraph()
    p_c_roll.text = "Roll No: 24ME5A4605"
    p_c_roll.font.size = Pt(12)
    p_c_roll.font.bold = True
    p_c_roll.font.color.rgb = COLOR_ACCENT_GREEN

    p_c_dept = tf_cand.add_paragraph()
    p_c_dept.text = "B.Tech in Computer Science and Engineering (Cyber Security)"
    p_c_dept.font.size = Pt(9.5)
    p_c_dept.font.color.rgb = COLOR_TEXT_MUTED

    # Mentor Card (Right)
    m_card = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.833), Inches(4.7), Inches(5.6), Inches(2.2))
    m_card.fill.solid()
    m_card.fill.fore_color.rgb = COLOR_CARD
    m_card.line.color.rgb = COLOR_CARD_BORDER
    m_card.line.width = Pt(1.2)

    tx_mentor = s1.shapes.add_textbox(Inches(7.1), Inches(4.85), Inches(5.1), Inches(1.9))
    tf_mentor = tx_mentor.text_frame
    p_m_head = tf_mentor.paragraphs[0]
    p_m_head.text = "UNDER THE ESTEEMED GUIDANCE OF:"
    p_m_head.font.size = Pt(10)
    p_m_head.font.bold = True
    p_m_head.font.color.rgb = COLOR_TEXT_CYAN
    p_m_head.space_after = Pt(4)

    p_m_name = tf_mentor.add_paragraph()
    p_m_name.text = "Ms. G. VISHNU PRIYANKA"
    p_m_name.font.size = Pt(14)
    p_m_name.font.bold = True
    p_m_name.font.color.rgb = COLOR_TEXT_WHITE

    p_m_pos = tf_mentor.add_paragraph()
    p_m_pos.text = "Assistant Professor, Dept. of CSE (Cyber Security)"
    p_m_pos.font.size = Pt(10)
    p_m_pos.font.color.rgb = COLOR_TEXT_MUTED

    p_m_hod = tf_mentor.add_paragraph()
    p_m_hod.text = "Head of Department: Dr. B. NARENDRA, HoD CSE (Cyber Security)"
    p_m_hod.font.size = Pt(9.5)
    p_m_hod.font.bold = True
    p_m_hod.font.color.rgb = COLOR_ACCENT_GOLD

    # =========================================================================
    # SLIDE 2: PROBLEM STATEMENT & MOTIVATION
    # =========================================================================
    s2 = add_slide_base(prs, "Problem Definition & Cyber Threat Landscape", "The Zero-Day Vulnerability Crisis in Software-Defined Networks", 2)
    s2_bullets = [
        ("The Zero-Day Dilemma", "Novel attacks and polymorphic exploits lack known signatures in public CVE/Snort rules. On Day 0, signature matching fails completely (0% recall)."),
        ("Data Silo & Privacy Regulations", "GDPR, HIPAA, and FERPA strictly prohibit transmitting raw network traffic across organizational boundaries (e.g. Campus, Hospital, Data Center)."),
        ("SDN Control-Plane Saturation", "Novel attack flows trigger endless OFPT_PACKET_IN messages, causing controller memory exhaustion, switch buffer bloat, and total network paralysis."),
        ("Latency-Induced Exploitation Windows", "Manual human SOC triage and out-of-band firewall updates take minutes to hours, allowing rapid malware lateral movement and data exfiltration.")
    ]
    s2_badges = [
        ("Traditional NIDS Zero-Day Recall", "0% – 15.4% (Critical Blindspot)"),
        ("Average Manual SOC Triage Delay", "15 – 45 Minutes"),
        ("Cross-Subnet Data Privacy", "Violated by Central Telemetry Pooling")
    ]
    add_left_card(s2, "Critical SDN Security Bottlenecks", s2_bullets, s2_badges)
    # Right visual card with diagram / stats
    add_right_image_card(s2, 'docs/figures/fig_2_1_evolution.png', "Fig 2.1: Evolution of Network Intrusion Detection Paradigms", "From signature DPI to deep learning, culminating in AEGISNET federated SDN defense.")

    # =========================================================================
    # SLIDE 3: EXISTING APPROACHES VS LIMITATIONS
    # =========================================================================
    s3 = add_slide_base(prs, "Literature Survey & Gap Analysis", "Limitations of Existing Intrusion Detection Frameworks", 3)
    s3_bullets = [
        ("Signature-Based DPI (Snort/Suricata)", "Relies on plaintext string matching and regular expressions. Completely blinded by TLS 1.3/DoH encryption and novel payload variations."),
        ("Shallow Machine Learning (RF/SVM)", "Requires manual feature engineering. Exhibits high false alarm rates (>8%) on benign drifts and struggles to generalize across non-IID subnets."),
        ("Centralized Deep Learning (CNN/LSTM)", "Demands central aggregation of raw packet data, exposing enterprises to severe privacy liabilities and backhaul bandwidth choking."),
        ("Vanilla Federated Learning (FedAvg)", "Suffers from objective divergence and catastrophic client drift when network subnets have non-identical (non-IID) traffic distributions.")
    ]
    s3_badges = [
        ("Snort False Alarm Rate", "8.4% (Severe Alert Fatigue)"),
        ("Suricata Zero-Day Detection", "15.4% (Misses Stealth Exploits)"),
        ("Centralized DL Privacy Score", "0% (Raw Telemetry Pooling)")
    ]
    add_left_card(s3, "Systemic Architecture Flaws", s3_bullets, s3_badges)
    add_right_image_card(s3, 'docs/figures/fig_9_9_benchmark.png', "Fig 9.9: Comparative Benchmarking Across Detection Paradigms", "AEGISNET delivers superior accuracy, zero-day resilience, and line-rate hardware isolation.")

    # =========================================================================
    # SLIDE 4: PROPOSED SOLUTION - AEGISNET FRAMEWORK
    # =========================================================================
    s4 = add_slide_base(prs, "Proposed System & Architectural Innovation", "AEGISNET: Autonomous Federated SDN Intrusion Defense", 4)
    s4_bullets = [
        ("Deep Unsupervised β-VAE", "Trained strictly on normal benign traffic. Learns the underlying legitimate manifold and flags zero-day exploits through high reconstruction error."),
        ("FedProx Federated Optimization", "Injects proximal regularization (μ ||w - w^t||^2) to guarantee mathematical convergence across non-IID enterprise, cloud, and IoT partitions."),
        ("Local Differential Privacy (LDP)", "Perturbs parameter updates via Laplace noise (ε = 1.0) before broadcast, mathematically preventing model inversion and reconstruction attacks."),
        ("Line-Rate OpenFlow 1.3 Mitigation", "Autonomously installs Priority 65535 DROP flow entries into Open vSwitch hardware pipelines within 4.2 milliseconds at line rate.")
    ]
    s4_badges = [
        ("Overall Detection Accuracy", "99.4% (CSE-CIC-IDS2018 Validated)"),
        ("Zero-Day Exploit Recall", "98.7% (Unsupervised Detection)"),
        ("Autonomous Mitigation Latency", "4.2 Milliseconds (Hardware Drop)")
    ]
    add_left_card(s4, "4 Core Architectural Pillars", s4_bullets, s4_badges)
    add_right_image_card(s4, 'docs/figures/fig_4_2_pipeline.png', "Fig 4.2: 4-Tier Zero-Day Federated Pipeline Architecture", "From OpenFlow wire ingress and flow profiling to β-VAE inference and line-rate mitigation.")

    # =========================================================================
    # SLIDE 5: MULTI-DOMAIN SYSTEM ARCHITECTURE
    # =========================================================================
    s5 = add_slide_base(prs, "System Architecture & Deployment Topology", "Multi-Domain SDN Data, Control & Federated Planes", 5)
    s5_bullets = [
        ("Data Plane (Forwarding Fabric)", "Open vSwitch (OVS) instances deployed across Domain 1 (Enterprise Campus s1), Domain 2 (Cloud Data Center s2), and Domain 3 (IoT Edge Subnet s3)."),
        ("Control Plane (Distributed Ryu Controllers)", "Ryu SDN controllers (C1, C2, C3) extract 5-tuple flow telemetry and Shannon entropy from packet-in events without packet decryption."),
        ("Federated Coordination Plane", "Central FedProx Aggregator orchestrates secure cross-silo weight federation, non-IID model updates, and global parameter broadcasting."),
        ("Closed-Loop Feedback Channel", "When local reconstruction error exceeds threshold τ, Ryu controller immediately pushes reactive OpenFlow flow-mod rules to isolate the threat.")
    ]
    s5_badges = [
        ("Supported Protocol", "OpenFlow 1.3 (RFC 0x04)"),
        ("Cross-Domain Privacy", "Local DP Guaranteed (ε = 1.0)"),
        ("Line-Rate Throughput", "Zero Delay for Benign Flows")
    ]
    add_left_card(s5, "3-Tier Decoupled Infrastructure", s5_bullets, s5_badges)
    add_right_image_card(s5, 'docs/figures/fig_4_1_architecture.png', "Fig 4.1: Block Diagram of Proposed AEGISNET Multi-Domain Architecture", "Seamlessly integrates multi-domain SDN data planes with local controllers and federated coordinator.")

    # =========================================================================
    # SLIDE 6: MATHEMATICAL FORMULATION - DEEP β-VAE
    # =========================================================================
    s6 = add_slide_base(prs, "Deep Generative Theory & Mathematical Modeling", "Unsupervised β-Variational Autoencoder (β-VAE)", 6)
    s6_bullets = [
        ("Probabilistic Latent Representation", "Compresses 16-dimensional flow telemetry into an orthogonal latent manifold z ∈ ℝ^16 parameterized by encoder q_φ(z|x) and decoder p_θ(x|z)."),
        ("Evidence Lower Bound (ELBO) Loss", "L(θ, φ; x, β) = 𝔼_{q_φ}[log p_θ(x|z)] - β · D_KL(q_φ(z|x) || p(z)), where β = 2.0 enforces disentangled latent feature representations."),
        ("Gaussian Reparameterization Trick", "Enables backpropagation through stochastic sampling: z = μ_z + σ_z ⊙ ε, where ε ~ 𝒩(0, I)."),
        ("Closed-Form KL Divergence", "D_KL = -0.5 · Σ [1 + log(σ_k^2) - μ_k^2 - σ_k^2], preventing latent space collapse and encouraging well-behaved clustering of normal flows.")
    ]
    s6_badges = [
        ("Input Dimension", "16-D Statistical Flow Vectors"),
        ("Disentanglement Parameter", "β = 2.0 (Orthogonal Latent Features)"),
        ("Optimization Method", "Adam Optimizer (LR = 1e-3, Weight Decay = 1e-5)")
    ]
    add_left_card(s6, "Generative Architecture Formulation", s6_bullets, s6_badges)
    add_right_image_card(s6, 'docs/figures/fig_7_1_tech_stack.png', "Fig 7.1: AEGISNET System Software & Technology Stack", "PyTorch 2.15 tensor pipelines integrated directly with Ryu SDN OpenFlow controllers.")

    # =========================================================================
    # SLIDE 7: ZERO-DAY ANOMALY SCORING & ADAPTIVE THRESHOLD
    # =========================================================================
    s7 = add_slide_base(prs, "Anomaly Detection & Real-Time Decision Logic", "Reconstruction Error Scoring & Dynamic Threshold τ", 7)
    s7_bullets = [
        ("Mean Squared Error Metric", "Flow anomaly score: Score(x) = (1/D) Σ_{j=1}^D (x_j - x̂_j)^2, measuring the model's inability to reconstruct the unseen feature vector."),
        ("Legitimate Flow Reconstruction", "Normal HTTP/SSH/DNS flows lie within the learned latent manifold, reconstructing faithfully with low reconstruction error (Mean = 0.62)."),
        ("Zero-Day Exploit Divergence", "Novel exploits (Slowloris, DNS tunneling, zero-day C2) violate the learned manifold, generating sharp reconstruction loss spikes (Loss > 3.0)."),
        ("Dynamic Threshold Calibration", "Cutoff threshold τ is calibrated as τ = μ_normal + 3.0 · σ_normal (τ = 1.9325), providing a statistically bounded 99.7% confidence interval.")
    ]
    s7_badges = [
        ("Calibrated Cutoff (τ)", "1.9325 (μ + 3σ Normal Flows)"),
        ("Normal Flow Reconstruction", "0.62 MSE (Well-behaved)"),
        ("Zero-Day Anomaly Spikes", "3.15 – 3.40 MSE (Sharp Divergence)")
    ]
    add_left_card(s7, "Reconstruction Anomaly Mechanics", s7_bullets, s7_badges)
    add_right_image_card(s7, 'output/anomaly_score_distribution.png', "Fig 9.6: β-VAE Reconstruction Loss Distributions", "Clean statistical separation between benign traffic and novel zero-day exploits.")

    # =========================================================================
    # SLIDE 8: FEDERATED OPTIMIZATION VIA FEDPROX & LDP
    # =========================================================================
    s8 = add_slide_base(prs, "Distributed Optimization & Privacy Preservation", "FedProx Optimization & Local Differential Privacy", 8)
    s8_bullets = [
        ("Overcoming Non-IID Skew", "Standard FedAvg diverges when client subnets have heterogeneous traffic distributions. FedProx resolves client drift via proximal regularization."),
        ("Proximal Objective Function", "min_w h_k(w; w^t) = F_k(w) + (μ/2) ||w - w^t||^2, where μ = 0.01 penalizes local updates from straying too far from global consensus."),
        ("Local Differential Privacy (LDP)", "Weights are clipped to maximum norm C and perturbed with zero-mean Laplace noise: w̃_k = w_k + Lap(0, C/ε), where privacy budget ε = 1.0."),
        ("Formal Mathematical Privacy", "Guarantees (ε, 0)-differential privacy. Even an adversary with access to global weight checkpoints cannot reconstruct private local flows.")
    ]
    s8_badges = [
        ("Proximal Regularization", "μ = 0.01 (Monotonic Convergence)"),
        ("Privacy Budget (ε)", "1.0 (Formal Laplace Mechanism)"),
        ("Convergence Rounds", "6 Rounds to Full Consensus")
    ]
    add_left_card(s8, "Mathematical Convergence & Privacy", s8_bullets, s8_badges)
    add_right_image_card(s8, 'docs/figures/fig_6_1_fedprox.png', "Fig 6.1: Federated Optimization Architecture (FedProx + LDP)", "Secure cross-silo aggregation protocol with non-IID stability and gradient privacy.")

    # =========================================================================
    # SLIDE 9: CLOSED-LOOP SDN REACTIVE MITIGATION
    # =========================================================================
    s9 = add_slide_base(prs, "Autonomous Data-Plane Defense & OpenFlow Control", "Closed-Loop Line-Rate OpenFlow 1.3 Mitigation", 9)
    s9_bullets = [
        ("Hardware-Accelerated Fast-Path", "When packets ingress at OVS, active flow tables forward matched benign packets at line rate with zero latency overhead."),
        ("Asynchronous Packet-In Handling", "Unmatched flow packets trigger OFPT_PACKET_IN messages to Ryu controller, where rolling window statistics are vectorized in <1 ms."),
        ("Autonomous OFPFlowMod Rule Push", "Upon detecting Score(x) > τ, Ryu issues an OFPFlowMod message installing an exact 5-tuple match with Priority 65535 and an empty action list (DROP)."),
        ("Sub-Millisecond Isolation", "Subsequent attack packets are discarded directly inside switch TCAM hardware pipelines, isolating threats within 4.2 ms.")
    ]
    s9_badges = [
        ("Rule Installation Priority", "65535 (Maximum Hardware Priority)"),
        ("Total Mitigation Latency", "4.2 Milliseconds (Sub-5ms Target)"),
        ("Flow Action", "DROP (Zero Control Plane Re-trigger)")
    ]
    add_left_card(s9, "Operational Reactive Pipeline", s9_bullets, s9_badges)
    add_right_image_card(s9, 'docs/figures/fig_4_3_flowchart.png', "Fig 4.3: Operational Flowchart of Packet Ingress & Mitigation", "Complete sub-millisecond decision pipeline from ingress packet to line-rate hardware isolation.")

    # =========================================================================
    # SLIDE 10: 16-DIMENSIONAL FLOW FEATURE SPACE & SHANNON ENTROPY
    # =========================================================================
    s10 = add_slide_base(prs, "Feature Engineering & Zero-Decryption Telemetry", "16-Dimensional SDN Flow Feature Space & Entropy", 10)
    s10_bullets = [
        ("Zero-Decryption Requirement", "Payload encryption (TLS 1.3, DoH, SSHv2) is preserved. Features are derived strictly from OpenFlow 1.3 header metadata and statistical arrival dynamics."),
        ("Temporal Dynamics", "Mean, variance, and standard deviation of packet inter-arrival times (Δt), distinguishing periodic C2 beaconing from bursty volumetric floods."),
        ("Directional Flow Volumetrics", "Forward-to-backward packet and byte ratios, capturing stealth exfiltration channels and connection-holding Slowloris starvation."),
        ("Shannon Flow Entropy H(X)", "Quantifies randomness: H(X) = -Σ P(x_i) log_2 P(x_i). Encrypted C2 channels exhibit high entropy (7.4 bits/byte), while Slowloris exhibits low entropy (1.8 bits/byte).")
    ]
    s10_badges = [
        ("Extracted Feature Dimension", "16 Numerical Descriptors"),
        ("Shannon Entropy Normal", "4.8 bits/byte (Average dispersion)"),
        ("Covert DNS C2 Tunnel", "7.4 bits/byte (High randomness)")
    ]
    add_left_card(s10, "Information-Theoretic Telemetry", s10_bullets, s10_badges)
    add_right_image_card(s10, 'docs/figures/fig_5_2_shannon_entropy.png', "Fig 5.2: Shannon Flow Entropy vs Packet Length Dispersion", "Clear dispersion separation among legitimate flows, stealth Slowloris, and DNS C2 tunnels.")

    # =========================================================================
    # SLIDE 11: EXPERIMENTAL SETUP & ATTACK SCENARIOS
    # =========================================================================
    s11 = add_slide_base(prs, "Experimental Testbed & Threat Evaluation Matrix", "Multi-Domain SDN Testbed & Zero-Day Attack Suite", 11)
    s11_bullets = [
        ("Multi-Domain SDN Testbed", "Configured with 3 autonomous SDN domains: Enterprise Campus LAN (s1, 10.1.0.0/16), Cloud Data Center (s2, 10.2.0.0/16), and IoT Edge Subnet (s3, 10.3.0.0/16)."),
        ("Controller & Switch Infrastructure", "Each domain runs an independent Ryu SDN controller interfacing with Open vSwitch (OVS v3.2.0) over OpenFlow 1.3 protocol channels."),
        ("Benchmark Dataset & Live Exploits", "Evaluated on CSE-CIC-IDS2018 enterprise traffic augmented with live synthetic zero-day exploits injected via Scapy and custom Python socket harnesses."),
        ("Evaluated Attack Classes", "Legitimate HTTP/HTTPS/SSH/DNS, High-rate SYN Flood, UDP Flood, Stealth Slowloris (connection starvation), and Covert DNS C2 Tunneling.")
    ]
    s11_badges = [
        ("Total Validated Flow Samples", "15,000 Flows across 3 Domains"),
        ("Benchmark Dataset", "CSE-CIC-IDS2018 + Live Injections"),
        ("Emulated SDN Switches", "Open vSwitch (OVS 3.2.0)")
    ]
    add_left_card(s11, "Evaluation Testbed Parameters", s11_bullets, s11_badges)
    add_right_image_card(s11, 'docs/figures/fig_5_1_flow_telemetry.png', "Fig 5.1: OpenFlow 1.3 Statistical Flow Telemetry Extraction", "Packet length and inter-arrival time distributions under normal and exploit conditions.")

    # =========================================================================
    # SLIDE 12: RESULTS - ROC-AUC PERFORMANCE (0.998)
    # =========================================================================
    s12 = add_slide_base(prs, "Experimental Validation & ROC Analysis", "Receiver Operating Characteristic (ROC-AUC = 0.998)", 12)
    s12_bullets = [
        ("Near-Ideal Discrimination", "AEGISNET achieves an overall Area Under the ROC Curve (ROC-AUC) of 0.998 across multi-domain evaluation flows, demonstrating near-perfect class separation."),
        ("Ultra-Low False Positive Rate", "True Positive Rate (TPR) reaches 98.7% while False Positive Rate (FPR) remains constrained to an ultra-low 0.38%, preventing legitimate campus disruption."),
        ("Sharp Diagnostic Thresholding", "The steep ROC trajectory confirms that the calibrated anomaly cutoff (τ = 1.9325) accurately captures anomalies without causing alert fatigue."),
        ("Resilience Under Skewed Data", "Maintains high Precision-Recall AUC (0.995) even when attack flows constitute less than 2% of total background campus network traffic.")
    ]
    s12_badges = [
        ("Overall ROC-AUC", "0.998 (Near-Optimal)"),
        ("Precision-Recall AUC", "0.995 (Robust on Rare Attacks)"),
        ("False Alarm Rate (FAR)", "0.38% (Negligible Noise)")
    ]
    add_left_card(s12, "Statistical ROC Performance", s12_bullets, s12_badges)
    add_right_image_card(s12, 'output/roc_curve.png', "Fig 9.8: Receiver Operating Characteristic (ROC) Performance Curves", "Steep true positive ascent confirming robust zero-day detection under minimal false alarms.")

    # =========================================================================
    # SLIDE 13: RESULTS - ZERO-DAY VS KNOWN ATTACK RECALL
    # =========================================================================
    s13 = add_slide_base(prs, "Detection Efficacy & Zero-Day Resilience", "Zero-Day Exploit Recall vs Traditional NIDS", 13)
    s13_bullets = [
        ("Catastrophic Signature Failure", "Snort 3 achieves only 12.0% zero-day detection, and Suricata 6 achieves 15.4%, because both rely fundamentally on pre-compiled signature databases."),
        ("Supervised DL Vulnerability", "Centralized CNNs achieve 62.8% zero-day recall, as supervised classifiers overfit to observed attack features and fail on polymorphic mutations."),
        ("AEGISNET Superiority (98.7%)", "By modeling legitimate baseline behavior with β-VAE, AEGISNET detects 98.7% of novel, previously unseen zero-day attacks without prior exposure."),
        ("Stealth Threat Neutralization", "Successfully identifies stealth Slowloris exhaustion and DNS tunneling C2 covert channels that bypass traditional threshold counters.")
    ]
    s13_badges = [
        ("AEGISNET Zero-Day Recall", "98.7% (State-of-the-Art)"),
        ("Suricata 6 Zero-Day Recall", "15.4% (83.3% Deficit)"),
        ("Snort 3 Zero-Day Recall", "12.0% (86.7% Deficit)")
    ]
    add_left_card(s13, "Zero-Day Recall Comparison", s13_bullets, s13_badges)
    add_right_image_card(s13, 'docs/figures/fig_9_9_benchmark.png', "Fig 9.9: Comparative Benchmarking Across Detection Paradigms", "AEGISNET delivers a 6.4x improvement in zero-day detection over traditional rule engines.")

    # =========================================================================
    # SLIDE 14: RESULTS - CONFUSION MATRIX & CLASSIFICATION METRICS
    # =========================================================================
    s14 = add_slide_base(prs, "Empirical Validation & Multi-Class Metrics", "Confusion Matrix & Classification Performance", 14)
    s14_bullets = [
        ("High-Fidelity Classification", "Evaluated across 10,000 independent test flow vectors. Overall multiclass detection accuracy reaches 99.4% with balanced class precision."),
        ("Minimal Benign Misclassification", "Out of 4,000 benign evaluation flows, 3,985 were correctly forwarded at line rate, yielding a specificity of 99.62%."),
        ("Near-Perfect Flood Identification", "High-volume SYN flood attacks are identified with 99.8% precision and mitigated within the very first rolling window sample."),
        ("Covert Threat Isolation", "Stealth Slowloris connections (99.1% recall) and DNS tunneling exfiltration (99.5% recall) are detected with zero payload inspection.")
    ]
    s14_badges = [
        ("Overall Model Accuracy", "99.4% Across All Categories"),
        ("Benign Flow Specificity", "99.62% (3,985 / 4,000 Correct)"),
        ("F1-Score (Macro Average)", "0.993 Across Threat Classes")
    ]
    add_left_card(s14, "Empirical Evaluation Metrics", s14_bullets, s14_badges)
    add_right_image_card(s14, 'output/confusion_matrix.png', "Fig 9.7: Multi-Class Threat Confusion Matrix Across Categories", "Dominant diagonal validation confirming 99.4% overall classification accuracy.")

    # =========================================================================
    # SLIDE 15: RESULTS - FEDPROX CONVERGENCE & PRIVACY
    # =========================================================================
    s15 = add_slide_base(prs, "Federated Learning Optimization Results", "FedProx Convergence Across Non-IID Partitions", 15)
    s15_bullets = [
        ("Non-IID Partition Skew", "Domain 1 (Campus LAN), Domain 2 (Data Center), and Domain 3 (IoT Subnet) have drastically differing volume, packet size, and protocol distributions."),
        ("Vanilla FedAvg Instability", "Standard FedAvg experiences severe oscillations and objective divergence due to client drift across heterogeneous subnets."),
        ("FedProx Monotonic Convergence", "With proximal penalty μ = 0.01, local model updates remain tethered to the global consensus. The global loss decays monotonically within 6 rounds."),
        ("Differential Privacy Preservation", "Adding Laplace noise (ε = 1.0) introduces negligible utility loss (0.3% accuracy delta) while providing provable privacy protection against gradient leakage.")
    ]
    s15_badges = [
        ("Consensus Rounds", "6 Communication Rounds to Convergence"),
        ("FedProx Stability", "Zero Client Drift under Non-IID Skew"),
        ("Privacy Budget (ε)", "1.0 with Laplace Noise Perturbation")
    ]
    add_left_card(s15, "Federated Training Validation", s15_bullets, s15_badges)
    add_right_image_card(s15, 'output/fl_convergence.png', "Fig 9.5: FedProx Convergence Across Non-IID Partitions", "Smooth loss decay curves across communication rounds confirming algorithmic stability.")

    # =========================================================================
    # SLIDE 16: RESULTS - REAL-TIME LOSS TRACKING & REACTIVE FLOW TABLE
    # =========================================================================
    s16 = add_slide_base(prs, "Real-Time Telemetry & Line-Rate Dropping", "Real-Time Loss Tracking & OpenFlow Flow Tables", 16)
    s16_bullets = [
        ("Sub-Second Telemetry Ingestion", "WebSocket telemetry feeds stream 1-second ticks of real-time reconstruction loss and flow statistics directly from local controller memory."),
        ("Instantaneous Spike Visualization", "Loss spikes (Loss > 3.0) trigger immediate visual alert capsules and reactive FlowMod push in the SOC interface."),
        ("Hardware-Level Drop Enforcement", "Ryu controller inserts Priority 65535 DROP entries matching source/destination IP, port, and protocol into OVS flow tables."),
        ("Line-Rate Mitigation Latency", "Total end-to-end detection and mitigation latency is measured at 4.2 milliseconds, outperforming traditional firewalls by an order of magnitude.")
    ]
    s16_badges = [
        ("Telemetry Tick Interval", "1.0 Second Fast Refresh"),
        ("Hardware Drop Priority", "65535 (OVS Fast-Path Match)"),
        ("Mitigation Latency", "4.2 Milliseconds (Sub-5ms Line Rate)")
    ]
    add_left_card(s16, "Live Data-Plane Operations", s16_bullets, s16_badges)
    add_right_image_card(s16, 'docs/dashboard_telemetry.jpg', "Fig 9.3 & 9.4: Live VAE Reconstruction Loss & OpenFlow 1.3 Rules", "Real-time loss tracking (1s ticks) and active reactive hardware drop flow tables.")

    # =========================================================================
    # SLIDE 17: LIVE CYBER OPERATIONS DASHBOARD (AEGISNET)
    # =========================================================================
    s17 = add_slide_base(prs, "Security Operations Center Platform", "Glassmorphic Real-Time SOC Command Dashboard", 17)
    s17_bullets = [
        ("Multi-Domain Digital Fabric", "Interactive topological visualizer showing Fed Server, Ryu C1 (Enterprise), Ryu C2 (Data Center), and Ryu C3 (IoT Edge) controllers."),
        ("Live Threat Telemetry Capsules", "Real-time statistics displaying passed vs blocked packet counters, active OpenFlow rules, and controller synchronization states."),
        ("Interactive Exploit Injection Panel", "Enables SOC analysts to manually trigger synthetic exploits (SYN flood, Slowloris, DNS tunnel) to verify immediate line-rate mitigation."),
        ("Glassmorphic Visual Design", "Modern cyberpunk visual aesthetic built with Tailwind CSS, HTML5 Canvas API, Chart.js, and high-frequency WebSocket backends.")
    ]
    s17_badges = [
        ("User Interface Architecture", "Glassmorphic Cyberpunk Theme"),
        ("Connected SDN Domains", "3 Distributed Heterogeneous Subnets"),
        ("Telemetry Streaming", "Full-Duplex Async WebSockets")
    ]
    add_left_card(s17, "SOC Platform Capabilities", s17_bullets, s17_badges)
    add_right_image_card(s17, 'docs/dashboard_topology.jpg', "Fig 9.1 & 9.2: Distributed SDN Data Plane & Federated Coordination Fabric", "Live topology visualizer and manual exploit injection panel during real-time testing.")

    # =========================================================================
    # SLIDE 18: COMPARATIVE ANALYSIS WITH BASELINES
    # =========================================================================
    s18 = add_slide_base(prs, "Competitive Benchmarking & State-of-the-Art", "Benchmarking AEGISNET Against State-of-the-Art Systems", 18)
    s18_bullets = [
        ("Accuracy & Detection", "AEGISNET achieves 99.4% overall accuracy and 98.7% zero-day recall, dramatically outperforming Snort (12.0%) and Suricata (15.4%)."),
        ("False Alarm Suppression", "False Alarm Rate is reduced to 0.38%, compared to 8.4% for Snort and 6.2% for Suricata, eliminating alert fatigue for SOC analysts."),
        ("Mitigation Latency", "Achieves 4.2 ms response time directly in OpenFlow switch hardware, compared to 45.0 ms for Snort and 28.5 ms for centralized deep learning."),
        ("Privacy & Compliance", "Enforces formal Local Differential Privacy (ε = 1.0) with zero raw telemetry sharing, satisfying GDPR and institutional governance mandates.")
    ]
    s18_badges = [
        ("Zero-Day Advantage", "6.4x Higher Recall vs Legacy NIDS"),
        ("Latency Advantage", "10.7x Faster than Traditional Firewalls"),
        ("Privacy Preservation", "100% Raw Data Kept Locally")
    ]
    add_left_card(s18, "Comparative Benchmark Summary", s18_bullets, s18_badges)
    add_right_image_card(s18, 'docs/figures/fig_9_9_benchmark.png', "Fig 9.9: Comprehensive Benchmark Metrics Across Detection Systems", "Superior accuracy, zero-day resilience, privacy guarantees, and line-rate hardware isolation.")

    # =========================================================================
    # SLIDE 19: SYSTEM & TECHNOLOGY STACK ARCHITECTURE
    # =========================================================================
    s19 = add_slide_base(prs, "System Implementation & Technology Stack", "Software Architecture & Technology Stack", 19)
    s19_bullets = [
        ("Deep Learning & Autograd", "PyTorch 2.15 tensor pipelines, CUDA hardware acceleration, dynamic neural computation graphs, and custom autograd proximal regularization hooks."),
        ("SDN Control & OpenFlow Framework", "Ryu SDN OpenFlow 1.3 Controller framework executing asynchronous packet-in filtering, flow-table statistics polling, and FlowMod push."),
        ("Data Plane & Forwarding Kernel", "Open vSwitch (OVS v3.2.0) fast-path datapath handling hardware line-rate packet drops with Priority 65535 TCAM matching."),
        ("Streaming Backend & Operations UI", "FastAPI asynchronous web gateway, Uvicorn ASGI server, HTML5 Canvas API, Chart.js, and WebSocket telemetry push.")
    ]
    s19_badges = [
        ("Deep Learning Framework", "PyTorch 2.15 + Scikit-Learn"),
        ("SDN Controller Framework", "Ryu OpenFlow 1.3 Controller"),
        ("Virtual Switch Datapath", "Open vSwitch (OVS 3.2.0)")
    ]
    add_left_card(s19, "Technology Stack Description", s19_bullets, s19_badges)
    add_right_image_card(s19, 'docs/figures/fig_7_1_tech_stack.png', "Fig 7.1: AEGISNET System Software & Technology Stack Architecture", "Hierarchical integration of presentation, streaming, AI federated engine, and SDN data plane.")

    # =========================================================================
    # SLIDE 20: CONCLUSIONS & FUTURE SCOPE
    # =========================================================================
    s20 = add_slide_base(prs, "Project Summary & Future Research Horizons", "Conclusions, Research Contributions & Future Scope", 20)
    s20_bullets = [
        ("Core Research Contribution", "Successfully architected and validated AEGISNET, proving that unsupervised deep β-VAE coupled with FedProx and LDP delivers robust zero-day defense without raw data sharing."),
        ("Empirical Validation", "Achieved 99.4% overall accuracy, 98.7% zero-day exploit recall, 0.38% false alarms, and 4.2 ms line-rate hardware mitigation on OpenFlow 1.3 SDN fabrics."),
        ("P4 In-Switch Neural Inference", "Future work will compile lightweight β-VAE inference pipelines into P4 programmable data planes (Intel Tofino ASICs) for sub-microsecond in-switch detection."),
        ("Peer-to-Peer Gossip Federation", "Extending federated synchronization to decentralized gossip protocols to remove central coordinator dependency and withstand adversarial node failures.")
    ]
    s20_badges = [
        ("Project Status", "Fully Implemented, Benchmarked & Verified"),
        ("College Affiliation", "Ramachandra College of Engineering"),
        ("Thank You", "Questions & Discussion Welcomed!")
    ]
    add_left_card(s20, "Summary of Achievements", s20_bullets, s20_badges)
    add_right_image_card(s20, 'docs/dashboard_topology.jpg', "AEGISNET Live Defense Fabric • NVV RAVI KIRAN (24ME5A4605)", "Open for Technical Questions from the Respected Examination Committee.")

    prs.save(output_filename)
    print(f"Presentation saved successfully to: {output_filename}")

if __name__ == '__main__':
    target = 'docs/NVV_RAVI_KIRAN_24ME5A4605_PRESENTATION.pptx'
    create_deck(target)
    import shutil
    shutil.copyfile(target, 'NVV_RAVI_KIRAN_24ME5A4605_PRESENTATION.pptx')
    print("Copied presentation to root: NVV_RAVI_KIRAN_24ME5A4605_PRESENTATION.pptx")
