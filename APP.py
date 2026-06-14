import os
import pymupdf
from dotenv import load_dotenv
from groq import Groq
import streamlit as st

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_text(pdf_path):
    doc = pymupdf.open(pdf_path)
    pages = []
    page_count = len(doc)
    for i, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            pages.append({"page": i+1, "text": text})
    doc.close()
    return pages, page_count

def chunk_text(pages, chunk_size=500):
    chunks = []
    for page in pages:
        words = page["text"].split()
        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i:i+chunk_size])
            if chunk.strip():
                chunks.append({
                    "text": chunk,
                    "page": page["page"]
                })
    return chunks

def summarize_chunk(chunk, chunk_number, total_chunks):
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        messages=[
            {
                "role": "system",
                "content": "You are an expert summarizer. Summarize the given text into clear bullet points. Be concise and capture the most important information."
            },
            {
                "role": "user",
                "content": f"Summarize this text into bullet points:\n\n{chunk}"
            }
        ]
    )
    return response.choices[0].message.content

def final_summary(all_summaries):
    combined = "\n\n".join(all_summaries)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        messages=[
            {
                "role": "system",
                "content": "You are an expert summarizer. Combine these summaries into one clean, well organized final summary with bullet points grouped by topic."
            },
            {
                "role": "user",
                "content": f"Combine these summaries into one final summary:\n\n{combined}"
            }
        ]
    )
    return response.choices[0].message.content

def main():
    st.set_page_config(
        page_title="PDF Summarizer",
        page_icon="📄",
        layout="wide"
    )

    st.title("PDF Summarizer - MTN AI Internship")
    st.markdown("Upload any PDF document and get an AI generated summary instantly.")
    st.divider()

    uploaded_file = st.file_uploader(
        "Upload your PDF file",
        type=["pdf"],
        help="Upload any PDF document to summarize"
    )

    chunk_size = st.slider(
        "Chunk Size (words per chunk)",
        min_value=100,
        max_value=1000,
        value=500,
        step=100,
        help="Smaller chunks = more detailed summary. Larger chunks = faster processing."
    )

    if uploaded_file is not None:
        st.success(f"File uploaded: {uploaded_file.name}")

        if st.button("Summarize PDF", type="primary"):
            with st.spinner("Reading PDF..."):
                temp_path = f"temp_{uploaded_file.name}"
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                pages, page_count = extract_text(temp_path)

            if not pages:
                st.error("No text found in PDF. Make sure it is not a scanned image.")
                os.remove(temp_path)
                return

            st.info(f"Extracted text from {page_count} pages")

            chunks = chunk_text(pages, chunk_size)
            st.info(f"Split into {len(chunks)} chunks")

            all_summaries = []
            progress_bar = st.progress(0)
            status_text = st.empty()

            for i, chunk in enumerate(chunks):
                status_text.text(f"Summarizing chunk {i+1}/{len(chunks)}...")
                summary = summarize_chunk(chunk["text"], i+1, len(chunks))
                all_summaries.append(summary)
                progress_bar.progress((i+1) / len(chunks))

            status_text.text("Creating final summary...")
            summary = final_summary(all_summaries)

            progress_bar.progress(1.0)
            status_text.text("Done!")

            st.divider()
            st.subheader("Summary:")
            st.markdown(summary)

            st.download_button(
                label="Download Summary",
                data=summary,
                file_name=f"{uploaded_file.name}_summary.txt",
                mime="text/plain"
            )

            os.remove(temp_path)

if __name__ == "__main__":
    main()
