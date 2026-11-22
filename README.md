# StudyForge

An AI-powered study assistant I built to help with quick revision — paste your notes (or upload a PDF/image) and get answers, quizzes, summaries, and flashcards out of it.

## What it does

- **Ask Doubt** – paste your notes and chat with it about anything in them, like a regular chatbot. It remembers the conversation so you can ask follow-up questions.
- **Quick Quiz** – generates MCQs from your notes. You can pick how many easy/medium/hard questions you want.
- **Summarize** – turns long notes into short bullet points (or a table, or paragraph form, your choice).
- **Flashcards** – auto-generates flip-style flashcards from your notes for quick revision.

You can either paste text directly or upload a PDF/image — if it's an image, it runs OCR on it and cleans up any misread text using the LLM before using it.

## Tech used

- **Streamlit** for the UI
- **Google Gemini API** (gemini-3.8-flash) for all the AI responses
- **Tesseract OCR** + **Poppler** for reading text from images/scanned notes
- **PyPDF2** for extracting text from PDFs


## Known limitations

- OCR accuracy depends on image quality — blurry or tilted photos can still mess up the text extraction sometimes, even after the cleanup step.
- No persistent storage yet — everything resets when you close the session.
- Works best with shorter notes (a few pages at most), since the whole thing gets passed into a single prompt.

## What I'd add next

- Save/export full sessions instead of just individual quiz/summary downloads
- Maybe a lightweight retrieval step for longer documents instead of dumping everything into context
- Mobile-friendlier layout

## Team Members
S24CSEU1885	VISHAL PANDEY
S24CSEU1844	NEEV KUMAR RAJHANS
S24CSEU1855	YASHVARDHAN SINGH
S24CSEU0097	UDAY PRATAP SINGH
S24CSEU0748	HARIT SINGH HURA
