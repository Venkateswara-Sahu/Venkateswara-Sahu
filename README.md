<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/header-light.svg" />
  <img alt="Venkateswara Sahu — Applied AI & ML Engineer" src="./assets/header-light.svg" width="100%" />
</picture>

Previously Generative AI intern at **TransOrg Analytics (Pickl.AI)** (Jan–May 2026).

[Portfolio](https://venkateswara-sahu.vercel.app/) · [LinkedIn](https://www.linkedin.com/in/venkateswara-sahu/) · [Dev.to](https://dev.to/venkateswara_sahu) · [PyPI](https://pypi.org/project/vigil-drift/) · [Hugging Face](https://huggingface.co/RiverStead) · [Email](mailto:venkateswarsahu000@gmail.com)

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/section-systems-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/section-systems-light.svg" />
  <img alt="01 — Selected Systems" src="./assets/section-systems-light.svg" width="100%" />
</picture>

| System | Scope & Architecture | Verified Result |
| :--- | :--- | :--- |
| **[Table Review](https://github.com/Venkateswara-Sahu/table-review)**<br><sub>[write-up](https://venkateswara-sahu.vercel.app/work/table-review)</sub> | Local-first financial PDF-to-Excel workbench. Native fast path + warm Docling/RapidOCR worker or opt-in VLM, subtotal checks, and live `=SUM()` exports. | `~15 ms/pg` digital<br>`~400` automated tests |
| **[Vigil](https://github.com/Venkateswara-Sahu/OWADD)** `vigil-drift`<br><sub>[PyPI](https://pypi.org/project/vigil-drift/) · [docs](https://venkateswara-sahu.github.io/OWADD/) · [write-up](https://venkateswara-sahu.vercel.app/work/vigil)</sub> | Label-free ML drift detection and root-cause feature attribution with FastAPI, Kafka, and Airflow integrations. | `98.4% → 3.4%` FPR<br>`65% → 95%` Recall@3 · `7.6 ms` |
| **[F1InsightAI](https://github.com/Venkateswara-Sahu/AI_Powered_Text-to-SQL_RAG_Chatbot)**<br><sub>[demo](https://huggingface.co/spaces/RiverStead/Text-to-SQL_RAG_Chatbot) · [write-up](https://venkateswara-sahu.vercel.app/work/f1insightai)</sub> | 9-node LangGraph Text-to-SQL over 701k Formula 1 rows across 14 TiDB Cloud tables, with read-only SQL guards and error-guided retries. | `39/40 (97.5%)` exact<br>`0.678 → 0.888` MRR@7 |
| **[P&ID Intelligence](https://github.com/Venkateswara-Sahu/P-ID-Processing-MTO-Extraction-System)**<br><sub>[write-up](https://venkateswara-sahu.vercel.app/work/pid-intelligence)</sub> | YOLOv8 + OpenCV + CC-guided Tesseract OCR + NetworkX pipeline turning industrial engineering diagrams into structured Excel MTOs. | `~360s → 7s` OCR<br>`271` tests |
| **[CTR Predictor](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer)**<br><sub>[write-up](https://venkateswara-sahu.vercel.app/work/ctr-predictor) · [benchmark](https://github.com/Venkateswara-Sahu/CTR_Predictor_and_Scorer/blob/main/evidence/benchmark.json)</sub> | Audited, leak-free 123-feature Criteo click-prediction pipeline on ~1M deduplicated records (LightGBM, served via Flask). | `0.7605` ROC AUC<br>`0.4857` log loss |

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/section-oss-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/section-oss-light.svg" />
  <img alt="02 — Open Source" src="./assets/section-oss-light.svg" width="100%" />
</picture>

<!-- OSS_START -->
| Pull Request | Summary | Status |
| :--- | :--- | :--- |
| **[The-Mochy-Projects/Mochy-Desktop#41](https://github.com/The-Mochy-Projects/Mochy-Desktop/pull/41)** | fix(windows): open URLs via ShellExecuteW so query parameters aren't split at & | `merged` |
| **[The-Mochy-Projects/Mochy-Desktop#42](https://github.com/The-Mochy-Projects/Mochy-Desktop/pull/42)** | feat(desktop): enforce single instance and raise existing window on relaunch | `merged` |
| **[The-Mochy-Projects/Mochy-Desktop#40](https://github.com/The-Mochy-Projects/Mochy-Desktop/pull/40)** | fix(windows): make native cargo test compile and pass on Windows | `merged` |

<sub>**In review** — `Mochy-Desktop` [#117](https://github.com/The-Mochy-Projects/Mochy-Desktop/pull/117) [#118](https://github.com/The-Mochy-Projects/Mochy-Desktop/pull/118) [#116](https://github.com/The-Mochy-Projects/Mochy-Desktop/pull/116) · `vitess` [#22568](https://github.com/vitessio/vitess/pull/22568) [#22569](https://github.com/vitessio/vitess/pull/22569) · `marimo` [#12616](https://github.com/marimo-team/marimo/pull/12616) · `grpc-go` [#9746](https://github.com/grpc/grpc-go/pull/9746) · `nats-server` [#9116](https://github.com/nats-io/nats-server/pull/9116) · `krkn-ai` [#603](https://github.com/krkn-chaos/krkn-ai/pull/603) · `stratum` [#2573](https://github.com/stratum-mining/stratum/pull/2573)</sub>
<!-- OSS_END -->

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/section-writing-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/section-writing-light.svg" />
  <img alt="03 — Writing" src="./assets/section-writing-light.svg" width="100%" />
</picture>

<!-- WRITING_START -->
| Date | Article |
| :--- | :--- |
| `Dec 2026` | [The Worst Bugs in ML Systems Return HTTP 200](https://dev.to/venkateswara_sahu/the-worst-bugs-in-ml-systems-return-http-200-47k0) |
| `Dec 2026` | [Stop Sending Every PDF Page to OCR: Hybrid Table Extraction with Automated Subtotal Checks in Python](https://dev.to/venkateswara_sahu/stop-sending-every-pdf-page-to-ocr-hybrid-table-extraction-with-automated-subtotal-checks-in-python-3bi8) |
| `Dec 2026` | [Why cmd /C start Silently Breaks OAuth URLs on Windows in Rust (And Fixing It with ShellExecuteW)](https://dev.to/venkateswara_sahu/why-cmd-c-start-silently-breaks-oauth-urls-on-windows-in-rust-and-fixing-it-with-shellexecutew-44lm) |
<!-- WRITING_END -->

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/section-stack-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/section-stack-light.svg" />
  <img alt="04 — Stack" src="./assets/section-stack-light.svg" width="100%" />
</picture>

| Domain | Primary Tools |
| :--- | :--- |
| **Core ML** | Python · SQL · PyTorch · scikit-learn · LightGBM · XGBoost · SciPy |
| **AI & Vision** | LangGraph · LangChain · RAG · FAISS · Docling · RapidOCR · YOLOv8 · OpenCV · NetworkX |
| **Systems & Infra** | FastAPI · Flask · Pydantic · SQLAlchemy · PostgreSQL · TiDB Cloud · Docker · Kafka · Airflow · MLflow · pytest · Playwright |

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/footer-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/footer-light.svg" />
  <img alt="Open to Applied AI / ML / GenAI roles — Bengaluru, Hyderabad, Pune, NCR & Remote" src="./assets/footer-light.svg" width="100%" />
</picture>
