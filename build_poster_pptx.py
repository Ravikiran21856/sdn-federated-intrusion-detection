import os
import pptx
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def generate_pptx_poster():
    prs = Presentation()
    
    # Standard 48" x 36" academic poster dimensions
    prs.slide_width = Inches(48)
    prs.slide_height = Inches(36)
    
    blank_slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_slide_layout)
    
    # 1. Dark Background fill
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(48), Inches(36))
    bg.fill.solid()
    bg.fill.fore_color.rgb = RGBColor(11, 15, 25) # #0b0f19
    bg.line.fill.background()

    # Colors
    c_navy = RGBColor(15, 23, 42)
    c_card_border = RGBColor(30, 41, 59)
    c_sky = RGBColor(56, 189, 248)
    c_green = RGBColor(16, 185, 129)
    c_red = RGBColor(244, 63, 94)
    c_yellow = RGBColor(253, 224, 71)
    c_white = RGBColor(255, 255, 255)
    c_slate = RGBColor(203, 213, 225)
    c_muted = RGBColor(148, 163, 184)

    # =========================================================================
    # HEADER BANNER
    # =========================================================================
    header = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(0.5), Inches(47), Inches(4.3))
    header.fill.solid()
    header.fill.fore_color.rgb = c_navy
    header.line.color.rgb = c_sky
    header.line.width = Pt(2.5)

    # Logo
    logo_path = "docs/college_logo.png"
    if os.path.exists(logo_path):
        slide.shapes.add_picture(logo_path, Inches(0.9), Inches(0.8), width=Inches(2.2), height=Inches(3.1))

    # Header text box
    tb_header = slide.shapes.add_textbox(Inches(3.4), Inches(0.6), Inches(31.5), Inches(4.0))
    tf_h = tb_header.text_frame
    tf_h.word_wrap = True
    
    p1 = tf_h.paragraphs[0]
    p1.text = "RAMACHANDRA COLLEGE OF ENGINEERING (AUTONOMOUS)"
    p1.font.name = "Arial"
    p1.font.size = Pt(28)
    p1.font.bold = True
    p1.font.color.rgb = c_red
    
    p2 = tf_h.add_paragraph()
    p2.text = "(Approved by AICTE, Permanently Affiliated to JNTUK: Kakinada, NAAC A+ & NBA Accredited, ISO 9001:2015) • Eluru, A.P."
    p2.font.name = "Arial"
    p2.font.size = Pt(14)
    p2.font.color.rgb = c_muted

    p3 = tf_h.add_paragraph()
    p3.text = "DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (CYBER SECURITY)"
    p3.font.name = "Arial"
    p3.font.size = Pt(18)
    p3.font.bold = True
    p3.font.color.rgb = c_sky

    p4 = tf_h.add_paragraph()
    p4.text = "ZERO-DAY EXPLOIT DETECTION IN NETWORK TRAFFIC VIA FEDERATED LEARNING FOR DISTRIBUTED INTRUSION DETECTION IN SOFTWARE-DEFINED NETWORKING (SDN)"
    p4.font.name = "Arial"
    p4.font.size = Pt(23)
    p4.font.bold = True
    p4.font.color.rgb = c_white

    p5 = tf_h.add_paragraph()
    p5.text = "AEGISNET: Autonomous Multi-Domain Edge Defense via Deep beta-VAE & FedProx Optimization"
    p5.font.name = "Arial"
    p5.font.size = Pt(17)
    p5.font.bold = True
    p5.font.color.rgb = c_green

    # Author & Mentor Card on Right
    author_card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(35.2), Inches(0.7), Inches(12.0), Inches(3.9))
    author_card.fill.solid()
    author_card.fill.fore_color.rgb = RGBColor(30, 41, 59)
    author_card.line.color.rgb = RGBColor(51, 65, 85)
    author_card.line.width = Pt(1.5)

    tb_auth = slide.shapes.add_textbox(Inches(35.5), Inches(0.8), Inches(11.4), Inches(3.7))
    tf_a = tb_auth.text_frame
    tf_a.word_wrap = True

    pa1 = tf_a.paragraphs[0]
    pa1.text = "CANDIDATE & SUPERVISOR CREDENTIALS"
    pa1.font.name = "Arial"
    pa1.font.size = Pt(13)
    pa1.font.bold = True
    pa1.font.color.rgb = c_sky

    pa2 = tf_a.add_paragraph()
    pa2.text = "NVV RAVI KIRAN  (Roll No: 24ME5A4605)"
    pa2.font.name = "Arial"
    pa2.font.size = Pt(16)
    pa2.font.bold = True
    pa2.font.color.rgb = c_white

    pa3 = tf_a.add_paragraph()
    pa3.text = "B.Tech, CSE (Cyber Security) • Ramachandra College of Engg."
    pa3.font.name = "Arial"
    pa3.font.size = Pt(12)
    pa3.font.color.rgb = c_slate

    pa4 = tf_a.add_paragraph()
    pa4.text = "Project Mentor: Ms. G. VISHNU PRIYANKA (Assistant Professor)"
    pa4.font.name = "Arial"
    pa4.font.size = Pt(13)
    pa4.font.bold = True
    pa4.font.color.rgb = c_yellow

    pa5 = tf_a.add_paragraph()
    pa5.text = "Head of Dept: Dr. B. NARENDRA (HoD, CSE - Cyber Security)"
    pa5.font.name = "Arial"
    pa5.font.size = Pt(13)
    pa5.font.color.rgb = c_muted

    pa6 = tf_a.add_paragraph()
    pa6.text = "Academic Year: 2026 – 2027  •  Eluru, Andhra Pradesh"
    pa6.font.name = "Arial"
    pa6.font.size = Pt(12)
    pa6.font.bold = True
    pa6.font.color.rgb = c_green

    # =========================================================================
    # METRICS CALLOUT BAR (y: 5.0 in to 5.7 in)
    # =========================================================================
    metrics = [
        ("99.42%", "Overall Accuracy", c_green),
        ("98.71%", "Zero-Day Recall", c_sky),
        ("4.2 ms", "Hardware Line-Rate Drop", c_red),
        ("0.38%", "Ultra-Low False Alarms", RGBColor(168, 85, 247)),
        ("Formal LDP", "epsilon = 1.0 Privacy", c_yellow),
        ("< 38.6 MB", "RAM Footprint (<4.2% CPU)", RGBColor(6, 182, 212))
    ]

    p_w = Inches(7.5)
    gap_p = Inches(0.4)
    start_x = Inches(0.5)

    for i, (val, lbl, col) in enumerate(metrics):
        mx = start_x + i * (p_w + gap_p)
        mp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, mx, Inches(5.0), p_w, Inches(0.75))
        mp.fill.solid()
        mp.fill.fore_color.rgb = c_navy
        mp.line.color.rgb = col
        mp.line.width = Pt(1.5)

        tb_m = slide.shapes.add_textbox(mx, Inches(5.0), p_w, Inches(0.75))
        tf_m = tb_m.text_frame
        tf_m.word_wrap = True
        
        pm1 = tf_m.paragraphs[0]
        pm1.alignment = PP_ALIGN.CENTER
        pm1.text = val
        pm1.font.name = "Arial"
        pm1.font.size = Pt(16)
        pm1.font.bold = True
        pm1.font.color.rgb = col

        pm2 = tf_m.add_paragraph()
        pm2.alignment = PP_ALIGN.CENTER
        pm2.text = lbl
        pm2.font.name = "Arial"
        pm2.font.size = Pt(10)
        pm2.font.color.rgb = c_muted

    # =========================================================================
    # THREE MAIN COLUMNS
    # =========================================================================
    col_width = Inches(15.2)
    c_gap = Inches(0.7)
    c1_left = Inches(0.5)
    c2_left = c1_left + col_width + c_gap
    c3_left = c2_left + col_width + c_gap

    def add_section_box(left, top, width, height, title, color):
        # Card container
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = c_navy
        card.line.color.rgb = c_card_border
        card.line.width = Pt(1.5)

        # Title bar
        tbar = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, Inches(0.55))
        tbar.fill.solid()
        tbar.fill.fore_color.rgb = RGBColor(30, 41, 59)
        tbar.line.fill.background()

        # Accent pip
        pip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left + Inches(0.2), top + Inches(0.12), Inches(0.12), Inches(0.32))
        pip.fill.solid()
        pip.fill.fore_color.rgb = color
        pip.line.fill.background()

        # Title text
        tb_t = slide.shapes.add_textbox(left + Inches(0.4), top + Inches(0.05), width - Inches(0.5), Inches(0.45))
        tf_t = tb_t.text_frame
        p = tf_t.paragraphs[0]
        p.text = title
        p.font.name = "Arial"
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = c_white

        return card

    # -------------------------------------------------------------------------
    # COLUMN 1
    # -------------------------------------------------------------------------
    # Box 1: Motivation
    add_section_box(c1_left, Inches(6.0), col_width, Inches(6.0), "1. PROBLEM STATEMENT & MOTIVATION", c_red)
    tb1 = slide.shapes.add_textbox(c1_left + Inches(0.2), Inches(6.6), col_width - Inches(0.4), Inches(5.2))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    
    bullets1 = [
        "Traditional Signature NIDS (Snort/Suricata) fail completely against unobserved zero-day exploits and polymorphic payload variations.",
        "Over 90% of perimeter traffic is encrypted via TLS 1.3 and DoH (RFC 8484); DPI fails without costly and invasive decryption proxies.",
        "Centralized ML architectures violate institutional data privacy laws (GDPR, FERPA, DPDP Act) and choke wide-area uplink bandwidth.",
        "Rudimentary rate limiters trigger disruptive false disconnections on high-bandwidth legitimate scientific transfers (e.g. scp, rsync).",
        "Control plane saturation & TCAM table exhaustion paralyze SDN controllers during high-rate connection spoofing attacks."
    ]
    for b in bullets1:
        p = tf1.add_paragraph()
        p.text = "• " + b
        p.font.name = "Arial"
        p.font.size = Pt(12.5)
        p.font.color.rgb = c_slate
        p.space_after = Pt(6)

    # Box 2: 4-Tier Pipeline
    add_section_box(c1_left, Inches(12.3), col_width, Inches(10.2), "2. AEGISNET 4-TIER PROGRESSIVE EDGE DEFENSE PIPELINE", c_sky)
    tb2 = slide.shapes.add_textbox(c1_left + Inches(0.2), Inches(12.9), col_width - Inches(0.4), Inches(2.2))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "• Tier 1 (Wire Fast Filter): Ingress OpenFlow 1.3 matching exact 5-tuples in OVS tables (< 0.4 ms forwarding).\n• Tier 2 (Flow Profiler): Stateful sliding window computing Port Diversity Ratio (PDR) & Shannon Port Entropy.\n• Tier 3 (Neural Engine): Unsupervised deep beta-VAE anomaly classifier scoring out-of-distribution reconstruction loss.\n• Tier 4 (Hardware Drop): Autonomous OpenFlow Flow-Mod DROP (Priority 65535, 4.2 ms execution) + FedProx sync."
    p.font.name = "Arial"
    p.font.size = Pt(12)
    p.font.color.rgb = c_slate

    fig_pipe = "docs/figures/fig_4_2_pipeline.png"
    if os.path.exists(fig_pipe):
        slide.shapes.add_picture(fig_pipe, c1_left + Inches(0.4), Inches(15.3), width=col_width - Inches(0.8), height=Inches(6.8))

    # Box 3: Bulk Transfer Safety
    add_section_box(c1_left, Inches(22.8), col_width, Inches(11.9), "3. BULK TRANSFER SAFETY VIA SHANNON PORT ENTROPY", c_green)
    tb3 = slide.shapes.add_textbox(c1_left + Inches(0.2), Inches(23.4), col_width - Inches(0.4), Inches(2.8))
    tf3 = tb3.text_frame
    tf3.word_wrap = True
    p = tf3.paragraphs[0]
    p.text = "Mathematical Formulation:\n  • Port Diversity Ratio:  PDR = N_unique / N_total\n  • Shannon Port Entropy:  H(P) = - ∑ p_i · log2(p_i)\nOperational Discovery: Single-port bulk transfers (rsync, scp) drive PDR → 0 and H(P) → 0. In contrast, multi-port port scans, vertical sweeps, and DoS probes distribute broadly (PDR → 1.0, H(P) → 1.0). This decoupling guarantees 0.00% false drops on academic transfers."
    p.font.name = "Arial"
    p.font.size = Pt(12)
    p.font.color.rgb = c_yellow

    fig_ent = "docs/figures/fig_5_2_shannon_entropy.png"
    if os.path.exists(fig_ent):
        slide.shapes.add_picture(fig_ent, c1_left + Inches(0.4), Inches(26.3), width=col_width - Inches(0.8), height=Inches(8.0))

    # -------------------------------------------------------------------------
    # COLUMN 2
    # -------------------------------------------------------------------------
    # Box 4: Multi-Domain Architecture
    add_section_box(c2_left, Inches(6.0), col_width, Inches(9.8), "4. MULTI-DOMAIN SDN ARCHITECTURE", c_sky)
    tb4 = slide.shapes.add_textbox(c2_left + Inches(0.2), Inches(6.6), col_width - Inches(0.4), Inches(1.4))
    tf4 = tb4.text_frame
    tf4.word_wrap = True
    p = tf4.paragraphs[0]
    p.text = "Spans three decoupled planes: Data Plane (Open vSwitch s1, s2, s3), Control Plane (Ryu C1, C2, C3 with local beta-VAE inference), and Federated Coordination Plane (FedProx global server)."
    p.font.name = "Arial"
    p.font.size = Pt(12)
    p.font.color.rgb = c_slate

    fig_arch = "docs/figures/fig_4_1_architecture.png"
    if os.path.exists(fig_arch):
        slide.shapes.add_picture(fig_arch, c2_left + Inches(0.4), Inches(8.1), width=col_width - Inches(0.8), height=Inches(7.4))

    # Box 5: Operational Flowchart
    add_section_box(c2_left, Inches(16.1), col_width, Inches(10.0), "5. OPERATIONAL DECISION & HARDWARE DROP LOOP", c_yellow)
    fig_flow = "docs/figures/fig_4_3_flowchart.png"
    if os.path.exists(fig_flow):
        slide.shapes.add_picture(fig_flow, c2_left + Inches(2.2), Inches(16.8), width=Inches(10.8), height=Inches(9.0))

    # Box 6: Mathematical Formulations
    add_section_box(c2_left, Inches(26.4), col_width, Inches(8.3), "6. CORE MATHEMATICAL FORMULATIONS", c_red)
    tb6 = slide.shapes.add_textbox(c2_left + Inches(0.2), Inches(27.0), col_width - Inches(0.4), Inches(7.4))
    tf6 = tb6.text_frame
    tf6.word_wrap = True
    p = tf6.paragraphs[0]
    p.text = "A. Deep beta-VAE ELBO Optimization Objective:\n   L(θ, ϕ; x, β) = E[log p_θ(x|z)] - β · D_KL(q_ϕ(z|x) || p(z)),  where β = 2.0\n\nB. Reconstruction MSE Anomaly Score & Dynamic Cutoff:\n   Score(x) = (1/D) ∑ (x_j - x̂_j)²  >  τ = μ_norm + 3σ_norm = 1.9325\n\nC. FedProx Non-IID Optimization with Proximal Regularizer:\n   min_w h_k(w; w^t) = F_k(w) + (μ/2) ||w - w^t||²,  where μ = 0.01\n   Global Aggregation: w^{t+1} = ∑ (n_k / N) w̃_k^{t+1}\n\nD. Local Differential Privacy (Laplace Mechanism):\n   w̃_k = w_k + Lap(0, C/ε),  where ε = 1.0, C = 1.0 (0.00% Privacy Leakage)"
    p.font.name = "Arial"
    p.font.size = Pt(12)
    p.font.color.rgb = c_yellow

    # -------------------------------------------------------------------------
    # COLUMN 3
    # -------------------------------------------------------------------------
    # Box 7: Live SOC
    add_section_box(c3_left, Inches(6.0), col_width, Inches(6.8), "7. LIVE GLASSMORPHIC SOC THREAT COMMAND DASHBOARD", c_green)
    fig_dash = "docs/dashboard_topology.jpg"
    if os.path.exists(fig_dash):
        slide.shapes.add_picture(fig_dash, c3_left + Inches(0.4), Inches(6.7), width=col_width - Inches(0.8), height=Inches(5.8))

    # Box 8: Convergence & Score
    add_section_box(c3_left, Inches(13.1), col_width, Inches(6.4), "8. CONVERGENCE & ANOMALY SCORE SEPARATION", c_sky)
    half_pw = (col_width - Inches(0.9)) / 2.0
    fig_conv = "output/fl_convergence.png"
    fig_anom = "output/anomaly_score_distribution.png"
    if os.path.exists(fig_conv):
        slide.shapes.add_picture(fig_conv, c3_left + Inches(0.3), Inches(13.8), width=half_pw, height=Inches(5.4))
    if os.path.exists(fig_anom):
        slide.shapes.add_picture(fig_anom, c3_left + Inches(0.6) + half_pw, Inches(13.8), width=half_pw, height=Inches(5.4))

    # Box 9: Confusion Matrix & ROC
    add_section_box(c3_left, Inches(19.8), col_width, Inches(6.4), "9. CONFUSION MATRIX & ROC-AUC VALIDATION", RGBColor(168, 85, 247))
    fig_cm = "output/confusion_matrix.png"
    fig_roc = "output/roc_curve.png"
    if os.path.exists(fig_cm):
        slide.shapes.add_picture(fig_cm, c3_left + Inches(0.3), Inches(20.5), width=half_pw, height=Inches(5.4))
    if os.path.exists(fig_roc):
        slide.shapes.add_picture(fig_roc, c3_left + Inches(0.6) + half_pw, Inches(20.5), width=half_pw, height=Inches(5.4))

    # Box 10: State-of-the-Art Benchmarks
    add_section_box(c3_left, Inches(26.4), col_width, Inches(8.3), "10. BENCHMARK COMPARISON & REAL-WORLD IMPACT", c_yellow)
    fig_bench = "docs/figures/fig_9_9_benchmark.png"
    if os.path.exists(fig_bench):
        slide.shapes.add_picture(fig_bench, c3_left + Inches(0.4), Inches(27.0), width=col_width - Inches(0.8), height=Inches(4.4))

    tb10 = slide.shapes.add_textbox(c3_left + Inches(0.2), Inches(31.5), col_width - Inches(0.4), Inches(3.0))
    tf10 = tb10.text_frame
    tf10.word_wrap = True
    p = tf10.paragraphs[0]
    p.text = "Key Experimental Takeaways:\n• 99.42% Overall Accuracy & 98.71% Zero-Day Exploit Detection Recall.\n• 4.2 ms Line-Rate Reactive Hardware Mitigation via OpenFlow Priority 65535 drops.\n• Formal LDP Privacy (ε=1.0) guarantees zero data leakage across multi-tenant subnets.\n• Edge-Deployable: <38.6 MB RAM footprint & <4.2% CPU overhead on commodity gateways.\n• Future Scope: Hardware ASIC compilation into programmable P4 data planes (Intel Tofino)."
    p.font.name = "Arial"
    p.font.size = Pt(11.5)
    p.font.bold = True
    p.font.color.rgb = c_slate

    # =========================================================================
    # FOOTER
    # =========================================================================
    footer = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(35.1), Inches(47), Inches(0.5))
    footer.fill.solid()
    footer.fill.fore_color.rgb = c_navy
    footer.line.color.rgb = c_sky

    tb_ft = slide.shapes.add_textbox(Inches(0.6), Inches(35.1), Inches(46.8), Inches(0.5))
    tf_ft = tb_ft.text_frame
    p = tf_ft.paragraphs[0]
    p.text = "RAMACHANDRA COLLEGE OF ENGINEERING (AUTONOMOUS) • DEPARTMENT OF CSE (CYBER SECURITY) • B.TECH MAJOR PROJECT DEFENSE 2026-2027 • GITHUB: github.com/Ravikiran21856/sdn-federated-intrusion-detection"
    p.font.name = "Arial"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = c_muted
    p.alignment = PP_ALIGN.CENTER

    out_pptx = "AEGISNET_PROJECT_POSTER.pptx"
    prs.save(out_pptx)
    print(f"Generated {out_pptx} successfully!")

    # Copy to docs as well
    import shutil
    shutil.copyfile(out_pptx, "docs/AEGISNET_PROJECT_POSTER.pptx")
    print("Copied to docs/AEGISNET_PROJECT_POSTER.pptx!")

if __name__ == '__main__':
    generate_pptx_poster()
