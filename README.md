# Resume Screener AI 🎯

An AI-powered Resume Screening and Skill Gap Analysis system built with Python, Flask, and NLP techniques.

## Features

- 📄 **Resume Upload** - Support for PDF, DOCX, DOC, and TXT files
- 🔍 **Skill Extraction** - Automatically extracts technical, soft skills, and tools
- 📊 **Resume Scoring** - Uses TF-IDF and Cosine Similarity for intelligent scoring
- 🎯 **Skill Gap Analysis** - Identifies missing skills for target job roles
- 💡 **Recommendations** - Personalized improvement suggestions
- 🤖 **ATS Tips** - Optimization tips for Applicant Tracking Systems

## Tech Stack

- **Backend**: Python, Flask
- **NLP**: Scikit-learn (TF-IDF Vectorizer, Cosine Similarity)
- **Document Processing**: PyPDF2, python-docx
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Modern Glassmorphism UI

## Installation

1. Clone or navigate to the project directory:
```bash
cd ResumeScreener
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser and visit: `http://localhost:5000`

## Supported Job Roles

- Software Developer
- Data Scientist
- Data Analyst
- Machine Learning Engineer
- Full Stack Developer
- DevOps Engineer
- Frontend Developer
- Backend Developer
- Product Manager
- UI/UX Designer
- Cybersecurity Analyst
- Cloud Engineer

## How It Works

1. **Upload Resume**: Drag and drop or browse for your resume file
2. **Select Job Role**: Choose your target position
3. **Add Job Description** (Optional): Paste the job posting for better matching
4. **Analyze**: Get instant analysis with:
   - Overall score
   - Content match percentage
   - Skill match percentage
   - Experience assessment
   - Skills found in resume
   - Missing skills for the role
   - Personalized recommendations
   - ATS optimization tips

## AI/NLP Techniques Used

- **TF-IDF (Term Frequency-Inverse Document Frequency)**: Converts text to numerical vectors
- **Cosine Similarity**: Measures similarity between resume and job requirements
- **Keyword Intelligence**: Pattern matching for skill extraction
- **Named Entity Recognition**: Contact information extraction

## Project Structure

```
ResumeScreener/
├── app.py                 # Flask application
├── resume_analyzer.py     # Core NLP analysis module
├── requirements.txt       # Python dependencies
├── README.md             # Documentation
├── templates/
│   └── index.html        # Main HTML template
├── static/
│   ├── css/
│   │   └── style.css     # Styling
│   └── js/
│       └── app.js        # Frontend logic
└── uploads/              # Temporary file storage
```

## Resume Line for Portfolio

> "Built an AI-based resume screening and skill gap analysis system using NLP and similarity models for automated talent evaluation."

## Author

**Dinesh S**

---

⭐ This project demonstrates practical applications of NLP in HR automation and ATS systems.
