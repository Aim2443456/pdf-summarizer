import os
import pymupdf
from dotenv import load_dotenv
from groq import Groq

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
    print(f"Extracted text from {page_count} pages")
    return pages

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
    print(f"Split into {len(chunks)} chunks")
    return chunks

def summarize_chunk(chunk, chunk_number, total_chunks):
    print(f"Summarizing chunk {chunk_number}/{total_chunks}...")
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
    print("\nCreating final summary...")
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

def summarize_pdf(pdf_path):
    print(f"\nProcessing: {pdf_path}")
    print("=" * 50)

    if not os.path.exists(pdf_path):
        print(f"Error: File not found - {pdf_path}")
        return

    if not pdf_path.lower().endswith(".pdf"):
        print("Error: File must be a PDF")
        return

    pages = extract_text(pdf_path)

    if not pages:
        print("No text found in PDF")
        return

    chunks = chunk_text(pages)
    all_summaries = []

    for i, chunk in enumerate(chunks, 1):
        summary = summarize_chunk(chunk["text"], i, len(chunks))
        all_summaries.append(summary)

    summary = final_summary(all_summaries)

    print("\nFINAL SUMMARY:")
    print("=" * 50)
    print(summary)

    output_file = os.path.splitext(pdf_path)[0] + "_summary.txt"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(summary)
    print(f"\nSummary saved to: {output_file}")

def main():
    print("\nPDF SUMMARIZER")
    print("=" * 50)
    print("Summarize any PDF document using AI.")
    print("Type 'quit' to exit.")
    print("=" * 50)

    while True:
        print("\nOptions:")
        print("1. Summarize a PDF")
        print("2. Quit")

        choice = input("\nEnter choice (1-2): ").strip()

        if choice == "1":
            print("\nHow would you like to provide your PDF?")
            print("1. Type the full file path")
            print("2. Type just the filename (if PDF is in this folder)")

            method = input("\nEnter method (1-2): ").strip()

            if method == "1":
                pdf_path = input("\nEnter full file path:\n> ").strip()
                pdf_path = pdf_path.strip('"')

            elif method == "2":
                filename = input("\nEnter filename (include .pdf):\n> ").strip()
                pdf_path = os.path.join(os.getcwd(), filename)

            else:
                print("Invalid choice.")
                continue

            summarize_pdf(pdf_path)

        elif choice == "quit" or choice == "2":
            print("\nGoodbye!")
            break

        else:
            print("Invalid choice. Try again.")

if __name__ == "__main__":
    main()
