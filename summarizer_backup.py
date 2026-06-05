import os
import pymupdf
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# -- Step 1: Extract text from PDF ----------------------
def extract_text_from_pdf(pdf_path):
    doc = pymupdf.open(pdf_path)
    text = ""
    page_count = len(doc)
    for page in doc:
        text += page.get_text()
    doc.close()
    print(f"Extracted text from {page_count} pages")
    return text

# -- Step 2: Split text into chunks ---------------------
def chunk_text(text, chunk_size=500):
    words = text.split()
    chunks = []
    current_chunk = []
    current_size = 0

    for word in words:
        current_chunk.append(word)
        current_size += 1
        if current_size >= chunk_size:
            chunks.append(" ".join(current_chunk))
            current_chunk = []
            current_size = 0

    if current_chunk:
        chunks.append(" ".join(current_chunk))

    print(f"Split into {len(chunks)} chunks")
    return chunks

# -- Step 3: Summarize each chunk -----------------------
def summarize_chunk(chunk, chunk_number):
    print(f"Summarizing chunk {chunk_number}...")
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        messages=[
            {
                "role": "system",
                "content": "You are an expert summarizer. Summarize the given text into clear bullet points. Be concise."
            },
            {
                "role": "user",
                "content": f"Summarize this text into bullet points:\n\n{chunk}"
            }
        ]
    )
    return response.choices[0].message.content

# -- Step 4: Combine all summaries ----------------------
def summarize_pdf(pdf_path):
    print(f"\nProcessing: {pdf_path}")
    print("=" * 50)

    text = extract_text_from_pdf(pdf_path)

    if not text.strip():
        print("No text found in PDF")
        return

    chunks = chunk_text(text, chunk_size=500)

    all_summaries = []
    for i, chunk in enumerate(chunks, 1):
        summary = summarize_chunk(chunk, i)
        all_summaries.append(summary)

    print("\nCreating final summary...")
    combined = "\n\n".join(all_summaries)

    final_response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        temperature=0.3,
        messages=[
            {
                "role": "system",
                "content": "You are an expert summarizer. Combine these summaries into one clean final summary with bullet points."
            },
            {
                "role": "user",
                "content": f"Combine these summaries into one final summary:\n\n{combined}"
            }
        ]
    )

    final_summary = final_response.choices[0].message.content

    print("\nFINAL SUMMARY:")
    print("=" * 50)
    print(final_summary)

    output_file = pdf_path.replace(".pdf", "_summary.txt")
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(final_summary)
    print(f"\nSummary saved to: {output_file}")

# -- Run it ---------------------------------------------
pdf_file = "Muhammed Adetunji Ibraheem's old CV.pdf"
summarize_pdf(pdf_file)
