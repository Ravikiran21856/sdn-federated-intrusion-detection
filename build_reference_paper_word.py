import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_reference_paper():
    doc = docx.Document()
    
    # Page setup - A4, IEEE standard margins (0.75 top/bottom, 0.63 left/right)
    sec1 = doc.sections[0]
    sec1.page_width = Inches(8.27)
    sec1.page_height = Inches(11.69)
    sec1.top_margin = Inches(0.75)
    sec1.bottom_margin = Inches(0.75)
    sec1.left_margin = Inches(0.63)
    sec1.right_margin = Inches(0.63)
    
    # Helper to style a run
    def set_run(run, font_name="Times New Roman", size_pt=10, bold=False, italic=False, color_rgb=(0,0,0)):
        run.font.name = font_name
        run.font.size = Pt(size_pt)
        run.bold = bold
        run.italic = italic
        run.font.color.rgb = RGBColor(*color_rgb)

    # Helper for IEEE Table borders (clean booktabs)
    def style_ieee_table(table):
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        tblPr = table._tbl.tblPr
        tblBorders = parse_xml(r'''
            <w:tblBorders xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
                <w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>
                <w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>
                <w:insideH w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
                <w:left w:val="none"/>
                <w:right w:val="none"/>
                <w:insideV w:val="none"/>
            </w:tblBorders>
        ''')
        tblPr.append(tblBorders)

    # -------------------------------------------------------------
    # 1-COLUMN TITLE & AUTHORS & ABSTRACT
    # -------------------------------------------------------------
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(12)
    p_title.paragraph_format.line_spacing = 1.15
    r_title = p_title.add_run("Federated Learning for Malicious URL and Phishing Domain Detection with Collaborative Threat Intelligence Sharing on Windows Enterprise Endpoints")
    set_run(r_title, font_name="Times New Roman", size_pt=19, bold=True)

    # Authors Table (2 Columns, borderless)
    tbl_auth = doc.add_table(rows=1, cols=2)
    tbl_auth.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl_auth.autofit = False
    
    col_w = Inches(3.45)
    tbl_auth.columns[0].width = col_w
    tbl_auth.columns[1].width = col_w
    
    cell_guide = tbl_auth.cell(0, 0)
    cell_guide.width = col_w
    p_g = cell_guide.paragraphs[0]
    p_g.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_g.paragraph_format.line_spacing = 1.1
    p_g.paragraph_format.space_after = Pt(0)
    
    rg1 = p_g.add_run("Mr. Narendra Bavisetti (Project Guide)\n")
    set_run(rg1, size_pt=9.5, bold=True)
    rg2 = p_g.add_run("Head of the Department, Associate Professor\nComputer Science and Engineering – Cyber Security\nRamachandra College of Engineering (Autonomous), Eluru, India\n")
    set_run(rg2, size_pt=9, italic=True)
    rg3 = p_g.add_run("hod-cse-iot@rcee.ac.in")
    set_run(rg3, size_pt=9, italic=False)

    cell_stud = tbl_auth.cell(0, 1)
    cell_stud.width = col_w
    p_s = cell_stud.paragraphs[0]
    p_s.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_s.paragraph_format.line_spacing = 1.1
    p_s.paragraph_format.space_after = Pt(0)
    
    rs1 = p_s.add_run("P. Pavani\n")
    set_run(rs1, size_pt=9.5, bold=True)
    rs2 = p_s.add_run("Roll No. 23ME1A4645\nComputer Science and Engineering – Cyber Security\nRamachandra College of Engineering (Autonomous), Eluru, India\n")
    set_run(rs2, size_pt=9, italic=True)
    rs3 = p_s.add_run("pavanipallanti5@gmail.com")
    set_run(rs3, size_pt=9, italic=False)

    # Space after authors
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(8)
    p_sp.paragraph_format.space_after = Pt(0)

    # Abstract
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_abs.paragraph_format.line_spacing = 1.05
    p_abs.paragraph_format.space_after = Pt(4)
    r_abs_lbl = p_abs.add_run("Abstract—")
    set_run(r_abs_lbl, size_pt=9, bold=True, italic=True)
    r_abs_txt = p_abs.add_run("Phishing URLs are still some of the easiest vulnerabilities through which an organisation can be breached, however the machine learning classifiers that could prevent such breaches usually require browsing data to be gathered centrally, which often is not possible. In this paper, a federated classifier approach is developed and evaluated. Three Windows enterprise clients hold their own URLs, train based on 28 lexical and host features, and provide only the parameters of the model to the server, where these are combined with Federated Averaging (FedAvg) algorithm. Random Forest classifier, FedAvg-based logistic regression and ensemble “federated forest” classifier are compared against centralised and local-only baseline algorithms on a 5,909 URL synthetic dataset, using 5 random seeds, for both IID and highly non-IID client datasets. “Federated forest” achieves 97.57 % F1 score compared to 98.06 % for the centralised one, while local-only training on unbalanced clients results in 84.25 %. Convergence, client scalability, update noise and communication overhead are analysed, along with a brief overview of the working prototype: FastAPI API, SQLite database, SOC-style UI and user-triggered Windows endpoint agent. Since the dataset used is synthetic, the exact figures do not necessarily reflect practical accuracy.")
    set_run(r_abs_txt, size_pt=9, bold=True)

    # Index Terms
    p_idx = doc.add_paragraph()
    p_idx.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_idx.paragraph_format.line_spacing = 1.05
    p_idx.paragraph_format.space_after = Pt(12)
    r_idx_lbl = p_idx.add_run("Index Terms—")
    set_run(r_idx_lbl, size_pt=9, bold=True, italic=True)
    r_idx_txt = p_idx.add_run("federated learning, phishing detection, malicious URL, FedAvg, threat intelligence sharing, endpoint protection, privacy-preserving machine learning.")
    set_run(r_idx_txt, size_pt=9, italic=True)

    # -------------------------------------------------------------
    # 2-COLUMN SECTION FOR BODY TEXT
    # -------------------------------------------------------------
    sec2 = doc.add_section(WD_SECTION.CONTINUOUS)
    sec2.top_margin = Inches(0.75)
    sec2.bottom_margin = Inches(0.75)
    sec2.left_margin = Inches(0.63)
    sec2.right_margin = Inches(0.63)
    
    # XML element for 2 columns
    cols = parse_xml(r'<w:cols xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" w:num="2" w:space="720"/>')
    sec2._sectPr.append(cols)

    def add_h1(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        set_run(r, size_pt=10, bold=True)
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        set_run(r, size_pt=10, italic=True)
        return p

    def add_body(text, indent=True):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        if indent:
            p.paragraph_format.first_line_indent = Inches(0.18)
        r = p.add_run(text)
        set_run(r, size_pt=10)
        return p

    def add_bullet(num_str, text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.05
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.left_indent = Inches(0.2)
        p.paragraph_format.first_line_indent = Inches(-0.2)
        r_num = p.add_run(num_str + " ")
        set_run(r_num, size_pt=10)
        r_txt = p.add_run(text)
        set_run(r_txt, size_pt=10)
        return p

    def add_figure(img_path, caption_text, width=Inches(3.35)):
        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(6)
            p_img.paragraph_format.space_after = Pt(2)
            p_img.paragraph_format.keep_with_next = True
            p_img.add_run().add_picture(img_path, width=width)
            
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p_cap.paragraph_format.space_before = Pt(2)
            p_cap.paragraph_format.space_after = Pt(6)
            r_cap = p_cap.add_run(caption_text)
            set_run(r_cap, size_pt=8, italic=False)

    def add_equation(eq_text, eq_num):
        tbl = doc.add_table(rows=1, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        tbl.columns[0].width = Inches(2.9)
        tbl.columns[1].width = Inches(0.45)
        
        c0 = tbl.cell(0, 0)
        c1 = tbl.cell(0, 1)
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p0.paragraph_format.space_before = Pt(3)
        p0.paragraph_format.space_after = Pt(3)
        r0 = p0.add_run(eq_text)
        set_run(r0, font_name="Times New Roman", size_pt=9.5, italic=True)
        
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.space_before = Pt(3)
        p1.paragraph_format.space_after = Pt(3)
        r1 = p1.add_run(eq_num)
        set_run(r1, font_name="Times New Roman", size_pt=9.5)

    # -------------------------------------------------------------
    # I. INTRODUCTION
    # -------------------------------------------------------------
    add_h1("I. INTRODUCTION")
    add_body("One single click on the hyperlink from an e-mail or a chat message is enough to carry out an attack. The employee clicks on the link, goes to the convincing login page, and one more credential is stolen. For years, the Anti-Phishing Working Group has been monitoring this type of threat and continuously reports it as a serious and ongoing threat [1]. Windows enterprise endpoints are particularly vulnerable targets, as employees click on links from emails, messages, and websites throughout the day. Consequently, URL filtering is a basic component of endpoint security.")
    add_body("Traditional filtering is based on blacklisting. It works well with sites that have been flagged before, but there are new domain names registered by attackers every hour. Machine learning classifiers are designed to plug this hole by making an analysis of URL based on its structure only and have been researched for more than a decade now [2], [3]. Their performance depends on the diversity of the training data that must represent the attack scenario. However, no organization sees the complete picture. This problem can be easily solved by collecting URL logs from multiple organizations, but there is a catch - browser logs expose employee behavior, internal hosts, business partners and many other sensitive information.")
    add_body("Federated learning (FL) provides a new avenue. Every entity learns from its own data, contributing only model parameters, which the server averages to create a shared model [4]–[6]. In terms of security research, this implies that the knowledge gained from a particular attack by organisation A can be used by organisations B and C without sharing logs with the former one. The present paper is devoted to implementing this concept from start to finish, from feature generation and federated learning to building threat intelligence and a Windows endpoint client. The main contributions of our research include:")
    
    add_bullet("1.", "An operational system combining local URL preprocessing, FedAvg averaging, random forest classifier, SQLite threat base and SOC-style interface, as well as client-side application for Windows users.")
    add_bullet("2.", "A reproducible collection of 28 lexical and host features, together with a three-level decision based on the predicted probability (Benign, Suspicious, Malicious).")
    add_bullet("3.", "The performance of centralised, only local, FedAvg, FedProx and federated-forest learning approaches with IID and non-IID client splitting for five different seeds.")
    add_bullet("4.", "Convergence, number of clients, noise in updates and communication costs, including the obvious need for more than 20 rounds for FedAvg trained on a linear model to match its centralised equivalent.")
    
    add_body("The remainder of this paper is organised as follows. Related work is reviewed in Section II, the system is described in Section III, the experimental setup in Section IV, the results in Section V, the limitations in Section VI and conclusion in Section VII.")

    # -------------------------------------------------------------
    # II. RELATED WORK
    # -------------------------------------------------------------
    add_h1("II. RELATED WORK")
    add_h2("A. Malicious URL detection using learning methods")
    add_body("The first learning-based approaches went beyond blocklists and classified malicious URLs based on the characteristics of URLs themselves. Ma et al. used a combination of lexical and host-based features for classification using online learning [2]. Blum et al. proved that pure lexical features can be classified instantly without even retrieving the associated page [7]. Verma and Dyer examined character-level statistics robust to URL manipulations [8]. Sahingoz et al. achieved more than 98 % accuracy using natural language features and Random Forest on their own dataset [9], while URLNet learned character and word representations directly from the URL string [10]. Sahoo et al. reviewed the existing features, settings, and open questions [3]. Public datasets like PhiUSIIL can be used for benchmarking [11]. In all these studies, the data available during training is centralized.")

    add_h2("B. Federated learning and non-IID data")
    add_body("FedAvg uses iterations of local gradient descent and model averaging for reducing the number of communications compared to synchronous SGD [4]. The problem with statistical heterogeneity is well known: when the clients' data have different distributions, their optima move away from each other and the model loses its quality [12]. FedProx uses the proximal term for staying closer to the global optimum [13].")

    add_h2("C. Privacy of Federated Updates")
    add_body("Local storage of the data does not imply privacy since the gradients can leak the samples used for training [14]. Secure aggregation provides confidentiality to individual updates at the server side [15], while differential privacy constrains what an update can say about a single sample [16]. We regard both techniques as complementary and measure only the cost of clipping and adding Gaussian noise (Section V-G).")

    add_h2("D. Research Gap")
    add_body("Table I summarizes the representative work. The centralized URL phishing classifiers are accurate, however they require the pooled data, while the general Federated Learning algorithms are not designed specifically for URL phishing nor for the endpoints. What is lacking, on the other hand, is a concrete, properly evaluated example of using cheap features, skewed label distributions and measuring privacy, communication and decision policy together.")

    # Table I
    p_t1_cap = doc.add_paragraph()
    p_t1_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t1_cap.paragraph_format.space_before = Pt(8)
    p_t1_cap.paragraph_format.space_after = Pt(1)
    r_t1_1 = p_t1_cap.add_run("TABLE I\nSUMMARY OF REPRESENTATIVE LITERATURE")
    set_run(r_t1_1, size_pt=8, bold=True)
    
    t1_data = [
        ["Ref.", "Approach", "Limitation for this work"],
        ["[2]", "Online learning, lexical + host features", "Host look-ups; central data"],
        ["[7]", "Online learning, lexical only", "Central data; no federation"],
        ["[9]", "Random Forest, NLP features", "Own corpus; central data"],
        ["[10]", "CNN on characters and words", "Heavy model; central data"],
        ["[4]", "FedAvg (images, text)", "Not security specific"],
        ["[13]", "FedProx", "Not URL specific"],
        ["[15], [16]", "Secure aggregation; DP", "Cost not studied for URLs"],
        ["This work", "FedAvg, FedProx, forest ensemble; 28 features", "Synthetic corpus (Section VI)"]
    ]
    t1 = doc.add_table(rows=len(t1_data), cols=3)
    style_ieee_table(t1)
    col_w_t1 = [Inches(0.65), Inches(1.5), Inches(1.25)]
    for r_idx, row in enumerate(t1.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.width = col_w_t1[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx > 0 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(t1_data[r_idx][c_idx])
            set_run(r, size_pt=7.5, bold=(r_idx==0))

    # -------------------------------------------------------------
    # III. PROPOSED SYSTEM
    # -------------------------------------------------------------
    add_h1("III. PROPOSED SYSTEM")
    add_h2("A. Threat model")
    add_body("K organisations (clients) use Windows-based endpoints and maintain the privacy of their URL logs and labels. There is a coordinating central server for training that is trusted to follow the protocol but can peek at its inputs. Clients are trusted and hence poisoning and Byzantine adversaries are out of scope. The adversary we are targeting is an external attacker running phishing or malware URLs that endpoint users might interact with.")

    add_h2("B. Architecture")
    add_body("Fig. 1 depicts the architecture. Each client performs feature extraction and local training while passing just the parameters to the server that averages these and trains the global model. The backend implemented using FastAPI runs the Random Forest detector and stores each scan in the SQLite database to feed the dashboard. The agent on the Windows-based endpoint also communicates with the same backend and scans just the URLs submitted by the user.")

    add_figure("docs/reference_paper_images/page_2_1_X11.png", "Fig. 1. System architecture. Raw URLs never leave a client; the server receives parameters only.")

    add_h2("C. URL pre-processing and features")
    add_body("The URLs undergo validation and normalization (a missing scheme is assumed to be https) followed by mapping into 28 numeric features listed in Table II. These are easy to compute on the endpoint and do not require any network look-ups. Count features are used directly in trees and standardized for the linear model.")

    # Table II
    p_t2_cap = doc.add_paragraph()
    p_t2_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t2_cap.paragraph_format.space_before = Pt(8)
    p_t2_cap.paragraph_format.space_after = Pt(1)
    r_t2_1 = p_t2_cap.add_run("TABLE II\nURL FEATURES USED BY THE DETECTOR (28)")
    set_run(r_t2_1, size_pt=8, bold=True)
    
    t2_data = [
        ["Group", "Features"],
        ["Length", "URL, host, path and query length; domain length; longest label"],
        ["Counts", "dots, hyphens (URL, host), underscores, digits, path segments, special characters, hex-encoded characters"],
        ["Host / domain", "sub-domain count, IP host, non-standard port, TLD length, digit ratio, host entropy"],
        ["Flags", "HTTPS, ‘@’ in authority, punycode, URL shortener, double slash, suspicious TLD"],
        ["Lexical cues", "credential keywords, brand name used outside its own domain"]
    ]
    t2 = doc.add_table(rows=len(t2_data), cols=2)
    style_ieee_table(t2)
    col_w_t2 = [Inches(0.9), Inches(2.45)]
    for r_idx, row in enumerate(t2.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.width = col_w_t2[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(t2_data[r_idx][c_idx])
            set_run(r, size_pt=7.5, bold=(r_idx==0 or c_idx==0))

    add_h2("D. Models")
    add_body("The deployed classifier is a Random Forest [17] with 200 trees (depth is capped at 18 levels; class-balanced weight distribution) using scikit-learn [18]. Weight averaging makes sense only for weighted models, therefore the federated global model is a logistic regression (LR) with 29 parameters (weights: 28 and one bias). For the client with nk examples, the objective is the mean binary cross-entropy:")

    add_equation("F_k(w) = -(1/n_k) ∑_i [ y_i log p_i + (1 - y_i) log(1 - p_i) ]", "(1)")

    add_body("with p_i = σ(w^T x_i + b). Averaging trees does not make sense, therefore, the second federated option is the forest with 60 trees trained locally on each client and aggregated on the server by averaging predictions (providing a soft voting “federated forest”).")

    add_h2("E. Federated protocol")
    add_body("It seeks to minimise the sample-weighted sum of client objectives, min_w ∑_k (n_k/N) F_k(w). For every round t, the clients begin with the global weights w^t, execute E local epochs of mini-batch SGD, and send their weights to the server which calculates:")

    add_equation("w^{t+1} = ∑_k (n_k/N) w_k^{t+1}", "(2)")

    add_body("Fig. 2 highlights one round. For the FedProx algorithm, the local step includes the proximal gradient μ(w - w^t). For analysing privacy and utility trade-offs, the update Δ_k by a client can be clipped to an L2-norm of C and then perturb with Gaussian noise:")

    add_equation("Δ̃_k = Δ_k · min(1, C/||Δ_k||_2) + N(0, σ² C² I)", "(3)")

    add_figure("docs/reference_paper_images/page_3_2_X15.png", "Fig. 2. One federated round: local training, upload of parameters only, FedAvg aggregation and evaluation, repeated for T rounds.")

    add_h2("F. Feature scaling in federated manner")
    add_body("Feature standardization typically requires globally computed statistics. While instead of aggregating data, each client reports just its number of samples n_k, and per-feature sums s_k and sums of squares q_k; the server calculates μ = ∑ s_k / N and σ² = ∑ q_k / N - μ², and returns them to scale the data locally.")

    add_h2("G. Decision policy using three tiers")
    add_body("The output from the detector is p = Pr(phishing | URL) (see Fig. 3). Instead of just yes/no decision, the verdict is divided into three tiers: p < 0.3 Benign (approve and monitor); 0.3 ≤ p < 0.7 Suspicious (notify user and record); and p ≥ 0.7 Malicious (alarm; blocking is optional). It is appropriate to have a conservative policy for the first run, since false positive disrupts user’s working routine. In the prototype, the dashboard displays the output probability along with risk level and decision indicators, and the endpoint agent provides only recommendations; the tier evaluation in Section V-E examines this decision policy for the output of the model.")

    add_figure("docs/reference_paper_images/page_3_3_X16.png", "Fig. 3. Per-URL detection pipeline: validation, feature extraction, classification and tiered verdict.")

    add_h2("H. Prototype implementation")
    add_body("The program is implemented in Python language. Endpoints are available through FastAPI for prediction, features extraction, threats, federated learning, reports and endpoint registration. SQLite database holds the scans, threats, domain indicators, training rounds and activities of the endpoint, thus making threat storage capable of working offline. The web dashboard consists of the following pages: detection, federated learning, threat intelligence, endpoint monitoring, model analysis, reports and static indicator analysis. The Windows agent (Tkinter GUI, plus a console version) connects to the back-end, sends a heartbeat and uploads user-selected URLs. Grayscale screenshots of two dashboard pages are presented in Fig. 11.")

    # -------------------------------------------------------------
    # IV. EXPERIMENTAL SETUP
    # -------------------------------------------------------------
    add_h1("IV. EXPERIMENTAL SETUP")
    add_h2("A. Dataset")
    add_body("As no such labeled data was readily available, we generated synthetic URLs using a rule-based generation system which simulates actual websites, brand login pages, shorteners, and phishing URL properties such as look-alike brand sub-domains, hyphens, IP hosts, “@” tricks, punycode, random domains, and clean looking cases. After filtering out duplicates, there are 5,909 URLs (51.5 % phishing). A fresh seed leads to a fresh stratified 80/20 train/test split, providing approximately 4,727 training and 1,182 test URLs for each method. Because the data is synthetic, the specific numbers have little meaning with respect to traffic. What is interesting is the relative performance of training regimes. The UCI phishing-websites data set [19], and PhiUSIIL [11] data set are obvious choices for the next test (Section VI).")

    add_h2("B. Partitioning of clients")
    add_body("The training URLs are distributed between K = 3 virtual clients in two manners. In the case of IID, they are shuffled and evenly distributed. For non-IID, classes are distributed on clients with the proportions that follow the Dirichlet distribution with parameter α = 0.5. It creates the label imbalance for both volume and labels (Fig. 4). Label imbalance in the Dirichlet manner is one of the most used techniques to create heterogeneity [20], and there are more practical suites such as LEAF [21].")

    add_figure("docs/reference_paper_images/page_3_4_X17.png", "Fig. 4. Composition of the training set per client (seed 0). The left bar – IID; the right bar – non-IID (Dirichlet α = 0.5). Percentages are for phishing.")

    add_h2("C. Baselines and settings")
    add_body("We benchmark (i) centralized LR, RBF-SVM, Random Forest, and a 32-node MLP trained using the concatenated raw dataset, an upper bound that does not consider privacy constraints; (ii) local-only LR on a single client’s dataset, averaged over clients; (iii) FedAvg-LR; (iv) FedProx-LR with μ = 0.05; and (v) federated forest. The federated methods use our project’s own NumPy client and server implementations. Settings are listed in Table III. Each result is reported as the mean ± std over five random seeds. The metrics are accuracy, precision, recall, F1, and ROC-AUC with phishing being the positive class. Precision takes into account false alarms, while recall is concerned with missing attacks.")

    # Table III
    p_t3_cap = doc.add_paragraph()
    p_t3_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t3_cap.paragraph_format.space_before = Pt(8)
    p_t3_cap.paragraph_format.space_after = Pt(1)
    r_t3_1 = p_t3_cap.add_run("TABLE III\nSIMULATION PARAMETERS")
    set_run(r_t3_1, size_pt=8, bold=True)
    
    t3_data = [
        ["Parameter", "Value"],
        ["Clients K", "3 (3, 5, 10, 20 in sweep)"],
        ["Rounds T / local epochs E", "20 / 3"],
        ["Mini-batch / learning rate", "64 / 0.1 (L2 = 1e-4)"],
        ["Participation", "100 % each round"],
        ["Aggregation", "Sample-weighted FedAvg"],
        ["Non-IID", "Dirichlet α = 0.5"],
        ["Forest (central / local)", "200 trees / 60 trees per client"],
        ["Train / test URLs", "≈4,727 / 1,182"],
        ["Seeds", "5"]
    ]
    t3 = doc.add_table(rows=len(t3_data), cols=2)
    style_ieee_table(t3)
    col_w_t3 = [Inches(1.5), Inches(1.85)]
    for r_idx, row in enumerate(t3.rows):
        for c_idx, cell in enumerate(row.cells):
            cell.width = col_w_t3[c_idx]
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(t3_data[r_idx][c_idx])
            set_run(r, size_pt=7.5, bold=(r_idx==0))

    # -------------------------------------------------------------
    # V. RESULTS AND DISCUSSION
    # -------------------------------------------------------------
    add_h1("V. RESULTS AND DISCUSSION")
    add_h2("A. Performance in general")
    add_body("Table IV provides the comparison. In the non-IID partitioning case, the federated forest achieves an accuracy/F1 of 97.51 %/97.57 %, within 0.5 points of the centralised forest (97.99 %/98.06 %) without any URL leaving a client. The strictly averaged parameters approach, FedAvg-LR, obtains an accuracy/F1 of 94.89 %/95.11 % in 20 rounds, which is 1.2 points behind centralised LR (96.06 %); Section V-C makes it clear that this performance difference is due to rounds, rather than to the federation process. FedProx did not outperform FedAvg in this case (94.68 % vs 95.11 % F1). Local learning is obviously inferior for skewed clients: 84.25 ± 7.41 % F1.")

    # Table IV (Full Width or compact)
    p_t4_cap = doc.add_paragraph()
    p_t4_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t4_cap.paragraph_format.space_before = Pt(8)
    p_t4_cap.paragraph_format.space_after = Pt(1)
    r_t4_1 = p_t4_cap.add_run("TABLE IV\nHELD-OUT TEST PERFORMANCE (%, MEAN ± STD OVER 5 SEEDS)")
    set_run(r_t4_1, size_pt=7.5, bold=True)
    
    t4_data = [
        ["Model", "Data", "IID Acc.", "IID F1", "Non-IID Acc.", "Non-IID Prec.", "Non-IID Rec.", "Non-IID F1", "Non-IID AUC"],
        ["Centralized LR", "Pooled", "96.06±0.16", "96.25±0.16", "96.06±0.16", "94.30±0.50", "98.29±0.65", "96.25±0.16", "99.38"],
        ["Centralized SVM", "Pooled", "98.09±0.25", "98.18±0.24", "98.09±0.25", "96.60±0.54", "99.80±0.24", "98.18±0.24", "99.57"],
        ["Centralized RF", "Pooled", "97.99±0.24", "98.06±0.22", "97.99±0.24", "97.17±0.53", "98.98±0.32", "98.06±0.22", "99.83"],
        ["Centralized MLP", "Pooled", "98.16±0.26", "98.24±0.25", "98.16±0.26", "96.58±0.48", "99.97±0.07", "98.24±0.25", "99.85"],
        ["Local-only LR", "None", "95.36±0.19", "95.56±0.20", "87.85±4.18", "95.45±1.28", "81.32±8.44", "84.25±7.41", "97.16"],
        ["FedAvg-LR (T=20)", "Updates", "93.57±0.77", "93.72±0.82", "94.89±0.38", "93.78±0.38", "96.49±1.02", "95.11±0.39", "99.18"],
        ["FedProx-LR (μ=0.05)", "Updates", "–", "–", "94.47±0.51", "93.79±0.45", "95.60±1.29", "94.68±0.53", "99.17"],
        ["Federated forest", "Updates", "97.87±0.34", "97.97±0.32", "97.51±0.38", "98.05±0.45", "97.11±0.74", "97.57±0.37", "99.69"]
    ]
    t4 = doc.add_table(rows=len(t4_data), cols=9)
    style_ieee_table(t4)
    for r_idx, row in enumerate(t4.rows):
        for c_idx, cell in enumerate(row.cells):
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(t4_data[r_idx][c_idx])
            set_run(r, size_pt=6.5, bold=(r_idx==0))

    add_h2("B. Convergence")
    add_body("In Fig. 5 we plot F1 against rounds. In the first five rounds, FedAvg-LR shoots up rapidly and gradually goes up; by round 20, it is still going up, which already indicates that 20 rounds are too few to train an SGD-trained linear model. FedProx-LR has a similar convergence pattern. Interestingly, the non-IID experiments finish a little bit higher than the IID experiments at T = 20 (95.11 % vs 93.72 % F1). We didn’t find out why; maybe unbalanced clients simply take larger steps initially, and the difference is less than 0.3 by T = 100 (Fig. 6).")

    add_figure("docs/reference_paper_images/page_4_5_X20.png", "Fig. 5. Convergence of FedAvg-LR and FedProx-LR on rounds of communication (mean ± std, five seeds). The dotted line is the centralized LR.")

    add_h2("C. How many rounds are necessary?")
    add_body("To examine the undertraining hypothesis, we repeated our experiments using FedAvg-LR with more rounds (Fig. 6). While F1 accuracy increases from 95.11 % to 95.97 % when T is increased from 20 to 100 and then to 96.23 % when T is 200 in the non-IID setup (95.88 % IID), it equals that of centralised LR (96.25 %). This means that the cost of federated learning in terms of computation is negligible for convex models and only communication takes some time.")

    add_figure("docs/reference_paper_images/page_4_6_X21.png", "Fig. 6. FedAvg-LR F1 against the number of rounds T (mean over five seeds). The dotted line is centralised LR.")

    add_h2("D. Why collaboration is useful")
    add_body("The value of federation comes into play in isolated training. The imbalanced distribution means that a client with a 2 % phishing rate learns an imbalanced detector (Table V): client 1 scores 84.9 % on the balanced dataset, while federated learning scores 95.5 %. Clients 2 and 3, who have almost the same class distribution as the test set, perform as good or better than the federated learning in this seed, so the gain is for the clients with rare data, precisely those that require the experience of other organizations. Under IID data, the local-only LR (95.56 % F1) achieves similar performance to 20 rounds of FedAvg-LR since each client already has sufficient data for this simple problem.")

    # Table V
    p_t5_cap = doc.add_paragraph()
    p_t5_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t5_cap.paragraph_format.space_before = Pt(6)
    p_t5_cap.paragraph_format.space_after = Pt(1)
    r_t5_1 = p_t5_cap.add_run("TABLE V\nLOCAL-ONLY VS. FEDERATED MODEL (NON-IID, SEED 0)")
    set_run(r_t5_1, size_pt=7.5, bold=True)
    
    t5_data = [
        ["Model", "n", "% phish", "Acc.", "F1"],
        ["Client 1 (local)", "1104", "2.0", "84.9", "82.8"],
        ["Client 2 (local)", "2339", "64.2", "96.2", "96.4"],
        ["Client 3 (local)", "1284", "71.0", "96.0", "96.3"],
        ["FedAvg-LR (global)", "4727", "–", "95.5", "95.7"]
    ]
    t5 = doc.add_table(rows=len(t5_data), cols=5)
    style_ieee_table(t5)
    for r_idx, row in enumerate(t5.rows):
        for c_idx, cell in enumerate(row.cells):
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(t5_data[r_idx][c_idx])
            set_run(r, size_pt=7.5, bold=(r_idx==0))

    add_h2("E. Error analysis and three-tier decisions")
    add_body("Fig. 7 presents ROC curves and Fig. 8 presents pooled confusion matrices at threshold of 0.5. Centralized forest makes 88 false positives and 31 false negatives out of 5,910 test URLs; FedAvg-LR makes 195 and 107, respectively. The majority of cases where models miss are cases when phishing websites were intentionally made to look clean, and where there are no lexical features that would help. Using 0.3/0.7 threshold (see Table VI), centralized forest provides an unequivocal decision for 97.6 % of cases; Benign tier contains only 0.22 % phishing and Malicious tier contains 98.2 %. 2.4 % of URLs are found in Suspicious tier, and about 56 % of them are phishing sites, which precisely means that they have to be inspected by humans. Less well-calibrated FedAvg-LR puts 11.6 % of URLs into Suspicious tier. Table VII provides examples of outputs of our deployed detector.")

    add_figure("docs/reference_paper_images/page_5_7_X24.png", "Fig. 7. ROC curves (zoomed to low false-positive rates), seed 0, non-IID.")
    add_figure("docs/reference_paper_images/page_5_8_X25.png", "Fig. 8. Confusion matrices summed over five seeds: (a) centralised forest, (b) FedAvg-LR (non-IID).")

    # Table VI
    p_t6_cap = doc.add_paragraph()
    p_t6_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t6_cap.paragraph_format.space_before = Pt(6)
    p_t6_cap.paragraph_format.space_after = Pt(1)
    r_t6_1 = p_t6_cap.add_run("TABLE VI\nTHREE-TIER POLICY ON TEST URLS (5 SEEDS POOLED)")
    set_run(r_t6_1, size_pt=7.5, bold=True)
    
    t6_data = [
        ["Model / tier", "% of URLs", "% truly phishing"],
        ["Forest · Benign", "46.6", "0.2"],
        ["Forest · Suspicious", "2.4", "56.3"],
        ["Forest · Malicious", "50.9", "98.2"],
        ["FedAvg-LR · Benign", "42.8", "0.1"],
        ["FedAvg-LR · Suspicious", "11.6", "58.7"],
        ["FedAvg-LR · Malicious", "45.5", "98.0"]
    ]
    t6 = doc.add_table(rows=len(t6_data), cols=3)
    style_ieee_table(t6)
    for r_idx, row in enumerate(t6.rows):
        for c_idx, cell in enumerate(row.cells):
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx == 0 else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(t6_data[r_idx][c_idx])
            set_run(r, size_pt=7.5, bold=(r_idx==0))

    # Table VII
    p_t7_cap = doc.add_paragraph()
    p_t7_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t7_cap.paragraph_format.space_before = Pt(6)
    p_t7_cap.paragraph_format.space_after = Pt(1)
    r_t7_1 = p_t7_cap.add_run("TABLE VII\nEXAMPLE DETECTOR OUTPUT (DEPLOYED RANDOM FOREST)")
    set_run(r_t7_1, size_pt=7.5, bold=True)
    
    t7_data = [
        ["URL", "p(phish)", "Verdict"],
        ["https://www.wikipedia.org/wiki/Federated_lea…", "0.005", "Benign"],
        ["https://accounts.google.com/signin", "0.043", "Benign"],
        ["http://192.168.44.12/signin/update?token=a81f", "1.000", "Malicious"],
        ["http://secure-paypal.verify-account.xyz/logi…", "0.820", "Malicious"],
        ["http://paypal.com@evil-host.top/confirm", "0.863", "Malicious"],
        ["https://docs.python.org/3/library/re.html", "0.000", "Benign"]
    ]
    t7 = doc.add_table(rows=len(t7_data), cols=3)
    style_ieee_table(t7)
    for r_idx, row in enumerate(t7.rows):
        for c_idx, cell in enumerate(row.cells):
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx != 1 else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(t7_data[r_idx][c_idx])
            set_run(r, size_pt=7.5, bold=(r_idx==0))

    add_h2("F. Importance of Features")
    add_body("Figure 9 depicts average feature importance with respect to impurity. The keyword count takes precedence (29.7 %), followed by host-digit ratio, suspicious TLD, brand abuse, and subdomain count. As the corpus was synthetically generated, the ranking could depend on how the generator was written and must be validated on a genuine dataset. HTTPS does not constitute a safety signal, as it is included in most URLs in the phishing set by design.")

    add_figure("docs/reference_paper_images/page_6_9_X28.png", "Fig. 9. Random Forest feature importance (mean over five seeds).")

    add_h2("G. Scaling clients and update noise")
    add_body("In Fig. 10(a), the number of non-IID clients is varied keeping the total dataset size and T = 20 fixed. F1 is 94.0 % for K = 3, 94.2 % for K = 5, 93.3 % for K = 10 and 92.6 % for K = 20, showing a gradual decline as the clients shrink and skew towards non-IID. (For each K, a different random partition is used, hence K = 3 differs slightly from Table IV.) Fig. 10(b) uses clipped updates (C = 1) with Gaussian noise added, which is the basic method behind differentially private training [22]: F1 stays close to the noiseless 95.1 % for σ ≤ 0.1, then goes down to 91.1 % for σ = 0.4 and 85.7 % for σ = 0.8. No privacy accountant is used here, making it a utility experiment.")

    add_figure("docs/reference_paper_images/page_6_10_X29.png", "Fig. 10. (a) F1 against the number of clients K (non-IID); (b) F1 against the update-noise multiplier σ with clip norm C = 1 (FedAvg-LR, mean ± std, five seeds).")

    add_figure("docs/reference_paper_images/page_6_11_X30.png", "Fig. 11. Grayscale captures of the prototype: (a) URL detection result with risk indicators; (b) federated learning dashboard after a completed run.")

    add_h2("H. Communication cost")
    add_body("Efficient communication is an important consideration in federated learning [23], so Table VIII summarizes how much communication each organization produces. Uploading all 4,727 training URLs as they are would take about 200 KB (on average 43.4 bytes per URL). In FedAvg-LR, each update contains 116 bytes, so the total amount for 20 rounds with three clients in both directions is 13.6 KB. Even increasing the number of clients to 20 gives us 91 KB only, which is less than the raw upload but with a small margin that would vanish with more rounds and bigger model; however, the advantage is privacy because no URL is uploaded. For federated forest, each client’s serialized forest takes up to 415 KB, which is more than the raw dataset, hence suitable only for an accuracy-oriented scenario and not a communication one.")

    # Table VIII
    p_t8_cap = doc.add_paragraph()
    p_t8_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t8_cap.paragraph_format.space_before = Pt(6)
    p_t8_cap.paragraph_format.space_after = Pt(1)
    r_t8_1 = p_t8_cap.add_run("TABLE VIII\nCOMMUNICATION COST")
    set_run(r_t8_1, size_pt=7.5, bold=True)
    
    t8_data = [
        ["Approach", "Transfers", "KB", "Raw URLs"],
        ["Centralised upload", "4,727 URLs × 43 B", "200", "Exposed"],
        ["FedAvg-LR, K = 3", "20 rounds × 3 × 2 × 116 B", "13.6", "Updates only"],
        ["FedAvg-LR, K = 20", "20 rounds × 20 × 2 × 116 B", "90.6", "Updates only"],
        ["Federated forest, K = 3", "3 forests, one upload", "1244", "Updates only"]
    ]
    t8 = doc.add_table(rows=len(t8_data), cols=4)
    style_ieee_table(t8)
    for r_idx, row in enumerate(t8.rows):
        for c_idx, cell in enumerate(row.cells):
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if c_idx < 2 else WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(t8_data[r_idx][c_idx])
            set_run(r, size_pt=7.5, bold=(r_idx==0))

    # -------------------------------------------------------------
    # VI. LIMITATIONS
    # -------------------------------------------------------------
    add_h1("VI. LIMITATIONS")
    add_bullet("•", "Synthetic data. The conclusions concern the relative behavior of the training algorithms, while absolute precision should be evaluated again on real data, e.g., PhiUSIIL [11].")
    add_bullet("•", "Simulation. All clients are simulated in one process; no delay, straggling, dropouts and authentication are taken into account. The Windows client is a showcase that only provides advice based on user-supplied URLs.")
    add_bullet("•", "Lexical features only. The features concerning domain age, WHOIS, DNS, certificates and page contents would be helpful against well-designed URLs.")
    add_bullet("•", "Threat model. Poisoning attacks, backdoors [24] and model inversion have not been considered. There is no privacy cost analysis in the noise experiment, while secure aggregation [15] and differential privacy [16] would be needed in practice.")
    add_bullet("•", "Limited study of heterogeneity. Only Dirichlet parameter α = 0.5 and the number of clients K ≤ 20 have been used, and the FedAvg algorithm is linear.")

    # -------------------------------------------------------------
    # VII. CONCLUSION AND FUTURE WORK
    # -------------------------------------------------------------
    add_h1("VII. CONCLUSION AND FUTURE WORK")
    add_body("A federated framework for phishing-URL detection has been developed and analyzed, with clients maintaining the URLs themselves and sharing only parameters. Federated forests showed performance close to that of centralized forests (97.57 % vs 98.06 % F1), FedAvg-LR matched the centralized LR counterpart once a certain number of training rounds was reached (96.23 % vs 96.25 % F1), and both outperformed the isolated learning on unbalanced clients (84.25 % F1). In addition, the same framework provides a threat store, dashboard, and endpoint agent. Honorable but not ignorable limitations include synthetic data, a single machine simulation, and the use of only lexical features. Future research directions include validation on real datasets, deployment on multiple machines using a framework like Flower [25], secure aggregation and differential privacy, integration in real browsers or proxies, reputation and WHOIS features, and defense against poisoning attacks.")

    # -------------------------------------------------------------
    # REFERENCES
    # -------------------------------------------------------------
    add_h1("REFERENCES")
    refs = [
        "[1] Anti-Phishing Working Group, “Phishing activity trends reports.” [Online]. Available: https://apwg.org/trendsreports/",
        "[2] J. Ma, L. K. Saul, S. Savage, and G. M. Voelker, “Beyond blacklists: Learning to detect malicious web sites from suspicious URLs,” in Proc. ACM SIGKDD, 2009, pp. 1245–1254.",
        "[3] D. Sahoo, C. Liu, and S. C. H. Hoi, “Malicious URL detection using machine learning: A survey,” arXiv:1701.07179, 2017.",
        "[4] B. McMahan, E. Moore, D. Ramage, S. Hampson, and B. A. y Arcas, “Communication-efficient learning of deep networks from decentralized data,” in Proc. AISTATS, 2017, pp. 1273–1282.",
        "[5] Q. Yang, Y. Liu, T. Chen, and Y. Tong, “Federated machine learning: Concept and applications,” ACM Trans. Intell. Syst. Technol., vol. 10, no. 2, pp. 12:1–12:19, 2019.",
        "[6] P. Kairouz et al., “Advances and open problems in federated learning,” Found. Trends Mach. Learn., vol. 14, no. 1–2, pp. 1–210, 2021.",
        "[7] A. Blum, B. Wardman, T. Solorio, and G. Warner, “Lexical feature based phishing URL detection using online learning,” in Proc. ACM AISec, 2010, pp. 54–60.",
        "[8] R. Verma and K. Dyer, “On the character of phishing URLs: Accurate and robust statistical learning classifiers,” in Proc. ACM CODASPY, 2015, pp. 111–122.",
        "[9] O. K. Sahingoz, E. Buber, O. Demir, and B. Diri, “Machine learning based phishing detection from URLs,” Expert Syst. Appl., vol. 117, pp. 345–357, 2019.",
        "[10] H. Le, Q. Pham, D. Sahoo, and S. C. H. Hoi, “URLNet: Learning a URL representation with deep learning for malicious URL detection,” arXiv:1802.03162, 2018.",
        "[11] A. Prasad and S. Chandra, “PhiUSIIL: A diverse security profile empowered phishing URL detection framework based on similarity index and incremental learning,” Comput. Security, vol. 136, Art. 103545, 2024.",
        "[12] Y. Zhao et al., “Federated learning with non-IID data,” arXiv:1806.00582, 2018.",
        "[13] T. Li, A. K. Sahu, M. Zaheer, M. Sanjabi, A. Talwalkar, and V. Smith, “Federated optimization in heterogeneous networks,” in Proc. MLSys, vol. 2, 2020, pp. 429–450.",
        "[14] L. Zhu, Z. Liu, and S. Han, “Deep leakage from gradients,” in Proc. NeurIPS, vol. 32, 2019.",
        "[15] K. Bonawitz et al., “Practical secure aggregation for privacy-preserving machine learning,” in Proc. ACM CCS, 2017, pp. 1175–1191.",
        "[16] M. Abadi et al., “Deep learning with differential privacy,” in Proc. ACM CCS, 2016, pp. 308–318.",
        "[17] L. Breiman, “Random forests,” Mach. Learn., vol. 45, no. 1, pp. 5–32, 2001.",
        "[18] F. Pedregosa et al., “Scikit-learn: Machine learning in Python,” J. Mach. Learn. Res., vol. 12, pp. 2825–2830, 2011.",
        "[19] R. M. Mohammad, F. Thabtah, and L. McCluskey, “Predicting phishing websites based on self-structuring neural network,” Neural Comput. Appl., vol. 25, no. 2, pp. 443–458, 2014.",
        "[20] T.-M. H. Hsu, H. Qi, and M. Brown, “Measuring the effects of non-identical data distribution for federated visual classification,” arXiv:1909.06335, 2019.",
        "[21] S. Caldas et al., “LEAF: A benchmark for federated settings,” arXiv:1812.01097, 2018.",
        "[22] C. Dwork and A. Roth, “The algorithmic foundations of differential privacy,” Found. Trends Theor. Comput. Sci., vol. 9, no. 3–4, pp. 211–407, 2014.",
        "[23] J. Konečný, H. B. McMahan, F. X. Yu, P. Richtárik, A. T. Suresh, and D. Bacon, “Federated learning: Strategies for improving communication efficiency,” arXiv:1610.05492, 2016.",
        "[24] E. Bagdasaryan, A. Veit, Y. Hua, D. Estrin, and V. Shmatikov, “How to backdoor federated learning,” in Proc. AISTATS, 2020, pp. 2938–2948.",
        "[25] D. J. Beutel et al., “Flower: A friendly federated learning research framework,” arXiv:2007.14390, 2020."
    ]

    for ref in refs:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.line_spacing = 1.05
        p_ref.paragraph_format.space_before = Pt(0)
        p_ref.paragraph_format.space_after = Pt(2)
        p_ref.paragraph_format.left_indent = Inches(0.25)
        p_ref.paragraph_format.first_line_indent = Inches(-0.25)
        r = p_ref.add_run(ref)
        set_run(r, size_pt=8)

    out_name = "Federated_Learning_Malicious_URL_Paper_Exact.docx"
    doc.save(out_name)
    print(f"Successfully generated {out_name}!")

if __name__ == "__main__":
    create_reference_paper()
