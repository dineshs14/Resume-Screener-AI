"""
Resume Screening & Skill Gap Analyzer
An AI-powered system for automated resume evaluation using NLP
Developed by Dinesh S
"""

from flask import Flask, render_template, request, jsonify, session
import os
from werkzeug.utils import secure_filename
from resume_analyzer import ResumeAnalyzer
import uuid

app = Flask(__name__)
app.secret_key = 'resume_screener_secret_key_2024'

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create upload folder if not exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize the Resume Analyzer
analyzer = ResumeAnalyzer()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze_resume():
    """Analyze uploaded resume against job requirements"""
    try:
        # Check if file was uploaded
        if 'resume' not in request.files:
            return jsonify({'error': 'No resume file uploaded'}), 400
        
        file = request.files['resume']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload PDF, DOCX, DOC, or TXT files'}), 400
        
        # Get job role and description
        job_role = request.form.get('job_role', 'Software Developer')
        job_description = request.form.get('job_description', '')
        
        # Save file temporarily
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        try:
            # Analyze the resume
            result = analyzer.analyze(filepath, job_role, job_description)
            return jsonify(result)
        finally:
            # Clean up uploaded file
            if os.path.exists(filepath):
                os.remove(filepath)
                
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/job-roles')
def get_job_roles():
    """Get available job roles"""
    return jsonify(analyzer.get_job_roles())

@app.route('/api/skills/<job_role>')
def get_skills_for_role(job_role):
    """Get required skills for a specific job role"""
    skills = analyzer.get_skills_for_role(job_role)
    return jsonify({'skills': skills})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
