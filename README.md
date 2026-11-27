# Venkateswara Sahu — V/S

**Applied AI & ML Engineer** — I build systems that hold up under scrutiny, and I publish exactly where they don't.

[![Portfolio](https://img.shields.io/badge/Portfolio-venkateswara--sahu.vercel.app-B8301F?style=flat-square&logo=vercel&logoColor=white)](https://venkateswara-sahu.vercel.app/)
[![PyPI](https://img.shields.io/pypi/v/vigil-drift?style=flat-square&color=0E0E0D&label=vigil-drift)](https://pypi.org/project/vigil-drift/)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Venkateswara%20Sahu-0E0E0D?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/venkateswara-sahu/)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-RiverStead-0E0E0D?style=flat-square&logo=huggingface&logoColor=white)](https://huggingface.co/RiverStead)
[![Email](https://img.shields.io/badge/Email-venkateswarsahu000%40gmail.com-0E0E0D?style=flat-square&logo=gmail&logoColor=white)](mailto:venkateswarsahu000@gmail.com)

---

### Snapshot

- **Education:** B.Tech (Hons.) CSE — Data Science & Data Engineering, Lovely Professional University (`Aug 2022–Jun 2026 · CGPA 8.38/10`)
- **Industry Internship:** Generative AI Intern, TransOrg Analytics (Pickl.AI) × LPU (`Jan–May 2026`) — led technical implementation of **F1InsightAI**
- **Open Source:** Author of [`vigil-drift`](https://pypi.org/project/vigil-drift/) on PyPI & **Table Review** (local-first financial PDF-to-Excel workbench)
- **Availability:** Neelapalli, Andhra Pradesh, India · Open to full-time **Applied AI / ML / GenAI** roles (Bengaluru, Hyderabad, Gurugram, Pune & Remote)

---

### Five Systems vs. the Silent Failure

| Chapter | System | Verified Signal (with scope) | Stack | Links |
| :--- | :--- | :--- | :--- | :--- |
| **VS.01** | **[F1InsightAI](https://github.com/Venkateswara-Sahu/AI_Powered_Text-to-SQL_RAG_Chatbot)** | 9-node LangGraph Text-to-SQL over **701,433** F1 rows (14 TiDB tables, 1950–2024): **39/40 (97.5%)** independent reference matches, dense MRR@7 **0.678 → 0.888**, **5/5** invalid-column probe recoveries | LangGraph · FAISS · TiDB Cloud · Groq · Flask · Docker | [Repo](https://github.com/Venkateswara-Sahu/AI_Powered_Text-to-SQL_RAG_Chatbot) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/f1insightai) · [Live Demo](https://huggingface.co/spaces/RiverStead/Text-to-SQL_RAG_Chatbot) |
| **VS.02** | **[Vigil (`vigil-drift`)](https://github.com/Venkateswara-Sahu/OWADD)** | Decomposed Copula-KS (`7.6 ms` at `d=20, n=400`) + Westfall–Young Permutation-Calibrated Edge-Peeling: holds NSL-KDD genuine-null FWER at **3.4%** (500 windows, vs. `98.4%` raw Pearson); lifts CICIDS2017 two-feature Recall@3 **65.0% → 95.0%** (`n=400`, Holm `p < 0.05`) | PyTorch · SciPy · FastAPI · Kafka · Airflow · MLflow · PyPI | [Repo](https://github.com/Venkateswara-Sahu/OWADD) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/vigil) · [PyPI](https://pypi.org/project/vigil-drift/) · [Docs](https://venkateswara-sahu.github.io/OWADD/) |
| **VS.03** | **[Table Review](https://github.com/Venkateswara-Sahu/table-review)** | Local-first financial PDF→Excel workbench: 4-engine router (`native_fast ~15 ms/pg`, warm Docling + RapidOCR, opt-in VLM), 2× DPR Optical Source Loupe, automatic `Σ / Σ≈ / Σ!` cross-footing checks, read-only offline Docker worker, `~400` domain tests, `=SUM()` Excel + SHA-256 provenance | Python 3.12 · FastAPI · Docling · PostgreSQL · React 19 · Playwright | [Repo](https://github.com/Venkateswara-Sahu/table-review) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/table-review) |
| **VS.04** | **[P&ID Intelligence](https://github.com/Venkateswara-Sahu/P-ID-Processing-MTO-Extraction-System)** | YOLOv8s symbol detection + connected-component-guided Tesseract OCR (**~360s → 7s** single-drawing benchmark) + NetworkX spatial graph + 6 deterministic engineering rules + optional LangGraph validation (`5 ★`) | YOLOv8 · Tesseract · OpenCV · NetworkX · LangGraph · FastAPI | [Repo](https://github.com/Venkateswara-Sahu/P-ID-Processing-MTO-Extraction-System) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/pid-intelligence) |
| **VS.05** | **[CTR Predictor](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer)** | Audited & discarded leaked v1 scores; rebuilt batch-independent 123-feature pipeline with exact cross-split dedup (`599,971 / 149,994 / 249,987`): **0.7605 ROC AUC** (`+0.0019 / −0.0018`, 95% CI), **0.4857** log loss, `184 ms` warm 1-row latency | LightGBM · XGBoost · Optuna · scikit-learn · Flask | [Repo](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/ctr-predictor) · [Evidence](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer/blob/main/evidence/benchmark.json) |

---

### Core Engineering Stack

- **Agentic & Retrieval:** LangGraph · FAISS Schema RAG · Read-Only SQL Guards · Grounded VLM Adapters · Reproducible Eval Harnesses
- **Statistical ML & Drift:** PyTorch · SciPy · Decomposed Copula-KS · Westfall–Young FWER Calibration · LightGBM · XGBoost · Leakage-Free Tabular Pipelines
- **Document AI & Vision:** Docling + RapidOCR · Native PDF Geometry · YOLOv8 · Connected-Component Tesseract OCR · OpenCV · NetworkX Spatial Graphs
- **Production Systems:** Python 3.12 · SQL · FastAPI · Flask · React 19 · TypeScript · PostgreSQL · TiDB Cloud · Docker · Kafka · Airflow · MLflow · pytest · Playwright
