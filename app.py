import os
import json
import tempfile
from pathlib import Path
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import fitz
from typing import Tuple, Dict, List
import unicodedata
from collections import Counter
import re

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['SECRET_KEY'] = 'your-secret-key-here'

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Constants from your original code
HEADER_MARGIN_RATIO = 0.08
FOOTER_MARGIN_RATIO = 0.08

def normalize_text(text: str) -> str:
    return unicodedata.normalize("NFKC", text.strip().replace(":", "").replace("-", ""))

def deduplicate_and_clean(text: str) -> str:
    words = text.split()
    seen = set()
    clean_words = []
    for w in words:
        norm_w = normalize_text(w.lower())
        if norm_w not in seen:
            seen.add(norm_w)
            clean_words.append(w)
    return " ".join(clean_words)

def is_cjk(text: str) -> bool:
    return any('一' <= char <= '鿿' or '぀' <= char <= 'ヿ' or '가' <= char <= '힯' for char in text)

def get_text_length(text: str) -> int:
    return len(text) if is_cjk(text) else len(text.split())

def extract_title_multiline(doc: fitz.Document) -> str:
    first_page = doc[0]
    blocks = first_page.get_text("dict")["blocks"]

    title_lines = []
    max_font_size = 0
    valid_span_count = 0

    for block in blocks:
        if block.get("type", 0) == 1:
            continue  
        for line in block.get("lines", []):
            for span in line.get("spans", []):
                text = normalize_text(span["text"])
                if not text.strip():
                    continue
                if len(text.strip()) < 3 or re.fullmatch(r'[\W\d]+', text):
                    continue
                valid_span_count += 1
                max_font_size = max(max_font_size, span["size"])

    if valid_span_count == 0:
        return ""

    for block in blocks:
        if block.get("type", 0) == 1:
            continue
        for line in block.get("lines", []):
            line_text = " ".join(
                normalize_text(span["text"])
                for span in line.get("spans", [])
                if span["size"] >= max_font_size - 0.5 and len(span["text"].strip()) >= 3
            ).strip()
            if line_text:
                title_lines.append(line_text)

    title = deduplicate_and_clean(" ".join(title_lines))
    return title.strip()

def is_table_block(block) -> bool:
    span_counts = [len(line.get("spans", [])) for line in block.get("lines", [])]
    return max(span_counts, default=0) > 5

def is_valid_heading(text: str, title: str, page_num: int, y_pos: float, height: float) -> bool:
    text_clean = re.sub(r'[^\w\s]', '', text).strip().lower()
    title_clean = re.sub(r'[^\w\s]', '', title).strip().lower()
    if not text_clean:
        return False
    if page_num == 0 and (text_clean in title_clean or title_clean in text_clean):
        return False
    if text_clean.isdigit():
        return False
    if len(text_clean) < 4 and not any(kw in text_clean for kw in ["revision", "contents", "table", "index"]):
        return False
    if sum(c.isdigit() or not c.isalnum() for c in text_clean) / max(1, len(text_clean)) > 0.5:
        return False
    if y_pos < height * HEADER_MARGIN_RATIO or y_pos > height * (1 - FOOTER_MARGIN_RATIO):
        return False
    return True

def is_bulky_heading(text: str) -> bool:
    text = text.strip()
    if not text:
        return True
    if len(text.split()) > 20 and not re.match(r'^\d+[\.\)]\s+', text):
        return True
    noisy_chars = len(re.findall(r'[\d$%()@#&*\u2022;:,-]', text))
    if noisy_chars / len(text) > 0.3:
        return True
    words = text.lower().split()
    freq = Counter(words)
    if any(count > 2 for count in freq.values()):
        return True
    fragments = re.findall(r'\b\w{2,4}\b', text.lower())
    if any(fragments.count(frag) > 3 for frag in set(fragments)):
        return True
    return False

def extract_headings(doc: fitz.Document, filename: str) -> Tuple[str, List[Dict]]:
    outline = []
    font_counter = Counter()
    text_frequency = Counter()

    for page in doc:
        for block in page.get_text("dict")["blocks"]:
            if block.get("type", 0) == 1:
                continue
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    font_counter.update([round(span["size"], 1)])
                    norm_text = normalize_text(span["text"])
                    text_frequency.update([norm_text])

    body_font = font_counter.most_common(1)[0][0]
    h1_thresh, h2_thresh, h3_thresh = body_font + 3, body_font + 1.5, body_font + 0.5

    title = extract_title_multiline(doc)
    seen = set()

    for page_num, page in enumerate(doc):
        height = page.rect.height
        blocks = page.get_text("dict")["blocks"]

        for i, block in enumerate(blocks):
            if block.get("type", 0) == 1 or is_table_block(block):
                continue
            y_pos = block["bbox"][1]

            line_texts = []
            max_font_size, is_bold_block = 0, False

            for line in block.get("lines", []):
                line_str = ""
                for span in line.get("spans", []):
                    text = normalize_text(span["text"])
                    if not text:
                        continue
                    if span.get("flags", 0) & 2:
                        is_bold_block = True
                    size = round(span["size"], 1)
                    max_font_size = max(max_font_size, size)
                    line_str += " " + text
                if line_str:
                    line_texts.append(line_str.strip())

            lines_merged = deduplicate_and_clean(" ".join(line_texts).strip())
            text_length = get_text_length(lines_merged)
            if not lines_merged or text_length > 60:
                continue

            text_clean = re.sub(r'[^\w\s]', '', lines_merged).strip().lower()
            if lines_merged.lower() in seen:
                continue
            if any(text_clean in seen_text for seen_text in seen if len(text_clean) > 15):
                continue
            seen.add(lines_merged.lower())

            level = None
            if max_font_size >= h1_thresh:
                level = "H1"
            elif max_font_size >= h2_thresh:
                level = "H2"
            elif max_font_size >= h3_thresh or (is_bold_block and text_length <= 12):
                level = "H3"
            elif is_bold_block and text_length <= 10:
                level = "H4"

            if not level or not is_valid_heading(lines_merged, title, page_num, y_pos, height):
                continue
            if is_bulky_heading(lines_merged):
                continue

            outline.append({
                "level": level,
                "text": lines_merged,
                "page": page_num + 1
            })

    return title.strip(), outline

def process_pdf_file(file_path: str) -> Dict:
    """Process a single PDF file and return the extracted data"""
    try:
        with fitz.open(file_path) as doc:
            title, outline = extract_headings(doc, Path(file_path).name)
            return {
                "success": True,
                "title": title,
                "outline": outline,
                "total_pages": len(doc),
                "filename": Path(file_path).name
            }
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "filename": Path(file_path).name
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.lower().endswith('.pdf'):
        return jsonify({'error': 'Please upload a PDF file'}), 400
    
    try:
        # Save the uploaded file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process the PDF
        result = process_pdf_file(filepath)
        
        # Clean up the uploaded file
        os.remove(filepath)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/static/<path:filename>')
def static_files(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
