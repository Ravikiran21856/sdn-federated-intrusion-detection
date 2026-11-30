"""
Builds an interactive, high-resolution portrait HTML5/CSS3 web poster
matching the uploaded reference image:
- Clean modern executive design with 3:4 portrait aspect ratio
- Deep navy header with shield icon, title, subtitle, and department (NO COLLEGE NAME)
- 4 key metrics cards
- Executive Value Proposition
- 4-Tier Autonomous Defense Architecture (interactive chevrons)
- Split bottom: Empirical Performance (Anomaly Score chart) & Distributed SDN Topology (Dashboard)
- Footer bar with author and guide details (NO COLLEGE NAME)
- Print stylesheet for direct browser printing (Ctrl+P) to PDF/Plotter
"""

import os
import shutil

HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AEGISNET - Academic Project Poster</title>
  <style>
    :root {
      --bg: #f1f5f9;
      --card-bg: #ffffff;
      --header-bg: #0a192f;
      --primary-blue: #1e3a8a;
      --accent-blue: #0284c7;
      --accent-cyan: #38bdf8;
      --text-main: #0f172a;
      --text-muted: #475569;
      --border-color: #e2e8f0;
      --chevron-bg: #0f2942;
      --footer-bg: #0b132b;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
    }

    body {
      background-color: var(--bg);
      color: var(--text-main);
      padding: 30px;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
    }

    .poster-container {
      width: 1200px;
      max-width: 100%;
      background: var(--bg);
      display: flex;
      flex-direction: column;
      gap: 20px;
      box-shadow: 0 20px 45px rgba(0,0,0,0.12);
      border-radius: 18px;
      padding: 24px;
    }

    /* 1. Header Banner */
    .header-banner {
      background: var(--header-bg);
      border-radius: 14px;
      padding: 24px 30px;
      position: relative;
      display: flex;
      align-items: center;
      gap: 25px;
      border: 1px solid #1e293b;
      box-shadow: 0 4px 15px rgba(10, 25, 47, 0.4);
      overflow: hidden;
    }

    .header-banner::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 5px;
      background: linear-gradient(90deg, #0284c7, #38bdf8, #0284c7);
    }

    .shield-icon {
      width: 76px;
      height: 76px;
      flex-shrink: 0;
    }

    .header-content {
      flex: 1;
    }

    .header-title {
      font-size: 38px;
      font-weight: 800;
      letter-spacing: 1.5px;
      color: #ffffff;
      text-transform: uppercase;
      line-height: 1.1;
      margin-bottom: 6px;
    }

    .header-subtitle {
      font-size: 17px;
      font-weight: 700;
      color: #f8fafc;
      line-height: 1.35;
      margin-bottom: 4px;
    }

    .header-sub2 {
      font-size: 15px;
      font-weight: 600;
      color: #e2e8f0;
      line-height: 1.35;
      margin-bottom: 8px;
    }

    .header-dept {
      font-size: 13px;
      font-weight: 500;
      color: #94a3b8;
      letter-spacing: 0.5px;
    }

    /* 2. Four Metric Cards */
    .metrics-row {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
    }

    .metric-card {
      background: var(--card-bg);
      border: 1px solid var(--border-color);
      border-radius: 12px;
      padding: 18px 14px;
      text-align: center;
      box-shadow: 0 4px 12px rgba(0,0,0,0.03);
      position: relative;
      overflow: hidden;
      transition: transform 0.2s ease;
    }

    .metric-card:hover {
      transform: translateY(-2px);
      box-shadow: 0 8px 18px rgba(2, 132, 199, 0.12);
    }

    .metric-card::before {
      content: '';
      position: absolute;
      top: 0;
      left: 15%;
      right: 15%;
      height: 4px;
      background: var(--accent-blue);
      border-radius: 0 0 4px 4px;
    }

    .metric-val {
      font-size: 36px;
      font-weight: 800;
      color: var(--primary-blue);
      line-height: 1.1;
      margin-bottom: 6px;
    }

    .metric-label {
      font-size: 15px;
      font-weight: 700;
      color: var(--text-main);
      margin-bottom: 4px;
    }

    .metric-sub {
      font-size: 11px;
      color: var(--text-muted);
      line-height: 1.3;
    }

    /* 3. Section Cards */
    .section-card {
      background: var(--card-bg);
      border: 1px solid var(--border-color);
      border-radius: 14px;
      padding: 22px 26px;
      box-shadow: 0 4px 14px rgba(0,0,0,0.03);
    }

    .section-title {
      font-size: 19px;
      font-weight: 800;
      color: var(--primary-blue);
      text-transform: uppercase;
      letter-spacing: 0.8px;
      margin-bottom: 14px;
      padding-bottom: 8px;
      border-bottom: 1.5px solid var(--border-color);
      display: flex;
      align-items: center;
      gap: 10px;
    }

    /* Executive Value Proposition Grid */
    .exec-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 22px;
    }

    .exec-item {
      display: flex;
      gap: 12px;
    }

    .exec-dot {
      width: 10px;
      height: 10px;
      border-radius: 50%;
      background: var(--accent-blue);
      margin-top: 6px;
      flex-shrink: 0;
    }

    .exec-text h4 {
      font-size: 15px;
      font-weight: 700;
      color: var(--text-main);
      margin-bottom: 4px;
    }

    .exec-text p {
      font-size: 13px;
      color: var(--text-muted);
      line-height: 1.45;
    }

    /* Chevrons Flow */
    .chevrons-container {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin-top: 6px;
    }

    .chevron-box {
      background: var(--chevron-bg);
      border: 1.5px solid var(--accent-cyan);
      border-radius: 10px;
      padding: 14px 10px;
      text-align: center;
      position: relative;
      color: #ffffff;
      box-shadow: 0 4px 10px rgba(15, 41, 66, 0.25);
    }

    .chevron-tier {
      font-size: 15px;
      font-weight: 800;
      color: var(--accent-cyan);
      margin-bottom: 4px;
      text-transform: uppercase;
    }

    .chevron-sub {
      font-size: 12px;
      font-weight: 700;
      color: #ffffff;
      margin-bottom: 8px;
    }

    .chevron-desc {
      font-size: 11px;
      color: #cbd5e1;
      line-height: 1.35;
      border-top: 1px solid rgba(255,255,255,0.15);
      padding-top: 6px;
    }

    /* Split Cards */
    .split-row {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }

    .chart-container {
      width: 100%;
      border-radius: 10px;
      overflow: hidden;
      margin-bottom: 14px;
      border: 1px solid var(--border-color);
      background: #ffffff;
      box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }

    .chart-container img {
      width: 100%;
      height: 240px;
      object-fit: cover;
      display: block;
    }

    .mini-table {
      width: 100%;
      border-collapse: collapse;
      margin-bottom: 14px;
      font-size: 11.5px;
      background: #f8fafc;
      border-radius: 6px;
      overflow: hidden;
      border: 1px solid #cbd5e1;
    }

    .mini-table th, .mini-table td {
      padding: 6px 10px;
      text-align: left;
    }

    .mini-table th {
      background: #0f172a;
      color: #ffffff;
      font-weight: 700;
    }

    .mini-table tr:nth-child(even) {
      background: #f1f5f9;
    }

    .highlight-cell {
      color: var(--accent-blue);
      font-weight: 700;
    }

    .bullet-list {
      list-style: none;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .bullet-list li {
      display: flex;
      gap: 10px;
      font-size: 12.5px;
      line-height: 1.45;
      color: var(--text-muted);
    }

    .bullet-list li strong {
      color: var(--text-main);
    }

    .bullet-list .dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--accent-blue);
      margin-top: 6px;
      flex-shrink: 0;
    }

    /* 4. Footer Banner */
    .footer-banner {
      background: var(--footer-bg);
      border-radius: 12px;
      padding: 16px 20px;
      text-align: center;
      color: #ffffff;
      font-size: 14px;
      font-weight: 700;
      letter-spacing: 0.5px;
      border: 1px solid #1e293b;
      box-shadow: 0 4px 12px rgba(11, 19, 43, 0.3);
    }

    .footer-banner span {
      color: var(--accent-cyan);
    }

    @media print {
      body {
        padding: 0;
        background: #ffffff;
      }
      .poster-container {
        box-shadow: none;
        padding: 15px;
        width: 100%;
      }
      @page {
        size: portrait;
        margin: 0;
      }
    }
  </style>
