<p align="center">
  <a href="https://venkateswara-sahu.vercel.app/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
      <img alt="Venkateswara Sahu — V/S · AI Systems That Don't Fail Silently" src="./assets/hero-light.svg" width="100%" />
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://venkateswara-sahu.vercel.app/"><img src="https://img.shields.io/badge/Portfolio-venkateswara--sahu.vercel.app-B8301F?style=flat-square&logo=vercel&logoColor=white" alt="Portfolio" /></a>
  <a href="https://pypi.org/project/vigil-drift/"><img src="https://img.shields.io/pypi/v/vigil-drift?style=flat-square&color=1C1B19&label=vigil-drift" alt="PyPI vigil-drift" /></a>
  <a href="https://www.linkedin.com/in/venkateswara-sahu/"><img src="https://img.shields.io/badge/LinkedIn-Venkateswara%20Sahu-1C1B19?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="https://huggingface.co/RiverStead"><img src="https://img.shields.io/badge/Hugging%20Face-RiverStead-1C1B19?style=flat-square&logo=huggingface&logoColor=white" alt="Hugging Face" /></a>
  <a href="mailto:venkateswarsahu000@gmail.com"><img src="https://img.shields.io/badge/Email-venkateswarsahu000%40gmail.com-1C1B19?style=flat-square&logo=gmail&logoColor=white" alt="Email" /></a>
</p>

**Applied AI & ML Engineer.** I build systems designed to catch silent failures — bad SQL queries, unverified OCR tables, uncalibrated drift alerts, and leaky ML pipelines — and publish both where they hold up and where they don't.

- **Previously:** Generative AI Intern at **TransOrg Analytics (Pickl.AI)** (`Jan–May 2026`), leading technical implementation of **F1InsightAI**.
- **Open Source:** Author of [`vigil-drift`](https://pypi.org/project/vigil-drift/) on PyPI and [**Table Review**](https://github.com/Venkateswara-Sahu/table-review), a local-first financial PDF-to-Excel workbench.
- **Open To:** Full-time **Applied AI / ML / GenAI** engineering roles across Bengaluru, Hyderabad, Pune, NCR & Remote.

---

### Five Systems vs. the Silent Failure

| System | Verified Signal & Scope | Stack |
| :--- | :--- | :--- |
| **VS.01 · [F1InsightAI](https://github.com/Venkateswara-Sahu/AI_Powered_Text-to-SQL_RAG_Chatbot)**<br><sub>[Repo](https://github.com/Venkateswara-Sahu/AI_Powered_Text-to-SQL_RAG_Chatbot) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/f1insightai) · [Live Demo](https://huggingface.co/spaces/RiverStead/Text-to-SQL_RAG_Chatbot)</sub> | 9-node LangGraph Text-to-SQL over **701,433** F1 rows (14 TiDB tables, 1950–2024): **39/40 (97.5%)** independent reference matches, dense MRR@7 **0.678 → 0.888**, **5/5** injected invalid-column probe recoveries. | LangGraph · FAISS · TiDB Cloud · Groq · Flask · Docker |
| **VS.02 · [Vigil (`vigil-drift`)](https://github.com/Venkateswara-Sahu/OWADD)**<br><sub>[Repo](https://github.com/Venkateswara-Sahu/OWADD) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/vigil) · [PyPI](https://pypi.org/project/vigil-drift/) · [Docs](https://venkateswara-sahu.github.io/OWADD/)</sub> | Decomposed Copula-KS (`7.6 ms` at `d=20, n=400`) + Westfall–Young Permutation-Calibrated Edge-Peeling: holds NSL-KDD genuine-null FWER at **3.4%** (500 windows, vs. `98.4%` raw Pearson); lifts CICIDS2017 two-feature Recall@3 **65.0% → 95.0%** (`n=400`, Holm `p < 0.05`). | PyTorch · SciPy · FastAPI · Kafka · Airflow · MLflow |
| **VS.03 · [Table Review](https://github.com/Venkateswara-Sahu/table-review)**<br><sub>[Repo](https://github.com/Venkateswara-Sahu/table-review) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/table-review)</sub> | Local-first financial PDF→Excel workbench: 4-engine router (`native_fast ~15 ms/pg`, warm Docling + RapidOCR, opt-in VLM), 2× DPR Optical Source Loupe, automatic `Σ / Σ≈ / Σ!` cross-footing, read-only offline Docker worker, `~400` automated tests, `=SUM()` Excel + SHA-256 provenance. | Python 3.12 · FastAPI · Pydantic v2 · SQLAlchemy 2 · Docling · PostgreSQL · Docker |
| **VS.04 · [P&ID Intelligence](https://github.com/Venkateswara-Sahu/P-ID-Processing-MTO-Extraction-System)**<br><sub>[Repo](https://github.com/Venkateswara-Sahu/P-ID-Processing-MTO-Extraction-System) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/pid-intelligence)</sub> | YOLOv8s symbol detection + connected-component-guided Tesseract OCR (**~360s → 7s** single-drawing benchmark) + NetworkX spatial graph + **6** deterministic engineering rules + optional LangGraph validation. | YOLOv8 · Tesseract · OpenCV · NetworkX · LangGraph · FastAPI |
| **VS.05 · [CTR Predictor](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer)**<br><sub>[Repo](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer) · [Tear-Down](https://venkateswara-sahu.vercel.app/work/ctr-predictor) · [Evidence](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer/blob/main/evidence/benchmark.json)</sub> | Audited & discarded leaked v1 scores; rebuilt batch-independent 123-feature pipeline with exact cross-split dedup (`599,971 / 149,994 / 249,987`): **0.7605 ROC AUC** (`95% CI 0.7587–0.7624`), **0.4857** log loss, `184 ms` warm 1-row latency. | LightGBM · XGBoost · Optuna · scikit-learn · Flask |

---

### Engineering Stack

| Domain | Tools & Systems |
| :--- | :--- |
| **Agentic & Retrieval** | LangGraph · LangChain · FAISS Schema RAG · Read-Only SQL Guards · Grounded VLM Adapters · Reproducible Eval Harnesses |
| **Statistical ML & Drift** | PyTorch · SciPy · Decomposed Copula-KS · Westfall–Young Calibration · LightGBM · XGBoost · Optuna |
| **Document AI & Vision** | Docling + RapidOCR · Native PDF Geometry · YOLOv8 · Connected-Component OCR · OpenCV · NetworkX |
| **Production Systems** | Python 3.12 · SQL · FastAPI · Flask · Pydantic v2 · SQLAlchemy 2 · PostgreSQL · TiDB Cloud · Docker · Kafka · Airflow · MLflow · pytest · Playwright |

---

<p align="center">
  <sub>V/S · Applied AI &amp; ML Systems · <a href="https://venkateswara-sahu.vercel.app/">venkateswara-sahu.vercel.app</a></sub>
</p>
