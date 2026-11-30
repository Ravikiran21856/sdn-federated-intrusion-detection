"""
AEGISNET - Portrait PowerPoint Poster Builder
Builds a fully editable 24" x 32" portrait PPTX poster slide
matching the user's reference image layout and AEGISNET project data:
- Deep navy header with title, subtitle, department (NO COLLEGE NAME)
- 4 key metrics cards in a row
- Executive Value Proposition (2 columns)
- 4-Tier Autonomous Defense Architecture (4 process blocks)
- Split bottom cards: Empirical Performance & Distributed SDN Topology
- Footer bar with candidate details (NVV RAVI KIRAN, 24ME5A4605, Ms. G. VISHNU PRIYANKA)
"""

import os
import shutil
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

PPTX_PATH = "AEGISNET_PORTRAIT_POSTER.pptx"
DOCS_PPTX = "docs/AEGISNET_PORTRAIT_POSTER.pptx"

def create_portrait_pptx():
    prs = Presentation()
    # 24 inches wide by 32 inches high (standard portrait poster, 3:4 aspect ratio)
    prs.slide_width = Inches(24)
    prs.slide_height = Inches(32)
    blank_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(blank_layout)

    # Palette
    C_BG = RGBColor(241, 245, 249)        # Light background #F1F5F9
    C_HEADER = RGBColor(10, 25, 47)       # Midnight navy #0A192F
    C_CARD_BG = RGBColor(255, 255, 255)   # White
    C_CARD_BORDER = RGBColor(226, 232, 240) # Slate border #E2E8F0
    C_PRIMARY_BLUE = RGBColor(30, 58, 138)# Royal blue #1E3A8A
    C_ACCENT_BLUE = RGBColor(2, 132, 199) # Electric blue #0284C7
    C_TEXT_MAIN = RGBColor(15, 23, 42)    # Slate 900
    C_TEXT_MUTED = RGBColor(71, 85, 105)  # Slate 600
    C_CHEVRON_BG = RGBColor(15, 41, 66)   # Deep navy #0F2942
    C_WHITE = RGBColor(255, 255, 255)
    C_FOOTER = RGBColor(11, 19, 43)

    # Background
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(24), Inches(32))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_BG
    bg.line.color.rgb = C_BG

    margin = Inches(0.75)
    content_w = Inches(22.5)

    # 1. Header Banner
    header_h = Inches(3.2)
    header_top = Inches(0.6)
    hdr = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, margin, header_top, content_w, header_h)
    hdr.fill.solid()
    hdr.fill.fore_color.rgb = C_HEADER
    hdr.line.color.rgb = RGBColor(30, 41, 59)
    hdr.line.width = Pt(2)

    # Accent top line
    top_strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, margin + Inches(0.3), header_top + Inches(0.08), content_w - Inches(0.6), Inches(0.08))
    top_strip.fill.solid()
    top_strip.fill.fore_color.rgb = C_ACCENT_BLUE
    top_strip.line.fill.background()

    # Title & Subtitle Text Box
    tx_box = slide.shapes.add_textbox(margin + Inches(0.6), header_top + Inches(0.25), content_w - Inches(1.2), header_h - Inches(0.5))
    tf = tx_box.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    p0.text = "AEGISNET"
    p0.font.name = "Arial"
    p0.font.size = Pt(44)
    p0.font.bold = True
    p0.font.color.rgb = C_WHITE

    p1 = tf.add_paragraph()
    p1.text = "Zero-Day Exploit Detection in Network Traffic via Federated Learning"
    p1.font.name = "Arial"
    p1.font.size = Pt(20)
    p1.font.bold = True
    p1.font.color.rgb = RGBColor(248, 250, 252)

    p2 = tf.add_paragraph()
    p2.text = "for Distributed Intrusion Detection in Software-Defined Networking (SDN)"
    p2.font.name = "Arial"
    p2.font.size = Pt(18)
    p2.font.bold = True
    p2.font.color.rgb = RGBColor(226, 232, 240)

    p3 = tf.add_paragraph()
    p3.text = "Department of Computer Science and Engineering (Cyber Security) | Major Academic Project"
    p3.font.name = "Arial"
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(148, 163, 184)

    # 2. 4 Metric Cards in a Row
    metric_top = header_top + header_h + Inches(0.35)
    metric_h = Inches(1.8)
    gap = Inches(0.3)
    card_w = (content_w - Inches(0.9)) / 4

    metrics_data = [
        ("99.42%", "Clean Accuracy", "Benign SDN campus flows"),
        ("98.71%", "Zero-Day Recall", "Novel exploits & Slowloris"),
        ("4.20 ms", "Line-Rate Drop", "OpenFlow 1.3 reactive table update"),
        ("38.60 MB", "Edge RAM Footprint", "Lightweight <4.2% CPU edge runtime")
    ]

    for i, (val, label, sub) in enumerate(metrics_data):
        cx = margin + i * (card_w + gap)
        c_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cx, metric_top, card_w, metric_h)
        c_shape.fill.solid()
        c_shape.fill.fore_color.rgb = C_CARD_BG
        c_shape.line.color.rgb = C_CARD_BORDER
        c_shape.line.width = Pt(1.5)

        # Top border accent
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, cx + Inches(0.2), metric_top + Inches(0.06), card_w - Inches(0.4), Inches(0.06))
        bar.fill.solid()
        bar.fill.fore_color.rgb = C_ACCENT_BLUE
        bar.line.fill.background()

        tb = slide.shapes.add_textbox(cx + Inches(0.1), metric_top + Inches(0.15), card_w - Inches(0.2), metric_h - Inches(0.3))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p = tf.paragraphs[0]
        p.text = val
        p.alignment = PP_ALIGN.CENTER
        p.font.name = "Arial"
        p.font.size = Pt(38)
        p.font.bold = True
        p.font.color.rgb = C_PRIMARY_BLUE

        p2 = tf.add_paragraph()
        p2.text = label
        p2.alignment = PP_ALIGN.CENTER
        p2.font.name = "Arial"
        p2.font.size = Pt(17)
        p2.font.bold = True
        p2.font.color.rgb = C_TEXT_MAIN

        p3 = tf.add_paragraph()
        p3.text = sub
        p3.alignment = PP_ALIGN.CENTER
        p3.font.name = "Arial"
        p3.font.size = Pt(11)
        p3.font.color.rgb = C_TEXT_MUTED

    # 3. Executive Value Proposition Card
    exec_top = metric_top + metric_h + Inches(0.35)
    exec_h = Inches(3.8)
    e_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, margin, exec_top, content_w, exec_h)
    e_shape.fill.solid()
    e_shape.fill.fore_color.rgb = C_CARD_BG
    e_shape.line.color.rgb = C_CARD_BORDER
    e_shape.line.width = Pt(1.5)

    e_title = slide.shapes.add_textbox(margin + Inches(0.4), exec_top + Inches(0.2), content_w - Inches(0.8), Inches(0.6))
    etf = e_title.text_frame
    ep = etf.paragraphs[0]
    ep.text = "EXECUTIVE VALUE PROPOSITION"
    ep.font.name = "Arial"
    ep.font.size = Pt(22)
    ep.font.bold = True
    ep.font.color.rgb = C_PRIMARY_BLUE

    # 2 columns inside Executive card
    col_w = (content_w - Inches(1.2)) / 2
    
    # Left Box
    tb_l = slide.shapes.add_textbox(margin + Inches(0.4), exec_top + Inches(0.85), col_w, Inches(2.6))
    tfl = tb_l.text_frame
    tfl.word_wrap = True
    
    pl1 = tfl.paragraphs[0]
    pl1.text = "• Zero Prior Signatures: Unsupervised β-VAE reconstructs latent normal network manifolds to detect novel, unseen zero-day exploits without signature latency."
    pl1.font.name = "Arial"
    pl1.font.size = Pt(14)
    pl1.font.color.rgb = C_TEXT_MAIN

    pl2 = tfl.add_paragraph()
    pl2.text = "\n• Zero Business Disruption: Shannon Port Entropy (H < 1.0) whitelist protects heavy campus database backups & video streams from false positive drops."
    pl2.font.name = "Arial"
    pl2.font.size = Pt(14)
    pl2.font.color.rgb = C_TEXT_MAIN

    # Right Box
    tb_r = slide.shapes.add_textbox(margin + Inches(0.4) + col_w + Inches(0.4), exec_top + Inches(0.85), col_w, Inches(2.6))
    tfr = tb_r.text_frame
    tfr.word_wrap = True

    pr1 = tfr.paragraphs[0]
    pr1.text = "• Privacy-Preserving Federated AI: Decentralized FedProx aggregation with formal Local DP (ε = 1.0) keeps raw payload logs strictly on-premise."
    pr1.font.name = "Arial"
    pr1.font.size = Pt(14)
    pr1.font.color.rgb = C_TEXT_MAIN

    pr2 = tfr.add_paragraph()
    pr2.text = "\n• Sub-5ms Line-Rate SDN Mitigation: Autonomous Ryu SDN controller installs proactive OpenFlow 1.3 drop rules directly onto edge OVS switches in 4.20 ms."
    pr2.font.name = "Arial"
    pr2.font.size = Pt(14)
    pr2.font.color.rgb = C_TEXT_MAIN

    # 4. 4-Tier Autonomous Defense Architecture Card
    arch_top = exec_top + exec_h + Inches(0.35)
    arch_h = Inches(3.6)
    a_shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, margin, arch_top, content_w, arch_h)
    a_shape.fill.solid()
    a_shape.fill.fore_color.rgb = C_CARD_BG
    a_shape.line.color.rgb = C_CARD_BORDER
    a_shape.line.width = Pt(1.5)

    a_title = slide.shapes.add_textbox(margin + Inches(0.4), arch_top + Inches(0.2), content_w - Inches(0.8), Inches(0.6))
    atf = a_title.text_frame
    ap = atf.paragraphs[0]
    ap.text = "4-TIER AUTONOMOUS DEFENSE ARCHITECTURE"
    ap.font.name = "Arial"
    ap.font.size = Pt(22)
    ap.font.bold = True
    ap.font.color.rgb = C_PRIMARY_BLUE

    # 4 Chevrons
    chev_w = (content_w - Inches(0.8) - Inches(0.9)) / 4
    chev_h = Inches(1.3)
    chev_y = arch_top + Inches(0.95)

    tiers_pptx = [
        ("Tier 1:\nWire Filter", "TCAM & Snort Rules\n(14.8 us)", "Early Line-Rate Drop\nBlocks known signatures at wire speed"),
        ("Tier 2:\nAI Flow Agent", "Shannon Port Entropy\n(108.7 us)", "Entropy Whitelisting\nProtects backups & flags port scans"),
        ("Tier 3:\nβ-VAE Engine", "Latent Rec. Loss\n(3.12 ms)", "Zero-Day Exploit Detection\nEvaluates MSE vs threshold τ = 1.9325"),
        ("Tier 4:\nAuto Response", "OpenFlow 1.3 Drop\n(4.20 ms)", "Dynamic SDN Isolation\nPushes reactive rules & FedProx sync")
    ]

    for i, (t_top, t_sub, t_detail) in enumerate(tiers_pptx):
        cx = margin + Inches(0.4) + i * (chev_w + Inches(0.3))
        chv = slide.shapes.add_shape(MSO_SHAPE.CHEVRON, cx, chev_y, chev_w, chev_h)
        chv.fill.solid()
        chv.fill.fore_color.rgb = C_CHEVRON_BG
        chv.line.color.rgb = C_ACCENT_BLUE
        chv.line.width = Pt(1.5)

        ctf = chv.text_frame
        ctf.word_wrap = True
        cp = ctf.paragraphs[0]
        cp.text = t_top.replace('\n', ' ')
        cp.alignment = PP_ALIGN.CENTER
        cp.font.name = "Arial"
        cp.font.size = Pt(14)
        cp.font.bold = True
        cp.font.color.rgb = RGBColor(56, 189, 248)

        cp2 = ctf.add_paragraph()
        cp2.text = t_sub.replace('\n', ' ')
        cp2.alignment = PP_ALIGN.CENTER
        cp2.font.name = "Arial"
        cp2.font.size = Pt(11)
        cp2.font.bold = True
        cp2.font.color.rgb = C_WHITE

        # Sub-explanation box
        stb = slide.shapes.add_textbox(cx, chev_y + chev_h + Inches(0.1), chev_w, Inches(1.0))
        stf = stb.text_frame
        stf.word_wrap = True
        sp = stf.paragraphs[0]
        sp.text = t_detail
        sp.alignment = PP_ALIGN.CENTER
        sp.font.name = "Arial"
        sp.font.size = Pt(11)
        sp.font.color.rgb = C_TEXT_MUTED

    # 5. Split Bottom Cards: Empirical Performance & Distributed SDN Topology
    split_top = arch_top + arch_h + Inches(0.35)
    split_h = Inches(10.8)
    split_w = (content_w - Inches(0.4)) / 2

    # Left Split Card
    s_left = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, margin, split_top, split_w, split_h)
    s_left.fill.solid()
    s_left.fill.fore_color.rgb = C_CARD_BG
    s_left.line.color.rgb = C_CARD_BORDER
    s_left.line.width = Pt(1.5)

    sl_title = slide.shapes.add_textbox(margin + Inches(0.3), split_top + Inches(0.2), split_w - Inches(0.6), Inches(0.6))
    sltf = sl_title.text_frame
    slp = sltf.paragraphs[0]
    slp.text = "EMPIRICAL PERFORMANCE & VALIDATION"
    slp.font.name = "Arial"
    slp.font.size = Pt(20)
    slp.font.bold = True
    slp.font.color.rgb = C_PRIMARY_BLUE

    # Add Chart Image
    chart_p = "docs/figures/anomaly_score_distribution.png"
    if os.path.exists(chart_p):
        slide.shapes.add_picture(chart_p, margin + Inches(0.3), split_top + Inches(0.85), width=split_w - Inches(0.6))

    # Add Bullets below chart
    sl_tb = slide.shapes.add_textbox(margin + Inches(0.3), split_top + Inches(5.8), split_w - Inches(0.6), Inches(4.7))
    sltf2 = sl_tb.text_frame
    sltf2.word_wrap = True

    bullets_l = [
        "• Bimodal Latent Separation: Benign flows exhibit tight reconstruction loss S(x) < 0.85, whereas novel zero-day attacks spike to S(x) > 2.50, establishing a clean cutoff at tau = 1.9325.",
        "\n• 0.998 Multi-Domain ROC-AUC: Validated across heterogeneous traffic from Enterprise LAN, Cloud Data Center, and Edge IoT subnets with 0.38% false alarm rate.",
        "\n• Non-IID FedProx Convergence: Regularization parameter mu = 0.01 prevents client drift during federated updates, achieving 99.42% accuracy in 50 rounds.",
        "\n• Benchmark Superiority: Zero-day recall of 98.71% significantly outperforms signature Snort (0.00% on novel exploits) and Central VAE (92.40%)."
    ]
    for b in bullets_l:
        p = sltf2.add_paragraph() if sltf2.paragraphs[0].text else sltf2.paragraphs[0]
        p.text = b
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.color.rgb = C_TEXT_MAIN

    # Right Split Card
    s_right = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, margin + split_w + Inches(0.4), split_top, split_w, split_h)
    s_right.fill.solid()
    s_right.fill.fore_color.rgb = C_CARD_BG
    s_right.line.color.rgb = C_CARD_BORDER
    s_right.line.width = Pt(1.5)

    sr_title = slide.shapes.add_textbox(margin + split_w + Inches(0.7), split_top + Inches(0.2), split_w - Inches(0.6), Inches(0.6))
    srtf = sr_title.text_frame
    srp = srtf.paragraphs[0]
    srp.text = "DISTRIBUTED SDN TOPOLOGY & LIVE SOC"
    srp.font.name = "Arial"
    srp.font.size = Pt(20)
    srp.font.bold = True
    srp.font.color.rgb = C_PRIMARY_BLUE

    # Add Dashboard Picture
    dash_p = "docs/dashboard_topology.jpg"
    if os.path.exists(dash_p):
        slide.shapes.add_picture(dash_p, margin + split_w + Inches(0.7), split_top + Inches(0.85), width=split_w - Inches(0.6))

    # Add Bullets below dashboard
    sr_tb = slide.shapes.add_textbox(margin + split_w + Inches(0.7), split_top + Inches(5.8), split_w - Inches(0.6), Inches(4.7))
    srtf2 = sr_tb.text_frame
    srtf2.word_wrap = True

    bullets_r = [
        "• Multi-Domain Federated Coordination Fabric: Ryu controllers govern Domain 1 (Enterprise s1), Domain 2 (Data Center s2), and Domain 3 (IoT s3), synchronizing weights via FedProx.",
        "\n• 1-Second WebSocket Telemetry: Real-time glassmorphic dashboard monitoring flow rates, reconstruction loss curves, and active OpenFlow flow drops.",
        "\n• Autonomous Tri-State Defense Actions: Edge OVS switches execute tri-state decisions: Line-Rate Forward, Entropy Whitelist, and Line-Rate Drop (4.20 ms).",
        "\n• Zero Hardware Cost: Runs seamlessly on commodity edge CPUs with <38.60 MB RAM footprint and <4.2% CPU utilization."
    ]
    for b in bullets_r:
        p = srtf2.add_paragraph() if srtf2.paragraphs[0].text else srtf2.paragraphs[0]
        p.text = b
        p.font.name = "Arial"
        p.font.size = Pt(13)
        p.font.color.rgb = C_TEXT_MAIN

    # 6. Footer Banner (NO COLLEGE NAME)
    footer_top = Inches(30.8)
    footer_h = Inches(0.8)
    ftr = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, margin, footer_top, content_w, footer_h)
    ftr.fill.solid()
    ftr.fill.fore_color.rgb = C_FOOTER
    ftr.line.color.rgb = RGBColor(30, 41, 59)

    ftb = slide.shapes.add_textbox(margin, footer_top + Inches(0.12), content_w, Inches(0.55))
    ftf = ftb.text_frame
    fp = ftf.paragraphs[0]
    fp.text = "Candidate: NVV RAVI KIRAN (Roll No: 24ME5A4605)   |   Project Guide: Ms. G. VISHNU PRIYANKA, Asst. Professor   |   Academic Year: 2026–2027"
    fp.alignment = PP_ALIGN.CENTER
    fp.font.name = "Arial"
    fp.font.size = Pt(15)
    fp.font.bold = True
    fp.font.color.rgb = C_WHITE

    # Save presentation
    prs.save(PPTX_PATH)
    shutil.copy(PPTX_PATH, DOCS_PPTX)
    print(f"Generated {PPTX_PATH} and copied to {DOCS_PPTX} successfully!")

if __name__ == "__main__":
    create_portrait_pptx()
