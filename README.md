# PDF Summarizer — AI Document Summarizer

An AI-powered PDF summarization tool built during my AI Engineering 
Internship at MTN Nigeria. Upload any PDF document and get a clean, 
structured bullet-point summary instantly.

## Live App
🔗 [Coming Soon on Streamlit Cloud]

## Screenshots

**Main Interface**
![PDF-Summarizer](PDF-Summarizer.png)

## Features

- **Upload Any PDF** — Drag and drop any PDF document directly in the browser
- **Adjustable Chunk Size** — Slider control from 100 to 1000 words per chunk
  - Smaller chunks = more detailed summary
  - Larger chunks = faster processing
- **Real-time Progress Bar** — See exactly which chunk is being processed
- **AI Bullet-Point Summary** — Clean, organized summary grouped by topic
- **Download Summary** — Save generated summary as a .txt file instantly

## How It Works

PDF Upload
↓
Text Extraction (PyMuPDF)
↓
Split into Chunks (user-controlled size)
↓
Each Chunk Summarized by AI (Llama 3.3-70b)
↓
All Summaries Combined into Final Summary
↓
Display + Download

## Tech Stack

- **Python**
- **Groq API** (Llama 3.3-70b-versatile model)
- **PyMuPDF** — PDF text extraction
- **Streamlit** — Web interface
- **Map-Reduce Pattern** — Chunk-level then document-level summarization

## What I Learned

- How to extract text from PDF files programmatically using PyMuPDF
- The concept of chunking — splitting large documents into manageable pieces
- The Map-Reduce summarization pattern for large documents
- Why chunk size affects summary quality vs processing speed
- Token limits and why large documents cannot be sent to AI in one request
- Building and deploying interactive web apps with Streamlit

## Run Locally

```bash
git clone https://github.com/Aim2443456/pdf-summarizer.git
cd pdf-summarizer
pip install -r requirements.txt
python -m streamlit run APP.py
```

You will need a free Groq API key added to a `.env` file: GROQ_API_KEY=your_key_here


---

Built by **Muhammed Adetunji Ibraheem** — Electrical and Electronics 
Engineering student at FUT Minna, AI Engineering Intern at MTN Nigeria.

[GitHub](https://github.com/Aim2443456) | 
[LinkedIn](https://www.linkedin.com/in/muhammed-ibraheem-ab340a239)