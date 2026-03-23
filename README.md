# Contract Analysis System

## Project Title
Contract Analysis System - Legal Document Extraction and Classification

## Problem Statement
In modern legal and financial sectors (like JPMorgan), processing thousands of complex legal agreements is a bottleneck. Manually reading through NDAs, lease agreements, and payment contracts to extract key dates, obligor names, and specific clauses is mundane, costly, and prone to human error.

## Objective
The objective of this academic project is to formulate an NLP pipeline to automatically process legal documents. Specifically, the system must utilize OCR to extract text from scanned images, use Named Entity Recognition (NER) to isolate legal entities (parties, dates, amounts), and employ Zero-Shot Classification via modern Transformers to categorize major legal clauses mathematically.

## Technologies Used
- **Frontend**: HTML5, CSS3 (Glassmorphism UI aesthetic), Vanilla JavaScript (No React/Angular dependencies to maintain college academic standards).
- **Backend Framework**: Python Flask (Robust API routing).
- **OCR Engine**: `pytesseract` (Google Tesseract) and `Pillow`.
- **PDF Extraction**: `PyPDF2`.
- **Entity Extraction (NLP)**: `spaCy` using the pre-trained `en_core_web_sm` model.
- **Clause Classification (NLP)**: Simplified keyword-density algorithm (Optimized for academic assignment performance).

## Workflow
1. **User Interface**: A user accesses the dashboard and either directly pastes contract text or uploads a file (PDF/Image/Text).
2. **Document Processing (OCR/Extraction)**:
    - For images, the backend uses `pytesseract` to scan the document.
    - For PDFs, `PyPDF2` isolates the internal textual string layers.
3. **Named Entity Recognition (NER)**:
    - The raw text string is processed via `spaCy`. We extract `ORG`, `PERSON`, `MONEY`, and `DATE` entities.
4. **Clause Classification (Keyword Analysis)**:
    - The text is segmented into paragraphs.
    - Each paragraph is evaluated against a predefined keyword dictionary for `Payment`, `Confidentiality`, `Termination`, `Liability`, and `Obligation` clauses.
5. **Presentation**: Results are displayed on a professional glassmorphism dashboard.

## Detailed Component Explanations

### OCR (Optical Character Recognition)
OCR is achieved by invoking `pytesseract.image_to_string()`. It algorithms the pixel-space of the image, scanning contours to formulate letters. This is critical for scanned vintage agreements or bad photocopies passed down inside corporations.

### NLP (Named Entity Recognition)
Named Entity Recognition is the technique of categorizing unstrctured token words into predefined collections. Our academic implementation avoids massive 100-hour GPU fine-tuning by utilizing standard SpaCy. The system programmatically derives the true essence of the legal concept by leveraging standard `org`/`date` outputs and placing them in an assumption-based contract context array.

---

## Setup Steps & Installation

### 1. Pre-requisites
- **Python 3.8+** installed.
- **Tesseract Engine (Optional for OCR)**:
  - **Windows**: Install from [UB-Mannheim](https://github.com/UB-Mannheim/tesseract/wiki).
  - *Note*: If OCR fails, manual text input and PDF extraction still work.

### 2. Dependency Installation
```bash
pip install -r requirements.txt
```

### 3. Downloading the Language Model
Run:
```bash
python -m spacy download en_core_web_sm
```

---

## How to Run
Initialize the backend server:
```bash
python app.py
```
Visit `http://localhost:5000` in your browser.

---

## Sample Input and Output Test
**Paste the following input into the textbox directly:**

> "This Non-Disclosure Agreement (the 'Agreement') is entered into by and between Apple Inc. and Microsoft Corporation. The effective date of this agreement shall be January 10, 2024. The total guaranteed payout for services rendered is $125,000. Either party may terminate this underlying contract immediately at will with a 15-day prior written formal notice to the other associate. This agreement operates strictly for a 5-year term."

**Expected JSON Response Logic Result:**
- **Entities**: Apple Inc., Microsoft Corporation.
- **Effective Date**: January 10, 2024.
- **Amounts**: $125,000.
- **Clauses**: Predicts the *"Either party may terminate..."* sentence distinctly as a `Termination Clause` featuring a high confidence score.

---

## Algorithm Snapshot
```text
START
  IF request = POST:
      IF uploaded = IMAGE:
          TEXT = Generate via Tesseract-OCR
      ELSE IF uploaded = PDF:
          TEXT = Generate via PyPDF2 Engine
      ELSE:
          TEXT = Clean directly from variable
          
      ENTITIES = Dictionary Entity Payload
      FOR tokens IN SpaCy(TEXT):
          MAP relevant NER nodes to standard Legal Nodes
          
      CLAUSES = Blank Array Payload
      FOR paragraph IN Split(TEXT):
          CLASSIFICATION = Execute DistilBERT Zero-Shot (paragraph)
          IF CLASSIFICATION > 45%:
              Save to CLAUSES array
              
      RETURN JSON(TEXT, ENTITIES, CLAUSES)
END
```

---

## Future Enhancements
- **Dataset Fine-Tuning**: Swapping the generic heuristic model for one fine-tuned on the CUAD (Contract Understanding Atticus Dataset) via deep PyTorch parameters.
- **Tabular Data Detection**: Parsing financial amortization schedules natively from layout-aware PDF scrapers (like pdfplumber or LayoutLM).
- **Postgres Caching**: Retaining long-term histories.

---

## Viva Questions & Answers
**Q: How does Zero-Shot Classification differ from traditional supervised classification?**
*A: Traditional classification requires feeding a machine thousands of labeled examples (e.g., 5,000 "Termination Clauses") to teach the concept. Zero-Shot formulation uses pre-trained Natural Language Inference (NLI) knowledge to evaluate logical relationships ("Does this premise entail the label?") dynamically without prior rigid categorization.*

**Q: Explain how PyTesseract converts an image to text?**
*A: Tesseract processes the image tensor, converts it completely to grayscale, identifies high-contrast contour bounding boxes, slices these boxes into glyph shapes, and passes those shapes into an internal LSTM (Long Short-Term Memory) neural network to predict the specific alphabetical ASCII characters.*

**Q: Why was Flask selected over Django for this college assignment?**
*A: Flask is a micro-framework that adheres specifically to WSGI standards without imposing rigid ORM structures out of the box. This simplicity allows direct integration with ML models (SpaCy, Transformers) through a singular Python runtime, making API building rapid, isolated, and highly performant for a one-model workflow.*

**Q: In your code, you subset the model classifications to only read the first 15 paragraphs. Why?**
*A: Computation scale. Large transformer models perform heavy matrix calculations (Quadratic Attention matrix). Passing a 500-page document locally would immediately freeze a standard student CPU instance. Limiting the chunk payload guarantees functional speeds and demonstrates the pipeline conceptually accurately.*
