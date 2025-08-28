import os
import re
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename
import PyPDF2
import docx
from collections import Counter
import string

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Simple stop words list (without spaCy)
STOP_WORDS = {
    'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'for', 'from',
    'has', 'he', 'in', 'is', 'it', 'its', 'of', 'on', 'that', 'the',
    'to', 'was', 'were', 'will', 'with', 'the', 'this', 'but', 'they',
    'have', 'had', 'what', 'said', 'each', 'which', 'their', 'time',
    'if', 'up', 'out', 'many', 'then', 'them', 'these', 'so', 'some',
    'her', 'would', 'make', 'like', 'into', 'him', 'has', 'two', 'more',
    'very', 'after', 'words', 'long', 'than', 'first', 'been', 'call',
    'who', 'oil', 'sit', 'now', 'find', 'down', 'day', 'did', 'get',
    'come', 'made', 'may', 'part'
}

ALLOWED_EXTENSIONS = {'pdf', 'docx'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text_from_pdf(filepath):
    text = ""
    with open(filepath, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() + "\n"
    return text

def extract_text_from_docx(filepath):
    doc = docx.Document(filepath)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text

def preprocess_text(text):
    # Remove extra whitespace and newlines
    text = re.sub(r'\s+', ' ', text)
    # Remove punctuation and digits
    text = re.sub(r'[^\w\s]', '', text)
    text = re.sub(r'\d+', '', text)
    # Convert to lowercase
    text = text.lower()
    return text

def get_keywords(text, max_keywords=15):
    # Simple keyword extraction without spaCy
    words = text.split()
    # Filter out stop words and short words, but be less aggressive for short texts
    min_length = 2 if len(words) < 10 else 3  # Allow shorter words for short texts
    words = [word for word in words if word.lower() not in STOP_WORDS and len(word) >= min_length and word.isalpha()]
    # Count word frequencies
    word_freq = Counter(words)
    # Get most common keywords
    keywords = [word for word, count in word_freq.most_common(max_keywords)]
    return keywords

def calculate_match(resume_text, job_description):
    # Preprocess texts
    resume_processed = preprocess_text(resume_text)
    job_processed = preprocess_text(job_description)
    
    print(f"Debug - Resume processed: {resume_processed[:100]}...")  # Debug log
    print(f"Debug - Job processed: {job_processed}")  # Debug log
    
    # Simple keyword-based matching
    resume_keywords = set(get_keywords(resume_processed, 50))
    job_keywords = set(get_keywords(job_processed, 50))
    
    print(f"Debug - Resume keywords: {resume_keywords}")  # Debug log
    print(f"Debug - Job keywords: {job_keywords}")  # Debug log
    
    # Calculate overlap
    common_keywords = resume_keywords.intersection(job_keywords)
    
    print(f"Debug - Common keywords: {common_keywords}")  # Debug log
    
    if len(job_keywords) == 0:
        return 0
    
    # Calculate match percentage based on keyword overlap
    match_percentage = round((len(common_keywords) / len(job_keywords)) * 100, 2)
    
    return min(match_percentage, 100)  # Cap at 100%

def get_missing_keywords(resume_text, job_description):
    # Extract keywords from job description
    job_keywords = get_keywords(job_description)
    
    # Extract keywords from resume
    resume_keywords = get_keywords(resume_text)
    
    # Find keywords in job description that are missing from resume
    missing_keywords = [keyword for keyword in job_keywords if keyword not in resume_keywords]
    
    return missing_keywords[:10]  # Return top 10 missing keywords

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['resume']
    job_description = request.form.get('job_description', '')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not job_description:
        return jsonify({'error': 'No job description provided'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract text based on file type
        if filename.endswith('.pdf'):
            resume_text = extract_text_from_pdf(filepath)
        elif filename.endswith('.docx'):
            resume_text = extract_text_from_docx(filepath)
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
        
        # Clean up uploaded file
        os.remove(filepath)
        
        # Calculate match percentage
        match_percentage = calculate_match(resume_text, job_description)
        
        # Get missing keywords
        missing_keywords = get_missing_keywords(resume_text, job_description)
        
        result = {
            'match_percentage': match_percentage,
            'missing_keywords': missing_keywords
        }
        
        print(f"Debug - Returning result: {result}")  # Debug log
        
        return jsonify(result)
    
    return jsonify({'error': 'Invalid file type'}), 400

if __name__ == '__main__':
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    app.run(debug=True)