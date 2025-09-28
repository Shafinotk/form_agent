import streamlit as st
from pipeline import process_form
from analytics_utils import get_insights, load_all_forms
from vector_utils import semantic_search
import os

# ---------------------------
# Ensure folders exist
# ---------------------------
EXTRACTED_DIR = "extracted"
DATA_DIR = "data"
os.makedirs(EXTRACTED_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

st.title("📝 Intelligent Form Agent (Multi-Form + Anomaly Detection + Search)")

uploaded_files = st.file_uploader(
    "Upload one or more forms", 
    type=["png","jpg","jpeg","pdf"],
    accept_multiple_files=True
)

if uploaded_files:
    for uploaded_file in uploaded_files:
        # Save the uploaded file in data/ folder using absolute path
        file_path = os.path.abspath(os.path.join(DATA_DIR, uploaded_file.name))
        with open(file_path, "wb") as f:
            f.write(uploaded_file.read())

        # Process the form (no db_name needed)
        form_id, results = process_form(file_path)
        st.success(f"Form {form_id} processed ✅")
        st.json(results)

st.subheader("📊 Insights Across All Forms")
if st.button("Generate Insights"):
    insights = get_insights()
    st.json(insights)

    st.subheader("📂 Raw Extracted Data")
    df = load_all_forms()
    st.dataframe(df)

st.subheader("🔎 Semantic Search")
query = st.text_input("Ask a question across all forms:")
if query:
    results = semantic_search(query)
    st.write("📌 Relevant Forms Found:")
    st.json(results)
