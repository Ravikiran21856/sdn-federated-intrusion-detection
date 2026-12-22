# Zero-Day Exploit Detection in Network Traffic via Federated Learning for Distributed Intrusion Detection in SDN Environments

[![Live Demo](https://img.shields.io/badge/Live_Demo-GitHub_Pages-brightgreen?style=for-the-badge&logo=github)](https://ravikiran21856.github.io/sdn-federated-intrusion-detection/)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-orange.svg)](https://pytorch.org/)
[![OpenFlow 1.3](https://img.shields.io/badge/OpenFlow-1.3-green.svg)](https://opennetworking.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An end-to-end distributed network security framework combining **Federated Learning (FL)**, **Deep Variational Autoencoders (Beta-VAE)**, and **Software-Defined Networking (SDN)** to detect and mitigate zero-day exploits across multi-domain network topologies without sharing raw packet data.

---

## 🌐 Live Interactive Web Dashboard

### 👉 **[Launch Live Demo on GitHub Pages](https://ravikiran21856.github.io/sdn-federated-intrusion-detection/)**
*Experience the fully animated cyber defense dashboard directly in your browser with real-time 1-second telemetry streams, SVG packet animations, and live OpenFlow flow table reactive rules.*

### 💻 1-Click Launch on Windows:
Double-click `START_DEMO.bat` (or run `python run_demo.py`) to automatically boot the server and open your browser!

### 💻 Run Locally via Terminal (FastAPI Backend):
```bash
pip install -r requirements.txt
python -m backend.main 8080
```
Open **[http://127.0.0.1:8080](http://127.0.0.1:8080)** for the dashboard and **[http://127.0.0.1:8080/docs](http://127.0.0.1:8080/docs)** for Swagger UI. *(See [`.env.example`](.env.example) for `AEGISNET_STRICT_AUTH`, `AEGISNET_CORS_ORIGINS`, `AEGISNET_DB_PATH`, and `AEGISNET_TTL_SWEEP_SEC`.)*

*(On Windows with multiple Python versions where `torch`/`fastapi` are installed under Python 3.14, run `py -3.14 -m backend.main 8080`.)*

### 🐳 Run with Docker:
```bash
docker build -t aegisnet .
docker run --rm -p 8080:8080 --env-file .env.example aegisnet
```

### 🔐 Authentication Accounts & API (Login / Sign Up):
- **Admin account**: `admin` / `admin` (`SDN_ROOT_ADMIN` — full control including rule deletion, FL rounds, and table resets).
- **Analyst account**: `analyst` / `analyst` (`SOC_ANALYST` — telemetry viewing and custom flow analysis).
- **Self-service Signup**: Click **Login / Sign Up → Create Account** in the dashboard (or `POST /api/signup`). New accounts are persisted in SQLite with per-user salted PBKDF2-HMAC-SHA256 hashes, support login via username or email (`POST /api/login`), and support server-side token revocation (`POST /api/logout`).

---

## 🎓 College Submission & Academic Defense Package

This repository is equipped with complete, publication-grade academic documentation and presentation materials for college final-year project / thesis submission:

| Academic Deliverable | Document / Tool | Description |
| :--- | :--- | :--- |
| **Written Research Paper (PDF)** | [`NVV_RAVI_KIRAN_24ME5A4605_RESEARCH_PAPER.pdf`](NVV_RAVI_KIRAN_24ME5A4605_RESEARCH_PAPER.pdf) | Publication-ready 4-page IEEE Manuscript PDF |
| **IEEE Research Paper (HTML)** | [`docs/paper.html`](docs/paper.html) | Interactive 2-column IEEE Conference Paper (Print with `Ctrl+P`) |
| **IEEE Research Paper (Markdown)**| [`docs/RESEARCH_PAPER.md`](docs/RESEARCH_PAPER.md) | Complete manuscript text, derivations & benchmark data |
| **IEEE LaTeX Source (.tex)** | [`docs/paper.tex`](docs/paper.tex) | Overleaf/IEEEtran publication template ready for submission |
| **Complete College Project Report** | [`docs/COLLEGE_PROJECT_REPORT.md`](docs/COLLEGE_PROJECT_REPORT.md) | Formal 6-Chapter Academic Dissertation / Thesis |
| **Printable Report (A4 / PDF)** | [`docs/report.html`](docs/report.html) / [`NVV_RAVI_KIRAN_24ME5A4605_PROJECT_REPORT.pdf`](NVV_RAVI_KIRAN_24ME5A4605_PROJECT_REPORT.pdf) | Formal 60-page bound dissertation PDF |
| **Project Defense Slide Deck** | [`docs/presentation.html`](docs/presentation.html) | Interactive 20-slide browser presentation (Press `F` for fullscreen, `S` for speaker notes) |
| **Presentation Notes & Script** | [`docs/PROJECT_PRESENTATION.md`](docs/PROJECT_PRESENTATION.md) | Slide-by-slide word-for-word spoken defense scripts |
| **Viva-Voce Preparation Guide** | [`docs/VIVA_VOCE_PREPARATION_GUIDE.md`](docs/VIVA_VOCE_PREPARATION_GUIDE.md) | Top 25 toughest examiner questions with model answers |
| **Project Executive Synopsis** | [`docs/PROJECT_SYNOPSIS.md`](docs/PROJECT_SYNOPSIS.md) | Formal 4-page synopsis for college committee review |
| **Final Submission Checklist** | [`docs/SUBMISSION_GUIDE.md`](docs/SUBMISSION_GUIDE.md) | Step-by-step printing, binding, and defense demo roadmap |
| **1-Click Demo Launcher** | [`START_DEMO.bat`](START_DEMO.bat) / [`run_demo.py`](run_demo.py) | Automated 1-click startup and browser launcher |

---

## 🌟 Key Highlights

- **Unsupervised Zero-Day Detection**: Traditional signature-based IDSs fail against unobserved exploits. This system trains a **Beta-VAE** strictly on baseline benign network flows. When novel zero-day attacks or stealth exploits occur, their irregular topology triggers high reconstruction error.
- **Privacy-Preserving Federated Architecture**: Decentralized SDN controllers (e.g., Ryu, ONOS) train local models across heterogeneous domains (Enterprise, Cloud DC, IoT/Edge) using **FedProx** and **Local Differential Privacy (LDP)**.
- **Line-Rate SDN Reactive Mitigation**: Closed-loop control plane integration. When an anomaly is detected, the controller dynamically installs high-priority OpenFlow rules (`OFPFC_ADD`, `action=DROP` or `action=QUARANTINE`) into Data Plane OpenFlow switches (OVS) within milliseconds.
- **Zero Data Leakage**: Standard scaling and adaptive anomaly thresholding ($\tau$) are calculated strictly on normal baseline distributions.

---

## 🏗️ System Architecture

```
                    +------------------------------------+
                    |  Federated Aggregation Server      |
                    |  - FedAvg / FedProx Aggregator     |
                    |  - Differential Privacy LDP        |
                    +-----------------+------------------+
                                      | Global Weights W^(t)
          +---------------------------+---------------------------+
          |                           |                           |
+---------v-----------+     +---------v-----------+     +---------v-----------+
| SDN Domain 1 (LAN)  |     | SDN Domain 2 (DC)   |     | SDN Domain 3 (IoT)  |
| - Ryu/ONOS Sidecar  |     | - Ryu/ONOS Sidecar  |     | - Ryu/ONOS Sidecar  |
| - Local Beta-VAE    |     | - Local Beta-VAE    |     | - Local Beta-VAE    |
| - Feature Extractor |     | - Feature Extractor |     | - Feature Extractor |
+---------+-----------+     +---------+-----------+     +---------+-----------+
          | Telemetry                 | Telemetry                 | Telemetry
          | / FlowMod                 | / FlowMod                 | / FlowMod
+---------v-----------+     +---------v-----------+     +---------v-----------+
| OpenFlow Switch s1  |     | OpenFlow Switch s2  |     | OpenFlow Switch s3  |
| (OVS Data Plane)    |     | (OVS Data Plane)    |     | (OVS Data Plane)    |
+---------------------+     +---------------------+     +---------------------+
```

---

## 📁 Repository Structure

```
├── config.py                 # System hyperparameters (FL rounds, DP noise, SDN timeouts)
├── backend/
│   ├── main.py               # FastAPI server, REST endpoints, WebSocket stream, TTL reaper
│   ├── engine.py             # 4-tier defense engine, checkpointing, rule DB hydration
│   ├── database.py           # Thread-safe SQLite WAL store, migrations & retention pruning
│   ├── auth.py               # PBKDF2-HMAC-SHA256 auth, HMAC Bearer tokens, RBAC
│   └── schemas.py            # Pydantic v2 request/response schemas
├── data/
│   ├── generator.py          # Synthetic InSDN/CIC-IDS flow generator (Benign, Known, Zero-Day)
│   ├── loader.py             # CIC-IDS2017 / InSDN CSV dataset loader
│   ├── preprocessor.py       # Privacy-preserving federated Z-score normalization
│   └── dataset.py            # PyTorch Dataset wrapper
├── models/
│   ├── autoencoder.py        # Deep Beta-VAE with reparameterization trick
│   └── loss.py               # Reconstruction MSE + Beta-weighted KL-Divergence ELBO
├── federated/
│   ├── client.py             # SDN Local Client with FedProx proximal regularization
│   ├── server.py             # Central Federated Aggregator (broadcast + DP accounting)
│   └── secure_agg.py         # L2 clipping & Gaussian DP (BatchNorm buffers preserved)
├── sdn/
│   ├── switch.py             # OpenFlow 1.3 vSwitch (OVS model, flow table & TTL expiration)
│   ├── entropy.py            # Tier-2 Shannon port entropy triage analyzer
│   ├── mitigation.py         # Reactive mitigation policy generator (DROP / QUARANTINE)
│   └── controller.py         # Distributed SDN Controller (Ryu / ONOS abstraction)
├── evaluation/
│   ├── metrics.py            # Comprehensive evaluation (Zero-day recall, ROC-AUC, FPR)
│   ├── ablation.py           # Benchmark: FedProx+LDP vs FedProx vs FedAvg vs Isolation Forest
│   └── visualize.py          # Publication-ready plots (Convergence, ROC, Distributions)
├── tests/
│   ├── test_pipeline.py      # Core ML, FL, DP, CSV loader, and SDN unit tests
│   └── test_backend_api.py   # FastAPI REST, WebSocket, RBAC, checkpoint & TTL tests
├── web/
│   ├── index.html            # Live SOC dashboard (WebSocket + Bearer auth + fallback)
│   └── app.py                # Legacy zero-dependency stdlib HTTP server fallback
├── output/                   # Generated charts, metrics JSON, model checkpoint, SQLite DB
├── Dockerfile                # Containerized deployment spec
├── .github/workflows/ci.yml  # Automated test suite CI workflow
├── .env.example              # Backend environment configuration template
└── run_simulation.py         # End-to-end execution script
```

---

## 🚀 Getting Started

### 1. Requirements
Ensure Python 3.9+ with PyTorch, Scikit-Learn, NumPy, and Matplotlib:
```bash
pip install torch numpy scikit-learn matplotlib joblib
```

### 2. Run Tests
```bash
python -m unittest discover tests
```

### 3. Run the Full Simulation & Ablation Benchmark
```bash
python run_simulation.py
python -m evaluation.ablation
```

The script will:
1. Generate multi-domain non-IID benign network flows, known attack flows, and novel zero-day attacks.
2. Partition data across 3 simulated SDN domains.
3. Perform 10 rounds of Federated Learning with FedProx.
4. Compute the adaptive anomaly threshold $\tau$.
5. Evaluate zero-day detection rate, ROC-AUC, and false positive rate.
6. Ingest live flow telemetry into SDN controllers and verify reactive `DROP` rule installation on OpenFlow switches.
7. Export metrics to `output/simulation_results.json` and generate publication charts in `output/`.

---

## 📊 Evaluation & Figures Generated

The framework evaluates detection performance across benign traffic, known signatures, and novel unobserved zero-day exploits:

| Metric | Measured Result | Significance |
| :--- | :--- | :--- |
| **ROC-AUC Score** | **98.46%** | High separability between legitimate traffic and attacks |
| **Known Attack Detection Rate** | **100.00%** | Full signature-based attack interception |
| **Zero-Day Exploit Detection Rate** | **79.20%** | Unseen novel attacks detected without prior training |
| **Overall Precision** | **94.22%** | High accuracy with low false alarm rate |
| **Control-Plane Defense Latency** | **0.45 ms** | Sub-millisecond reactive OpenFlow rule deployment |
| **Data Plane Policy Enforcement** | **100% Verified** | OVS line-rate flow table `DROP` enforcement |

<p align="center">
  <img src="output/roc_curve.png" width="48%" alt="ROC Curve" />
  <img src="output/anomaly_score_distribution.png" width="48%" alt="Score Distribution" />
</p>
<p align="center">
  <img src="output/fl_convergence.png" width="48%" alt="FL Convergence" />
  <img src="output/confusion_matrix.png" width="48%" alt="Confusion Matrix" />
</p>

---

## 📄 Citation & Research Framework

If using this code or architecture for research papers, cite this framework as:
```bibtex
@article{federated_zeroday_sdn_2026,
  title={Zero-day Exploit Detection in Network Traffic via Federated Learning for Distributed Intrusion Detection in Software-Defined Networking Environments},
  author={Research Team},
  year={2026}
}
```
