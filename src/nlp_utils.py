from transformers import pipeline

# Question Answering
qa_model = pipeline("question-answering", model="distilbert-base-uncased-distilled-squad")

def answer_question(question, context):
    if not context or len(context.strip()) == 0:
        return "Not Found"
    return qa_model(question=question, context=context)["answer"]

# Summarization
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")

def summarize_text(text, max_len=500):
    if not text or len(text.strip()) < 30:   # safeguard
        return "Summary not available (text too short)"
    try:
        return summarizer(
            text, 
            max_length=max_len, 
            min_length=30, 
            do_sample=False
        )[0]["summary_text"]
    except Exception as e:
        return f"Summary failed: {str(e)}"
