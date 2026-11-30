import os

def generate_html_poster():
    html_content = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AEGISNET: Final Year Project Defense Poster - Ramachandra College of Engineering</title>
    <style>
        :root {
            --bg-dark: #0b0f19;
            --card-bg: rgba(15, 23, 42, 0.85);
            --card-border: #1e293b;
            --accent-blue: #38bdf8;
            --accent-green: #10b981;
            --accent-red: #f43f5e;
            --accent-yellow: #fde047;
            --accent-purple: #a855f7;
            --text-light: #f8fafc;
            --text-muted: #94a3b8;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }

        body {
            background-color: var(--bg-dark);
            color: var(--text-light);
            font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.5;
            padding: 24px;
            background-image: 
                radial-gradient(circle at 10% 10%, rgba(56, 189, 248, 0.05) 0%, transparent 40%),
                radial-gradient(circle at 90% 90%, rgba(16, 185, 129, 0.05) 0%, transparent 40%),
                linear-gradient(rgba(255, 255, 255, 0.02) 1px, transparent 1px),
                linear-gradient(90deg, rgba(255, 255, 255, 0.02) 1px, transparent 1px);
            background-size: 100% 100%, 100% 100%, 40px 40px, 40px 40px;
        }

        .poster-wrapper {
            max-width: 1800px;
            margin: 0 auto;
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        /* HEADER BANNER */
        .poster-header {
            background: linear-gradient(135deg, rgba(15, 23, 42, 0.95), rgba(30, 41, 59, 0.9));
            border: 2px solid rgba(56, 189, 248, 0.4);
            border-radius: 16px;
            padding: 24px 32px;
            display: grid;
            grid-template-columns: auto 1fr auto;
            gap: 28px;
            align-items: center;
            box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.7), 0 0 20px rgba(56, 189, 248, 0.15);
            backdrop-filter: blur(12px);
        }

        .college-logo {
            width: 110px;
            height: auto;
            filter: drop-shadow(0 4px 10px rgba(0,0,0,0.5));
        }

        .header-content h1 {
            color: var(--accent-red);
            font-size: 26px;
            font-weight: 800;
            letter-spacing: 0.5px;
            text-transform: uppercase;
        }

        .header-content .affil {
            color: var(--text-muted);
            font-size: 13px;
            margin-top: 2px;
        }

        .header-content .dept {
            color: var(--accent-blue);
            font-size: 16px;
            font-weight: 700;
            margin-top: 4px;
        }

        .header-content .project-title {
            color: #ffffff;
            font-size: 22px;
            font-weight: 800;
            margin-top: 10px;
            line-height: 1.3;
        }

        .header-content .codename {
            color: var(--accent-green);
            font-size: 15px;
            font-weight: 700;
            margin-top: 4px;
        }

        .author-box {
            background: rgba(15, 23, 42, 0.7);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 16px 20px;
            min-width: 340px;
        }

        .author-box .label {
            font-size: 11px;
            color: var(--accent-blue);
            text-transform: uppercase;
            font-weight: 700;
            letter-spacing: 1px;
            border-bottom: 1px solid rgba(56, 189, 248, 0.3);
            padding-bottom: 4px;
            margin-bottom: 8px;
        }

        .author-box .name {
            font-size: 16px;
            font-weight: 800;
            color: #ffffff;
        }

        .author-box .roll {
            font-size: 14px;
            font-weight: 700;
            color: var(--accent-yellow);
        }

        .author-box .guide {
            font-size: 13px;
            color: var(--text-muted);
            margin-top: 8px;
        }

        .author-box .guide strong {
            color: #ffffff;
        }

        /* METRICS BAR */
        .metrics-bar {
            display: grid;
            grid-template-columns: repeat(6, 1fr);
            gap: 14px;
        }

        .metric-pill {
            background: var(--card-bg);
            border: 1px solid;
            border-radius: 12px;
            padding: 12px 16px;
            box-shadow: 0 4px 15px rgba(0,0,0,0.3);
            display: flex;
            flex-direction: column;
            justify-content: center;
        }

        .metric-pill.green { border-color: var(--accent-green); }
        .metric-pill.blue { border-color: var(--accent-blue); }
        .metric-pill.red { border-color: var(--accent-red); }
        .metric-pill.yellow { border-color: var(--accent-yellow); }
        .metric-pill.purple { border-color: var(--accent-purple); }
        .metric-pill.cyan { border-color: #06b6d4; }

        .metric-val {
            font-size: 20px;
            font-weight: 900;
        }
        .metric-pill.green .metric-val { color: var(--accent-green); }
        .metric-pill.blue .metric-val { color: var(--accent-blue); }
        .metric-pill.red .metric-val { color: var(--accent-red); }
        .metric-pill.yellow .metric-val { color: var(--accent-yellow); }
        .metric-pill.purple .metric-val { color: var(--accent-purple); }
        .metric-pill.cyan .metric-val { color: #06b6d4; }

        .metric-label {
            font-size: 11px;
            color: var(--text-muted);
            font-weight: 600;
            text-transform: uppercase;
        }

        /* MAIN POSTER 3-COLUMN GRID */
        .poster-columns {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 20px;
        }

        .column {
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        /* CARDS */
        .card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 14px;
            overflow: hidden;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
            display: flex;
            flex-direction: column;
        }

        .card-header {
            background: rgba(30, 41, 59, 0.8);
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
            padding: 12px 18px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .card-header .badge {
            width: 5px;
            height: 18px;
            border-radius: 3px;
        }
        .badge.blue { background-color: var(--accent-blue); }
        .badge.green { background-color: var(--accent-green); }
        .badge.red { background-color: var(--accent-red); }
        .badge.purple { background-color: var(--accent-purple); }
        .badge.yellow { background-color: var(--accent-yellow); }

        .card-header h2 {
            font-size: 15px;
            font-weight: 700;
            color: #ffffff;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        .card-body {
            padding: 18px;
            font-size: 13px;
            color: #cbd5e1;
            display: flex;
            flex-direction: column;
            gap: 12px;
        }

        .card-body p {
            text-align: justify;
        }

        .bullet-item {
            display: flex;
            gap: 8px;
            margin-bottom: 6px;
        }

        .bullet-item .dot {
            color: var(--accent-blue);
            font-weight: bold;
        }

        .fig-container {
            background: #020617;
            border: 1px solid #1e293b;
            border-radius: 10px;
            padding: 8px;
            text-align: center;
            overflow: hidden;
        }

        .fig-container img {
            max-width: 100%;
            height: auto;
            border-radius: 6px;
            display: block;
            margin: 0 auto;
        }

        .fig-caption {
            font-size: 11px;
            color: var(--text-muted);
            margin-top: 6px;
            font-style: italic;
        }

        .side-by-side {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
        }

        .math-box {
            background: rgba(2, 6, 23, 0.8);
            border: 1px solid rgba(253, 224, 71, 0.3);
            border-radius: 8px;
            padding: 10px;
            font-family: 'Consolas', 'Courier New', monospace;
            font-size: 12px;
            color: var(--accent-yellow);
            text-align: center;
            font-weight: 600;
            margin: 4px 0;
        }

        /* TABLE */
        .benchmark-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 11px;
            margin-top: 4px;
        }

        .benchmark-table th {
            background: #1e293b;
            color: var(--accent-blue);
            padding: 8px 6px;
            text-align: left;
            border-bottom: 2px solid #334155;
            font-weight: 700;
        }

        .benchmark-table td {
            padding: 6px;
            border-bottom: 1px solid #1e293b;
            color: #cbd5e1;
        }

        .benchmark-table tr:nth-child(even) {
            background: rgba(255, 255, 255, 0.02);
        }

        .benchmark-table td.highlight {
            color: var(--accent-green);
            font-weight: 700;
        }

        /* FOOTER */
        .poster-footer {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 12px;
            padding: 14px 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-size: 12px;
            color: var(--text-muted);
        }

        .footer-left strong {
            color: #ffffff;
        }

        .footer-right a {
            color: var(--accent-blue);
            text-decoration: none;
            font-weight: 600;
        }

        /* PRINT STYLES */
        @media print {
            body {
                background: #ffffff !important;
                color: #000000 !important;
                padding: 0 !important;
            }
            .poster-wrapper {
                max-width: 100% !important;
            }
            .poster-header, .card, .metric-pill, .poster-footer {
                background: #ffffff !important;
                border: 1px solid #333333 !important;
                color: #000000 !important;
                box-shadow: none !important;
            }
            .header-content h1 { color: #c00000 !important; }
            .header-content .project-title { color: #000000 !important; }
            .card-header { background: #f1f5f9 !important; color: #000000 !important; }
            .card-header h2 { color: #000000 !important; }
            .card-body { color: #222222 !important; }
            .math-box { background: #f8fafc !important; color: #000000 !important; border: 1px solid #999 !important; }
            .metric-val { color: #000000 !important; }
        }
    </style>
</head>
<body>

<div class="poster-wrapper">

    <!-- HEADER BANNER -->
    <header class="poster-header">
        <img src="college_logo.png" alt="College Logo" class="college-logo">
        <div class="header-content">
            <h1>Ramachandra College of Engineering (Autonomous)</h1>
            <div class="affil">(Approved by AICTE, Permanently Affiliated to JNTUK: Kakinada, Accredited by NAAC A+ & NBA) • Eluru, A.P.</div>
            <div class="dept">Department of Computer Science and Engineering (Cyber Security)</div>
            <div class="project-title">ZERO-DAY EXPLOIT DETECTION IN NETWORK TRAFFIC VIA FEDERATED LEARNING FOR DISTRIBUTED INTRUSION DETECTION IN SOFTWARE-DEFINED NETWORKING (SDN)</div>
            <div class="codename">AEGISNET: Autonomous Multi-Domain Edge Defense via Deep &beta;-VAE & FedProx Optimization</div>
        </div>
        <div class="author-box">
            <div class="label">Candidate & Mentor Details</div>
            <div class="name">NVV RAVI KIRAN</div>
            <div class="roll">Roll No: 24ME5A4605</div>
            <div class="guide">Guide: <strong>Ms. G. VISHNU PRIYANKA</strong> (Asst. Prof)</div>
            <div class="guide">HoD: <strong>Dr. B. NARENDRA</strong> (HoD, Cyber Security)</div>
            <div class="guide">Academic Year: <strong>2026 – 2027</strong></div>
        </div>
    </header>

    <!-- METRICS HIGHLIGHTS -->
    <section class="metrics-bar">
        <div class="metric-pill green">
            <span class="metric-val">99.42%</span>
            <span class="metric-label">Overall Accuracy</span>
        </div>
        <div class="metric-pill blue">
            <span class="metric-val">98.71%</span>
            <span class="metric-label">Zero-Day Recall</span>
        </div>
        <div class="metric-pill red">
            <span class="metric-val">4.2 ms</span>
            <span class="metric-label">Line-Rate Drop (Priority 65535)</span>
        </div>
        <div class="metric-pill purple">
            <span class="metric-val">0.38%</span>
            <span class="metric-label">Ultra-Low False Alarms</span>
        </div>
        <div class="metric-pill yellow">
            <span class="metric-val">Formal LDP</span>
            <span class="metric-label">Privacy Budget &epsilon; = 1.0</span>
        </div>
        <div class="metric-pill cyan">
            <span class="metric-val">&lt; 38.6 MB</span>
            <span class="metric-label">RAM Footprint (&lt;4.2% CPU)</span>
        </div>
    </section>

    <!-- 3-COLUMN MAIN BODY -->
    <main class="poster-columns">

        <!-- COLUMN 1 -->
        <div class="column">
            
            <!-- Card 1: Problem Definition -->
            <div class="card">
                <div class="card-header">
                    <div class="badge red"></div>
                    <h2>1. Problem Definition & Motivation</h2>
                </div>
                <div class="card-body">
                    <p>Modern campus and enterprise networks decouple control and forwarding planes via Software-Defined Networking (SDN) to achieve dynamic programmability. However, perimeter defense encounters severe breakdown:</p>
                    <div class="bullet-item"><span class="dot">&bull;</span><div><strong>Signature Blindness:</strong> Legacy NIDS (Snort/Suricata) rely on static signatures. Polymorphic variants and unobserved zero-day exploits pass undetected.</div></div>
                    <div class="bullet-item"><span class="dot">&bull;</span><div><strong>Encryption Blind Spot:</strong> Over 90% of traffic is encrypted via TLS 1.3 and DoH (RFC 8484); DPI fails without costly decryption proxies.</div></div>
                    <div class="bullet-item"><span class="dot">&bull;</span><div><strong>Privacy Regulations:</strong> Cross-subnet traffic logs cannot be pooled centrally due to privacy mandates (GDPR, FERPA, DPDP Act).</div></div>
                    <div class="bullet-item"><span class="dot">&bull;</span><div><strong>Bulk Transfer False Alarms:</strong> Volumetric rate limiters misclassify scientific transfers (e.g. scp, rsync) as DDoS floods.</div></div>
                </div>
            </div>

            <!-- Card 2: 4-Tier Pipeline -->
            <div class="card">
                <div class="card-header">
                    <div class="badge blue"></div>
                    <h2>2. AEGISNET 4-Tier Progressive Pipeline</h2>
                </div>
                <div class="card-body">
                    <p>AEGISNET balances high wire speed with deep anomaly analysis through a progressive four-tier inspection hierarchy:</p>
                    <div class="bullet-item"><span class="dot">&bull;</span><div><strong>Tier 1 (Wire Filter):</strong> Fast OpenFlow 1.3 table matching (&lt; 0.4 ms).</div></div>
                    <div class="bullet-item"><span class="dot">&bull;</span><div><strong>Tier 2 (Flow Profiler):</strong> Stateful sliding window computing Port Diversity Ratio (PDR) &amp; Shannon Port Entropy.</div></div>
                    <div class="bullet-item"><span class="dot">&bull;</span><div><strong>Tier 3 (Neural Engine):</strong> Unsupervised deep &beta;-VAE anomaly inference.</div></div>
                    <div class="bullet-item"><span class="dot">&bull;</span><div><strong>Tier 4 (Hardware Drop):</strong> OpenFlow Flow-Mod DROP (Priority 65535).</div></div>
                    <div class="fig-container">
                        <img src="figures/fig_4_2_pipeline.png" alt="4-Tier Pipeline Architecture">
                        <div class="fig-caption">Fig. 1: 4-Tier progressive edge inspection and line-rate mitigation pipeline.</div>
                    </div>
                </div>
            </div>

            <!-- Card 3: Shannon Port Entropy & Bulk Safety -->
            <div class="card">
                <div class="card-header">
                    <div class="badge green"></div>
                    <h2>3. Bulk Transfer Safety via Port Entropy</h2>
                </div>
                <div class="card-body">
                    <p>To prevent disconnecting academic scientific transfers, AEGISNET evaluates Port Diversity Ratio (PDR) and Shannon Port Entropy:</p>
                    <div class="math-box">PDR = N_unique / N_total &nbsp;|&nbsp; H(P) = - &sum; p_i &middot; log2(p_i)</div>
                    <p>Legitimate bulk transfers (rsync, scp, streaming) concentrate on a single port (PDR &rarr; 0, H(P) &rarr; 0), whereas reconnaissance scans probe multiple ports (PDR &rarr; 1, H(P) &rarr; 1). This mathematical decoupling guarantees <strong>0.00% false drops on bulk academic transfers</strong>.</p>
                    <div class="fig-container">
                        <img src="figures/fig_5_2_shannon_entropy.png" alt="Shannon Port Entropy vs Length">
                        <div class="fig-caption">Fig. 2: Shannon port entropy vs packet length dispersion analysis.</div>
                    </div>
                </div>
            </div>

        </div>

        <!-- COLUMN 2 -->
        <div class="column">
            
            <!-- Card 4: Architecture -->
            <div class="card">
                <div class="card-header">
                    <div class="badge blue"></div>
                    <h2>4. Multi-Domain Architecture</h2>
                </div>
                <div class="card-body">
                    <p>AEGISNET spans three decoupled planes: Data Plane (Open vSwitch s1, s2, s3), Control Plane (Ryu C1, C2, C3 with local &beta;-VAE inference), and Federated Coordination Plane (FedProx central server).</p>
                    <div class="fig-container">
                        <img src="figures/fig_4_1_architecture.png" alt="Multi-Domain Architecture">
                        <div class="fig-caption">Fig. 3: Multi-Domain SDN architecture and federated coordination fabric.</div>
                    </div>
                </div>
            </div>

            <!-- Card 5: Operational Flow -->
            <div class="card">
                <div class="card-header">
                    <div class="badge yellow"></div>
                    <h2>5. Operational Flow &amp; Mitigation Loop</h2>
                </div>
                <div class="card-body">
                    <p>Ingress packets are evaluated against active flow tables. Table misses generate <code>OFPT_PACKET_IN</code> events. The Ryu controller extracts 16 flow telemetry features, scores reconstruction loss, and injects reactive drops in 4.2 ms.</p>
                    <div class="fig-container">
                        <img src="figures/fig_4_3_flowchart.png" alt="Operational Flowchart" style="max-height: 250px;">
                        <div class="fig-caption">Fig. 4: Operational flowchart of packet ingress, inference &amp; hardware drop.</div>
                    </div>
                </div>
            </div>

            <!-- Card 6: Mathematical Formulations -->
            <div class="card">
                <div class="card-header">
                    <div class="badge purple"></div>
                    <h2>6. Core Mathematical Formulations</h2>
                </div>
                <div class="card-body">
                    <p><strong>A. Deep Unsupervised &beta;-VAE ELBO Objective:</strong></p>
                    <div class="math-box">L(&theta;, &phi;; x, &beta;) = E[log p_&theta;(x|z)] - &beta; &middot; D_KL(q_&phi;(z|x) || p(z)), &nbsp; &beta; = 2.0</div>
                    <p><strong>B. Reconstruction Anomaly Score:</strong></p>
                    <div class="math-box">Score(x) = (1/D) &sum; (x_j - x&#770;_j)&sup2; &gt; &tau; = &mu;_norm + 3&sigma;_norm = 1.9325</div>
                    <p><strong>C. FedProx Non-IID Optimization with Proximal Term:</strong></p>
                    <div class="math-box">min h_k(w; w^t) = F_k(w) + (&mu;/2) ||w - w^t||&sup2;, &nbsp; &mu; = 0.01</div>
                    <p><strong>D. Local Differential Privacy (Laplace Mechanism):</strong></p>
                    <div class="math-box">w&#771;_k = w_k + Lap(0, C/&epsilon;), &nbsp; &epsilon; = 1.0, &nbsp; C = 1.0</div>
                    <div class="fig-container">
                        <img src="figures/fig_6_1_fedprox.png" alt="FedProx & LDP Architecture">
                        <div class="fig-caption">Fig. 5: Federated learning architecture with proximal loss &amp; LDP noise.</div>
                    </div>
                </div>
            </div>

        </div>

        <!-- COLUMN 3 -->
        <div class="column">
            
            <!-- Card 7: Live SOC -->
            <div class="card">
                <div class="card-header">
                    <div class="badge green"></div>
                    <h2>7. Live Glassmorphic SOC Operations Interface</h2>
                </div>
                <div class="card-body">
                    <p>Full-duplex WebSocket stream delivering 1000 ms telemetry ticks, live multi-domain topology, real-time loss tracking, and one-click manual exploit injection.</p>
                    <div class="fig-container">
                        <img src="dashboard_topology.jpg" alt="Live SOC Threat Command Dashboard">
                        <div class="fig-caption">Fig. 6: Live glassmorphic SOC command interface and multi-domain topology.</div>
                    </div>
                </div>
            </div>

            <!-- Card 8: Convergence & Anomaly Score -->
            <div class="card">
                <div class="card-header">
                    <div class="badge blue"></div>
                    <h2>8. Convergence &amp; Score Separation</h2>
                </div>
                <div class="card-body">
                    <div class="side-by-side">
                        <div class="fig-container">
                            <img src="figures/fl_convergence.png" alt="FedProx Convergence">
                            <div class="fig-caption">FedProx convergence (6 rounds).</div>
                        </div>
                        <div class="fig-container">
                            <img src="figures/anomaly_score_distribution.png" alt="Score Distribution">
                            <div class="fig-caption">Score separation at &tau; = 1.9325.</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Card 9: Evaluation & ROC -->
            <div class="card">
                <div class="card-header">
                    <div class="badge purple"></div>
                    <h2>9. Confusion Matrix &amp; ROC-AUC</h2>
                </div>
                <div class="card-body">
                    <div class="side-by-side">
                        <div class="fig-container">
                            <img src="figures/confusion_matrix.png" alt="Confusion Matrix">
                            <div class="fig-caption">99.42% overall accuracy.</div>
                        </div>
                        <div class="fig-container">
                            <img src="figures/roc_curve.png" alt="ROC Curve">
                            <div class="fig-caption">0.998 ROC-AUC.</div>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Card 10: Benchmark Table -->
            <div class="card">
                <div class="card-header">
                    <div class="badge yellow"></div>
                    <h2>10. State-of-the-Art Benchmark Comparison</h2>
                </div>
                <div class="card-body">
                    <table class="benchmark-table">
                        <thead>
                            <tr>
                                <th>Metric / Paradigm</th>
                                <th>Snort 3</th>
                                <th>Suricata 6</th>
                                <th>Centralized CNN</th>
                                <th>AEGISNET (Ours)</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Known Attack Acc.</td>
                                <td>74.2%</td>
                                <td>78.5%</td>
                                <td>96.1%</td>
                                <td class="highlight">99.42%</td>
                            </tr>
                            <tr>
                                <td>Zero-Day Recall</td>
                                <td>12.0%</td>
                                <td>15.4%</td>
                                <td>62.8%</td>
                                <td class="highlight">98.71%</td>
                            </tr>
                            <tr>
                                <td>Mitigation Latency</td>
                                <td>45.0 ms</td>
                                <td>38.0 ms</td>
                                <td>28.5 ms</td>
                                <td class="highlight">4.2 ms (OVS)</td>
                            </tr>
                            <tr>
                                <td>Privacy Protection</td>
                                <td>0% (Exposed)</td>
                                <td>0% (Exposed)</td>
                                <td>10% (Exposed)</td>
                                <td class="highlight">Formal LDP (&epsilon;=1.0)</td>
                            </tr>
                            <tr>
                                <td>RAM Footprint / CPU</td>
                                <td>180 MB / 14%</td>
                                <td>240 MB / 18%</td>
                                <td>520 MB / 32%</td>
                                <td class="highlight">&lt;38.6 MB / &lt;4.2%</td>
                            </tr>
                        </tbody>
                    </table>
                    <p style="margin-top: 8px;"><strong>Conclusion:</strong> AEGISNET eliminates dependency on static signature files while protecting cross-domain privacy. Future work explores compiling the neural pipeline into programmable P4 ASICs (Intel Tofino).</p>
                </div>
            </div>

        </div>

    </main>

    <!-- FOOTER -->
    <footer class="poster-footer">
        <div class="footer-left">
            <strong>Ramachandra College of Engineering (Autonomous)</strong> • Department of Computer Science and Engineering (Cyber Security) • B.Tech Final Year Project Defense 2026-2027
        </div>
        <div class="footer-right">
            Repository: <a href="https://github.com/Ravikiran21856/sdn-federated-intrusion-detection" target="_blank">github.com/Ravikiran21856/sdn-federated-intrusion-detection</a>
        </div>
    </footer>

</div>

</body>
</html>
"""
    with open("docs/poster.html", "w", encoding="utf-8") as f:
        f.write(html_content)
    print("Successfully generated docs/poster.html!")

if __name__ == '__main__':
    generate_html_poster()
