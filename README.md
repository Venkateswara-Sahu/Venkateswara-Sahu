### Hey, I'm Venkateswara Sahu

Applied AI & ML engineer working on LLM tooling, document extraction, and ML reliability. Previously a Generative AI intern at **TransOrg Analytics (Pickl.AI)** (Jan–May 2026).

[Portfolio](https://venkateswara-sahu.vercel.app/) · [LinkedIn](https://www.linkedin.com/in/venkateswara-sahu/) · [PyPI](https://pypi.org/project/vigil-drift/) · [Hugging Face](https://huggingface.co/RiverStead) · [Email](mailto:venkateswarsahu000@gmail.com)

---

#### Things I've built

- **[Table Review](https://github.com/Venkateswara-Sahu/table-review)** — Local-first financial PDF-to-Excel workbench. Extracts born-digital tables at ~15 ms/page and routes complex scans to a warm Docling + RapidOCR worker or opt-in VLM, with automatic subtotal checks, `=SUM()` Excel exports, and ~400 automated tests. ([write-up](https://venkateswara-sahu.vercel.app/work/table-review))
- **[Vigil (`vigil-drift`)](https://github.com/Venkateswara-Sahu/OWADD)** — Open-source Python library for label-free ML drift detection and root-cause feature attribution. Cut false drift alerts from 98.4% to 3.4% across 500 stable NSL-KDD windows and lifted top-3 feature recall from 65% to 95% on CICIDS2017 in 7.6 ms, with FastAPI, Kafka, and Airflow integrations. ([PyPI](https://pypi.org/project/vigil-drift/) · [docs](https://venkateswara-sahu.github.io/OWADD/) · [write-up](https://venkateswara-sahu.vercel.app/work/vigil))
- **[F1InsightAI](https://github.com/Venkateswara-Sahu/AI_Powered_Text-to-SQL_RAG_Chatbot)** — 9-node LangGraph Text-to-SQL assistant over 701k Formula 1 rows across 14 TiDB Cloud tables, built during my internship at TransOrg Analytics. Hit 39/40 (97.5%) exact-result accuracy after raising FAISS schema-retrieval MRR@7 from 0.678 to 0.888, with read-only SQL guards and error-guided retries. ([demo](https://huggingface.co/spaces/RiverStead/Text-to-SQL_RAG_Chatbot) · [write-up](https://venkateswara-sahu.vercel.app/work/f1insightai))
- **[P&ID Document Intelligence](https://github.com/Venkateswara-Sahu/P-ID-Processing-MTO-Extraction-System)** — YOLOv8 + OpenCV + Tesseract OCR + NetworkX pipeline turning industrial engineering diagrams into structured Excel parts lists. Connected-component pre-filtering cut single-drawing OCR runtime from ~360s to 7s. ([write-up](https://venkateswara-sahu.vercel.app/work/pid-intelligence))
- **[CTR Predictor](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer)** — Audited and rebuilt a leak-free 123-feature Criteo click-prediction pipeline on ~1M deduplicated records (0.7605 held-out ROC AUC, 0.4857 log loss with LightGBM, served via Flask). ([write-up](https://venkateswara-sahu.vercel.app/work/ctr-predictor) · [benchmark](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer/blob/main/evidence/benchmark.json))

#### Stack

- **Core:** Python, SQL, PyTorch, scikit-learn, LightGBM, XGBoost, SciPy
- **AI & Vision:** LangGraph, LangChain, RAG, FAISS, Docling, RapidOCR, YOLOv8, OpenCV, NetworkX
- **Backend & Infra:** FastAPI, Flask, Pydantic, SQLAlchemy, PostgreSQL, TiDB Cloud, Docker, Kafka, Airflow, MLflow, pytest, Playwright

---

Open to full-time **Applied AI / ML / GenAI** roles (Bengaluru, Hyderabad, Pune, NCR & Remote).