</head>
<body>

<div class="poster-container">
  
  <!-- 1. Header Banner -->
  <header class="header-banner">
    <svg class="shield-icon" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      <path d="M50 8L88 24V48C88 72 50 92 50 92C50 92 12 72 12 48V24L50 8Z" fill="#0284C7" stroke="#38BDF8" stroke-width="3"/>
      <path d="M50 18L78 30V48C78 66 50 80 50 80C50 80 22 66 22 48V30L50 18Z" fill="#FFFFFF"/>
      <circle cx="50" cy="48" r="10" fill="#0A192F"/>
    </svg>
    <div class="header-content">
      <h1 class="header-title">AEGISNET</h1>
      <div class="header-subtitle">Zero-Day Exploit Detection in Network Traffic via Federated Learning</div>
      <div class="header-sub2">for Distributed Intrusion Detection in Software-Defined Networking (SDN)</div>
      <div class="header-dept">Department of Computer Science and Engineering (Cyber Security) | Major Academic Project</div>
    </div>
  </header>

  <!-- 2. Four Key Metrics Row -->
  <section class="metrics-row">
    <div class="metric-card">
      <div class="metric-val">99.42%</div>
      <div class="metric-label">Clean Accuracy</div>
      <div class="metric-sub">Benign SDN campus flows</div>
    </div>
    <div class="metric-card">
      <div class="metric-val">98.71%</div>
      <div class="metric-label">Zero-Day Recall</div>
      <div class="metric-sub">Novel exploits &amp; Slowloris</div>
    </div>
    <div class="metric-card">
      <div class="metric-val">4.20 ms</div>
      <div class="metric-label">Line-Rate Drop</div>
      <div class="metric-sub">OpenFlow 1.3 reactive update</div>
    </div>
    <div class="metric-card">
      <div class="metric-val">38.60 MB</div>
      <div class="metric-label">Edge RAM Footprint</div>
      <div class="metric-sub">Lightweight &lt;4.2% CPU runtime</div>
    </div>
  </section>

  <!-- 3. Executive Value Proposition -->
  <section class="section-card">
    <h2 class="section-title">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon></svg>
      Executive Value Proposition
    </h2>
    <div class="exec-grid">
      <div class="exec-item">
        <div class="exec-dot"></div>
        <div class="exec-text">
          <h4>Zero Prior Signatures</h4>
          <p>Unsupervised &beta;-VAE reconstructs latent normal network manifolds to detect novel, unseen zero-day exploits without signature latency.</p>
        </div>
      </div>
      <div class="exec-item">
        <div class="exec-dot"></div>
        <div class="exec-text">
          <h4>Privacy-Preserving Federated AI</h4>
          <p>Decentralized FedProx aggregation with formal Local DP (&epsilon; = 1.0) keeps raw payload telemetry strictly on local domain controllers.</p>
        </div>
      </div>
      <div class="exec-item">
        <div class="exec-dot"></div>
        <div class="exec-text">
          <h4>Zero Business Disruption</h4>
          <p>Shannon Port Entropy (H &lt; 1.0) whitelist protects heavy campus database backups &amp; bulk transfers from false positive drops.</p>
        </div>
      </div>
      <div class="exec-item">
        <div class="exec-dot"></div>
        <div class="exec-text">
          <h4>Sub-5ms Line-Rate SDN Mitigation</h4>
          <p>Autonomous Ryu SDN controller installs proactive OpenFlow 1.3 drop rules directly onto edge OVS switches in under 4.20 ms.</p>
        </div>
      </div>
    </div>
  </section>

  <!-- 4. 4-Tier Autonomous Defense Architecture -->
  <section class="section-card">
    <h2 class="section-title">
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><rect x="3" y="3" width="7" height="7"></rect><rect x="14" y="3" width="7" height="7"></rect><rect x="14" y="14" width="7" height="7"></rect><rect x="3" y="14" width="7" height="7"></rect></svg>
      4-Tier Autonomous Defense Architecture
    </h2>
    <div class="chevrons-container">
      <div class="chevron-box">
        <div class="chevron-tier">Tier 1: Wire Filter</div>
        <div class="chevron-sub">TCAM &amp; Snort (14.8 &mu;s)</div>
        <div class="chevron-desc">Hardware early drop for known exploit signatures at line rate without CPU overhead.</div>
      </div>
      <div class="chevron-box">
        <div class="chevron-tier">Tier 2: AI Flow Agent</div>
        <div class="chevron-sub">Shannon Entropy (108.7 &mu;s)</div>
        <div class="chevron-desc">Fast statistical whitelisting for legitimate bulk data; flags distributed port scanning.</div>
      </div>
      <div class="chevron-box">
        <div class="chevron-tier">Tier 3: &beta;-VAE Engine</div>
        <div class="chevron-sub">Latent Rec. Loss (3.12 ms)</div>
        <div class="chevron-desc">Evaluates reconstruction loss MSE against dynamic anomaly threshold &tau; = 1.9325.</div>
      </div>
      <div class="chevron-box">
        <div class="chevron-tier">Tier 4: Auto Response</div>
        <div class="chevron-sub">OpenFlow Drop (4.20 ms)</div>
        <div class="chevron-desc">Autonomous Ryu rule dispatch to edge switches &amp; asynchronous FedProx global sync.</div>
      </div>
    </div>
  </section>

  <!-- 5. Split Bottom Row -->
  <div class="split-row">
    
    <!-- Left Card -->
    <section class="section-card">
      <h2 class="section-title">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>
        Empirical Performance &amp; Validation
      </h2>
      <div class="chart-container">
        <img src="figures/anomaly_score_distribution.png" alt="Anomaly Score Distribution">
      </div>
      <table class="mini-table">
        <thead>
          <tr>
            <th>Metric Benchmark</th>
            <th>Snort (Sig)</th>
            <th>Central VAE</th>
            <th>AEGISNET (Ours)</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Zero-Day Exploit Recall</td>
            <td>0.00% (Blind)</td>
            <td>92.40%</td>
            <td class="highlight-cell">98.71% (+6.31%)</td>
          </tr>
          <tr>
            <td>False Positive Rate</td>
            <td>4.85%</td>
            <td>1.82%</td>
            <td class="highlight-cell">0.38% (Lowest)</td>
          </tr>
        </tbody>
      </table>
      <ul class="bullet-list">
        <li>
          <div class="dot"></div>
          <div><strong>Bimodal Latent Separation:</strong> Normal benign traffic exhibits tight reconstruction error S(x) &lt; 0.85, whereas novel zero-day attacks spike to S(x) &gt; 2.50 (&tau; = 1.9325 cutoff).</div>
        </li>
        <li>
          <div class="dot"></div>
          <div><strong>0.998 Multi-Domain ROC-AUC:</strong> Tested across heterogeneous Enterprise LAN, Data Center, and IoT subnets with zero false drops on high-throughput transfers.</div>
        </li>
        <li>
          <div class="dot"></div>
          <div><strong>Non-IID FedProx Convergence:</strong> Regularization &mu; = 0.01 prevents client drift during federated updates, achieving 99.42% accuracy in 50 communication rounds.</div>
        </li>
      </ul>
    </section>

    <!-- Right Card -->
    <section class="section-card">
      <h2 class="section-title">
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="12" cy="12" r="10"></circle><line x1="2" y1="12" x2="22" y2="12"></line><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg>
        Distributed SDN Topology &amp; Live SOC
      </h2>
      <div class="chart-container">
        <img src="dashboard_topology.jpg" alt="SDN SOC Topology Dashboard">
      </div>
      <table class="mini-table">
        <thead>
          <tr>
            <th>SOC Control Plane</th>
            <th>Polling Rate</th>
            <th>Flow Protocol</th>
            <th>Isolation Speed</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>Ryu SDN Controller</td>
            <td>1000 ms (1 Hz)</td>
            <td>OpenFlow 1.3</td>
            <td class="highlight-cell">4.20 ms Line-Rate</td>
          </tr>
        </tbody>
      </table>
      <ul class="bullet-list">
        <li>
          <div class="dot"></div>
          <div><strong>Multi-Domain Federated Coordination Fabric:</strong> Ryu controllers govern Domain 1 (Campus), Domain 2 (Cloud), and Domain 3 (IoT) with asynchronous FedProx updates.</div>
        </li>
        <li>
          <div class="dot"></div>
          <div><strong>1-Second WebSocket Telemetry:</strong> Real-time glassmorphic dashboard monitoring flow rates, reconstruction loss curves, and active OpenFlow reactive drop rules.</div>
        </li>
        <li>
          <div class="dot"></div>
          <div><strong>Autonomous Tri-State Defense Actions:</strong> Edge OVS switches execute tri-state decisions: Line-Rate Forward, Entropy Whitelist, and Line-Rate Drop (4.20 ms).</div>
        </li>
      </ul>
    </section>

  </div>

  <!-- 6. Footer Banner (NO COLLEGE NAME) -->
  <footer class="footer-banner">
    Candidate: <span>NVV RAVI KIRAN (Roll No: 24ME5A4605)</span> &nbsp;&nbsp;|&nbsp;&nbsp; 
    Project Guide: <span>Ms. G. VISHNU PRIYANKA, Assistant Professor</span> &nbsp;&nbsp;|&nbsp;&nbsp; 
    Academic Year: <span>2026–2027</span>
  </footer>

</div>

</body>
</html>
"""

def main():
    root_html = "portrait_poster.html"
    docs_html = "docs/portrait_poster.html"
    
    with open(root_html, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)
    print(f"Generated {root_html}")
    
    with open(docs_html, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)
    print(f"Generated {docs_html}")

if __name__ == "__main__":
    main()
