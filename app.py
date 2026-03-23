import os
from flask import Flask, request, jsonify, render_template
import pytesseract
from PIL import Image
import PyPDF2
import spacy

app = Flask(__name__)

# NOTE: Tesseract path configuration
# If you have Tesseract installed on Windows, uncomment the line below:
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading spaCy model 'en_core_web_sm'...")
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

# Simple Keyword-based Clause Mapping (Replacing heavy Transformers)
CLAUSE_MAP = {
    "Payment Clause": ["payment", "payout", "fee", "cost", "amount", "invoice", "price", "dollars", "sum"],
    "Confidentiality Clause": ["confidential", "secret", "disclosure", "nondisclosure", "nda", "proprietary", "privacy"],
    "Termination Clause": ["terminate", "termination", "end", "notice", "cancellation", "expired", "breach"],
    "Liability Clause": ["liability", "indemnity", "damage", "loss", "responsible", "warrant", "guarantee"],
    "Obligation Clause": ["must", "shall", "obligated", "required", "duty", "responsibilities", "perform"]
}

def extract_text_from_file(file):
    """ Simple text extraction from PDF/Image/Text """
    filename = file.filename.lower()
    text = ""
    try:
        if filename.endswith(('.png', '.jpg', '.jpeg')):
            # OCR (Requires Tesseract)
            image = Image.open(file)
            text = pytesseract.image_to_string(image)
        elif filename.endswith('.pdf'):
            # PDF Text Extraction
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted + "\n"
        elif filename.endswith('.txt'):
            # Raw Text
            text = file.read().decode('utf-8')
    except Exception as e:
        print(f"Extraction Error: {e}")
        text = f"Error reading file: {str(e)}. Please ensure the file is not corrupted."
    return text

def perform_ner(text):
    """ Extract names, dates, and money using spaCy """
    doc = nlp(text)
    entities = {
        "Party Names": [],
        "Obligor Name": "Not Found",
        "Effective Date": "Not Found",
        "Maturity Date": "Not Found",
        "Monetary Amount": [],
        "Agreement Duration": "Not Found"
    }
    
    orgs = []
    dates = []
    moneys = []
    
    for ent in doc.ents:
        if ent.label_ in ["ORG", "PERSON"]:
            orgs.append(ent.text)
        elif ent.label_ == "DATE":
            dates.append(ent.text)
        elif ent.label_ == "MONEY":
            moneys.append(ent.text)
            
    if orgs:
        unique_orgs = list(dict.fromkeys(orgs))
        entities["Party Names"] = unique_orgs[:3]
        entities["Obligor Name"] = unique_orgs[1] if len(unique_orgs) > 1 else unique_orgs[0]
            
    if dates:
        entities["Effective Date"] = dates[0] 
        if len(dates) > 1:
            entities["Maturity Date"] = dates[-1] 
            
    if moneys:
        entities["Monetary Amount"] = list(dict.fromkeys(moneys))
        
    for d in dates:
        if any(keyword in d.lower() for keyword in ["year", "month", "term", "duration"]):
            entities["Agreement Duration"] = d
            break
            
    return entities

def classify_clauses_simple(text):
    """ Simplified clause detection using keyword density and scoring """
    # Split into paragraphs or sentences
    segments = [s.strip() for s in text.split('\n') if len(s.strip()) > 30]
    if not segments:
        segments = [s.text for s in nlp(text).sents]

    found_clauses = {}

    for segment in segments:
        segment_lower = segment.lower()
        for label, keywords in CLAUSE_MAP.items():
            # Count matches
            matches = sum(1 for kw in keywords if kw in segment_lower)
            if matches > 0:
                score = round(min(matches / 4 + 0.5, 0.95), 2) # Heuristic score
                if label not in found_clauses or score > found_clauses[label]['confidence']:
                    found_clauses[label] = {
                        "clause": label,
                        "text": segment,
                        "confidence": score
                    }

    # Convert to sorted list
    results = list(found_clauses.values())
    results.sort(key=lambda x: x['confidence'], reverse=True)
    return results

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    text = ""
    if 'file' in request.files and request.files['file'].filename != '':
        file = request.files['file']
        text = extract_text_from_file(file)
    else:
        text = request.form.get('text', '')
        
    if not text.strip():
        return jsonify({"error": "Please provide text or a valid file."}), 400
        
    # NLP Processing
    entities = perform_ner(text)
    clauses = classify_clauses_simple(text)
    
    return jsonify({
        "extracted_text": text,
        "entities": entities,
        "clauses": clauses
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
