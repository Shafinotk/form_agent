#  Intelligent Form Agent

The **Intelligent Form Agent** is a multi-form processing system designed to extract, validate, analyze, and query structured and unstructured documents such as insurance policies, medical records, and tax forms.

It integrates **OCR**, **NLP**, **semantic search**, and **analytics** into a single workflow with an interactive **Streamlit interface**.

---

## Features

*  **OCR-based extraction** of key-value data from PDFs and images
*  **Field validation**: DOB, Email, Phone, Policy Number
*  **Anomaly detection** across multiple forms (outliers, missing data)
*  **Semantic search** with embeddings + FAISS for cross-form queries
*  **NLP Q&A + summarization** for unstructured content
*  **SQLite storage** of extracted results for retrieval
*  **User-friendly Streamlit UI** for interactive exploration

---

##  Project Structure

```
intelligent_form_agent/
│
├── docs/
│   ├── README.md             # Documentation (this file)
│   ├── Screenshot (305).png  # Example screenshots
│   ├── Screenshot (306).png
│   └── ...
│
├── src/
│   ├── app.py                # Streamlit UI
│   ├── pipeline.py           # Main workflow orchestration
│   ├── analytics_utils.py    # Validation + anomaly detection
│   ├── nlp_utils.py          # QA + summarization
│   ├── ocr_utils.py          # OCR + PDF/image parsing
│   ├── storage_utils.py      # SQLite database helpers
│   ├── vector_utils.py       # FAISS embeddings + semantic search
│   └── __pycache__/          # Ignored in version control
│   ├── data/ 
│   ├── extracted/                # Auto-generated database + outputs
│        └── forms.db                 # Sample documents for testing
│
│
├── requirements.txt          # Python dependencies
└── README.md                 # High-level overview
```

---

## Installation

Clone the repo and set up the environment:

```bash
git clone <repo-url>
cd intelligent_form_agent
python -m venv venv
source venv/bin/activate    # Linux/Mac
venv\Scripts\activate       # Windows
pip install -r requirements.txt
```

### OCR Dependencies

* **Tesseract OCR** → [Install Guide](https://tesseract-ocr.github.io/tessdoc/Installation.html)
* **Poppler** → Required for `pdf2image`

  * Mac: `brew install poppler`
  * Linux: `sudo apt-get install poppler-utils`
  * Windows: [Download binaries](http://blog.alivate.com.au/poppler-windows/)

---

##  Running the App

Launch the Streamlit app:

```bash
streamlit run src/app.py
```

Open your browser at **[http://localhost:8501](http://localhost:8501)**.

---

##  Usage

### 1. Upload Forms

* Upload PDFs or images (insurance, medical, tax).
* Extracted data is stored in SQLite (`/extracted/forms.db`).

### 2. Query Forms

* *“What is the policy number?”*
* *“Summarize this medical intake form.”*
* *“Find applicants with DOB 1990-02-15.”*

### 3. Semantic Search

* *“Show me all forms mentioning diabetes.”*
* *“Find claims with accident date in 2021.”*

### 4. Analytics

* Detect anomalies in numeric fields (e.g., unusually high claim amounts).
* Flag missing or invalid critical fields.


---

## Pipeline Design

```
Input Form (PDF/Image)
        ↓
   OCR Extraction
        ↓
 Field Validation + Anomaly Detection
        ↓
 NLP (Q&A + Summarization)
        ↓
SQLite Storage + FAISS Vector DB
        ↓
Analytics + Semantic Search
        ↓
   Streamlit UI
```

---

## Extensibility

* Add new document types by extending `ocr_utils.py`
* Plug in custom embedding models in `vector_utils.py`
* Swap SQLite for cloud DBs (Postgres, MongoDB)
* Extend analytics rules in `analytics_utils.py`

---

