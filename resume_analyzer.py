"""
Resume Analyzer Module
Uses NLP techniques including TF-IDF and Cosine Similarity for resume analysis
"""

import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

# Text extraction libraries
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None

try:
    from docx import Document
except ImportError:
    Document = None


class ResumeAnalyzer:
    """AI-powered Resume Analyzer using NLP techniques"""
    
    def __init__(self):
        self.tfidf_vectorizer = TfidfVectorizer(
            stop_words='english',
            ngram_range=(1, 2),
            max_features=5000
        )
        
        # Comprehensive job roles and their required skills
        self.job_skills_database = {
            'Software Developer': {
                'technical': ['python', 'java', 'javascript', 'c++', 'sql', 'git', 'html', 'css', 
                             'react', 'node.js', 'api', 'rest', 'databases', 'algorithms', 
                             'data structures', 'oop', 'agile', 'testing', 'debugging'],
                'soft': ['problem solving', 'communication', 'teamwork', 'time management', 
                        'critical thinking', 'adaptability'],
                'tools': ['vs code', 'github', 'jira', 'docker', 'aws', 'linux', 'postman']
            },
            'Data Scientist': {
                'technical': ['python', 'r', 'sql', 'machine learning', 'deep learning', 
                             'statistics', 'tensorflow', 'pytorch', 'pandas', 'numpy', 
                             'scikit-learn', 'data visualization', 'nlp', 'computer vision',
                             'feature engineering', 'model deployment', 'jupyter'],
                'soft': ['analytical thinking', 'communication', 'problem solving', 
                        'storytelling', 'collaboration', 'curiosity'],
                'tools': ['jupyter notebook', 'tableau', 'power bi', 'spark', 'hadoop', 
                         'aws sagemaker', 'mlflow', 'git']
            },
            'Data Analyst': {
                'technical': ['sql', 'excel', 'python', 'r', 'statistics', 'data visualization',
                             'tableau', 'power bi', 'data cleaning', 'reporting', 'dashboards',
                             'etl', 'database management'],
                'soft': ['attention to detail', 'communication', 'critical thinking',
                        'problem solving', 'presentation skills'],
                'tools': ['excel', 'tableau', 'power bi', 'sql server', 'google analytics', 
                         'looker', 'dax']
            },
            'Machine Learning Engineer': {
                'technical': ['python', 'machine learning', 'deep learning', 'tensorflow', 
                             'pytorch', 'docker', 'kubernetes', 'mlops', 'api development',
                             'model optimization', 'feature engineering', 'sql', 'spark'],
                'soft': ['problem solving', 'communication', 'research skills', 'teamwork'],
                'tools': ['aws', 'gcp', 'azure ml', 'mlflow', 'kubeflow', 'airflow', 'docker']
            },
            'Full Stack Developer': {
                'technical': ['javascript', 'python', 'java', 'react', 'angular', 'vue.js',
                             'node.js', 'express', 'sql', 'mongodb', 'rest api', 'graphql',
                             'html', 'css', 'typescript', 'authentication', 'security'],
                'soft': ['communication', 'problem solving', 'time management', 'teamwork'],
                'tools': ['git', 'docker', 'aws', 'nginx', 'redis', 'webpack', 'jenkins']
            },
            'DevOps Engineer': {
                'technical': ['linux', 'docker', 'kubernetes', 'ci/cd', 'aws', 'azure', 'gcp',
                             'terraform', 'ansible', 'jenkins', 'python', 'bash', 'networking',
                             'security', 'monitoring'],
                'soft': ['problem solving', 'communication', 'collaboration', 'attention to detail'],
                'tools': ['docker', 'kubernetes', 'jenkins', 'terraform', 'ansible', 'prometheus',
                         'grafana', 'elk stack']
            },
            'Frontend Developer': {
                'technical': ['javascript', 'html', 'css', 'react', 'vue.js', 'angular',
                             'typescript', 'responsive design', 'sass', 'webpack', 'rest api',
                             'ui/ux', 'testing', 'performance optimization'],
                'soft': ['creativity', 'attention to detail', 'communication', 'user empathy'],
                'tools': ['figma', 'git', 'chrome devtools', 'webpack', 'babel', 'npm']
            },
            'Backend Developer': {
                'technical': ['python', 'java', 'node.js', 'sql', 'postgresql', 'mongodb',
                             'rest api', 'graphql', 'microservices', 'authentication',
                             'security', 'caching', 'message queues'],
                'soft': ['problem solving', 'analytical thinking', 'communication'],
                'tools': ['docker', 'redis', 'rabbitmq', 'nginx', 'postman', 'git']
            },
            'Product Manager': {
                'technical': ['product roadmap', 'user research', 'data analysis', 'agile',
                             'scrum', 'a/b testing', 'market analysis', 'requirements gathering',
                             'wireframing', 'prototyping'],
                'soft': ['leadership', 'communication', 'stakeholder management', 
                        'strategic thinking', 'decision making', 'negotiation'],
                'tools': ['jira', 'confluence', 'figma', 'amplitude', 'mixpanel', 'google analytics']
            },
            'UI/UX Designer': {
                'technical': ['user research', 'wireframing', 'prototyping', 'usability testing',
                             'interaction design', 'visual design', 'information architecture',
                             'responsive design', 'design systems'],
                'soft': ['creativity', 'empathy', 'communication', 'attention to detail',
                        'collaboration', 'critical thinking'],
                'tools': ['figma', 'sketch', 'adobe xd', 'invision', 'zeplin', 'principle']
            },
            'Cybersecurity Analyst': {
                'technical': ['network security', 'vulnerability assessment', 'penetration testing',
                             'incident response', 'siem', 'firewall', 'encryption', 'malware analysis',
                             'compliance', 'risk assessment'],
                'soft': ['attention to detail', 'analytical thinking', 'problem solving',
                        'communication', 'ethics'],
                'tools': ['wireshark', 'nmap', 'metasploit', 'burp suite', 'splunk', 'kali linux']
            },
            'Cloud Engineer': {
                'technical': ['aws', 'azure', 'gcp', 'cloud architecture', 'networking',
                             'security', 'containers', 'serverless', 'infrastructure as code',
                             'cost optimization', 'disaster recovery'],
                'soft': ['problem solving', 'communication', 'continuous learning'],
                'tools': ['terraform', 'cloudformation', 'kubernetes', 'docker', 'ansible']
            }
        }
        
        # Common resume sections
        self.section_patterns = {
            'education': r'education|academic|degree|university|college|school|bachelor|master|phd',
            'experience': r'experience|employment|work history|professional background|career',
            'skills': r'skills|technical skills|competencies|expertise|proficiencies',
            'projects': r'projects|portfolio|works|achievements',
            'certifications': r'certifications|certificates|credentials|licenses'
        }
        
        # Education keywords for scoring
        self.education_keywords = {
            'phd': 20, 'doctorate': 20, 'doctoral': 20,
            'master': 15, 'mba': 15, 'ms': 15, 'm.tech': 15, 'mtech': 15,
            'bachelor': 10, 'bs': 10, 'ba': 10, 'b.tech': 10, 'btech': 10, 'be': 10,
            'diploma': 5, 'certificate': 3
        }
        
        # Experience level keywords
        self.experience_keywords = {
            'senior': 15, 'lead': 15, 'principal': 18, 'architect': 18, 'director': 20,
            'manager': 12, 'team lead': 14, 'tech lead': 14,
            'junior': 5, 'intern': 3, 'trainee': 3, 'associate': 7
        }
    
    def extract_text(self, filepath):
        """Extract text from resume file (PDF, DOCX, or TXT)"""
        file_ext = filepath.lower().split('.')[-1]
        
        if file_ext == 'pdf':
            return self._extract_pdf(filepath)
        elif file_ext in ['docx', 'doc']:
            return self._extract_docx(filepath)
        elif file_ext == 'txt':
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
    
    def _extract_pdf(self, filepath):
        """Extract text from PDF file"""
        if PyPDF2 is None:
            raise ImportError("PyPDF2 is required for PDF processing")
        
        text = ""
        try:
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            raise Exception(f"Error reading PDF: {str(e)}")
        
        return text
    
    def _extract_docx(self, filepath):
        """Extract text from DOCX file"""
        if Document is None:
            raise ImportError("python-docx is required for DOCX processing")
        
        try:
            doc = Document(filepath)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += " " + cell.text
            
            return text
        except Exception as e:
            raise Exception(f"Error reading DOCX: {str(e)}")
    
    def preprocess_text(self, text):
        """Clean and preprocess the resume text"""
        # Convert to lowercase
        text = text.lower()
        
        # Remove special characters but keep spaces
        text = re.sub(r'[^\w\s+#.]', ' ', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def extract_skills(self, text):
        """Extract skills from resume text using keyword matching"""
        text_lower = text.lower()
        found_skills = {
            'technical': [],
            'soft': [],
            'tools': []
        }
        
        # Create a master skills list from all job roles
        all_skills = {'technical': set(), 'soft': set(), 'tools': set()}
        for role_skills in self.job_skills_database.values():
            for category in ['technical', 'soft', 'tools']:
                all_skills[category].update(role_skills.get(category, []))
        
        # Find skills in resume
        for category in ['technical', 'soft', 'tools']:
            for skill in all_skills[category]:
                # Use word boundary matching for better accuracy
                pattern = r'\b' + re.escape(skill.lower()) + r'\b'
                if re.search(pattern, text_lower):
                    found_skills[category].append(skill)
        
        # Remove duplicates
        for category in found_skills:
            found_skills[category] = list(set(found_skills[category]))
        
        return found_skills
    
    def extract_contact_info(self, text):
        """Extract contact information from resume"""
        contact_info = {}
        
        # Email pattern
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        emails = re.findall(email_pattern, text)
        if emails:
            contact_info['email'] = emails[0]
        
        # Phone pattern (handles various formats)
        phone_pattern = r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}'
        phones = re.findall(phone_pattern, text)
        if phones:
            contact_info['phone'] = phones[0]
        
        # LinkedIn pattern
        linkedin_pattern = r'linkedin\.com/in/[\w-]+'
        linkedin = re.findall(linkedin_pattern, text.lower())
        if linkedin:
            contact_info['linkedin'] = linkedin[0]
        
        # GitHub pattern
        github_pattern = r'github\.com/[\w-]+'
        github = re.findall(github_pattern, text.lower())
        if github:
            contact_info['github'] = github[0]
        
        return contact_info
    
    def calculate_experience_years(self, text):
        """Estimate years of experience from resume text"""
        text_lower = text.lower()
        
        # Look for explicit experience mentions
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of)?\s*experience',
            r'experience\s*[:\-]?\s*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*in\s*(?:the\s*)?(?:field|industry)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text_lower)
            if match:
                return int(match.group(1))
        
        # Count year ranges in work experience
        year_pattern = r'(19|20)\d{2}\s*[\-–]\s*(19|20)\d{2}|(?:present|current)'
        matches = re.findall(r'((?:19|20)\d{2})\s*[\-–]\s*((?:19|20)\d{2}|present|current)', text_lower)
        
        if matches:
            total_years = 0
            for start, end in matches:
                try:
                    start_year = int(start)
                    end_year = 2024 if end in ['present', 'current'] else int(end)
                    total_years += max(0, end_year - start_year)
                except:
                    pass
            return min(total_years, 40)  # Cap at 40 years
        
        return 0
    
    def calculate_education_score(self, text):
        """Calculate education score based on qualifications"""
        text_lower = text.lower()
        max_score = 0
        
        for keyword, score in self.education_keywords.items():
            if re.search(r'\b' + keyword + r'\b', text_lower):
                max_score = max(max_score, score)
        
        return max_score
    
    def calculate_similarity_score(self, resume_text, job_description, job_role):
        """Calculate similarity score using TF-IDF and Cosine Similarity"""
        # Combine job description with required skills for better matching
        role_skills = self.job_skills_database.get(job_role, {})
        all_role_skills = []
        for category in ['technical', 'soft', 'tools']:
            all_role_skills.extend(role_skills.get(category, []))
        
        # Create comprehensive job text
        job_text = f"{job_description} {' '.join(all_role_skills)}"
        
        if not job_text.strip():
            job_text = ' '.join(all_role_skills)
        
        # Prepare texts for TF-IDF
        processed_resume = self.preprocess_text(resume_text)
        processed_job = self.preprocess_text(job_text)
        
        try:
            # Fit TF-IDF vectorizer
            tfidf_matrix = self.tfidf_vectorizer.fit_transform([processed_resume, processed_job])
            
            # Calculate cosine similarity
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            
            return round(similarity * 100, 2)
        except Exception as e:
            return 0
    
    def identify_skill_gaps(self, found_skills, job_role):
        """Identify missing skills for the target job role"""
        role_skills = self.job_skills_database.get(job_role, {})
        skill_gaps = {
            'technical': [],
            'soft': [],
            'tools': []
        }
        
        found_skills_lower = {
            category: [s.lower() for s in skills]
            for category, skills in found_skills.items()
        }
        
        for category in ['technical', 'soft', 'tools']:
            required = role_skills.get(category, [])
            for skill in required:
                if skill.lower() not in found_skills_lower.get(category, []):
                    skill_gaps[category].append(skill)
        
        return skill_gaps
    
    def calculate_overall_score(self, similarity_score, skill_match_percentage, 
                                 education_score, experience_years):
        """Calculate overall resume score"""
        # Weighted scoring
        weights = {
            'similarity': 0.25,
            'skill_match': 0.35,
            'education': 0.15,
            'experience': 0.25
        }
        
        # Normalize experience score (cap at 10 years for max score)
        experience_score = min(experience_years * 10, 100)
        
        # Normalize education score to 0-100
        normalized_education = (education_score / 20) * 100
        
        overall = (
            similarity_score * weights['similarity'] +
            skill_match_percentage * weights['skill_match'] +
            normalized_education * weights['education'] +
            experience_score * weights['experience']
        )
        
        return round(overall, 2)
    
    def get_recommendations(self, skill_gaps, overall_score):
        """Generate recommendations for improvement"""
        recommendations = []
        
        # Skill-based recommendations
        if skill_gaps['technical']:
            top_tech = skill_gaps['technical'][:5]
            recommendations.append({
                'type': 'skills',
                'priority': 'high',
                'title': 'Technical Skills Gap',
                'description': f"Consider learning: {', '.join(top_tech)}",
                'action': 'Take online courses or certifications in these technologies.'
            })
        
        if skill_gaps['tools']:
            top_tools = skill_gaps['tools'][:3]
            recommendations.append({
                'type': 'tools',
                'priority': 'medium',
                'title': 'Tools Proficiency',
                'description': f"Gain experience with: {', '.join(top_tools)}",
                'action': 'Practice using these tools in personal or open-source projects.'
            })
        
        if skill_gaps['soft']:
            top_soft = skill_gaps['soft'][:3]
            recommendations.append({
                'type': 'soft_skills',
                'priority': 'medium',
                'title': 'Soft Skills Development',
                'description': f"Develop: {', '.join(top_soft)}",
                'action': 'Highlight these skills through examples in your resume.'
            })
        
        # Score-based recommendations
        if overall_score < 50:
            recommendations.append({
                'type': 'general',
                'priority': 'high',
                'title': 'Resume Enhancement',
                'description': 'Your resume needs significant improvement for this role.',
                'action': 'Consider gaining more relevant experience and certifications.'
            })
        elif overall_score < 70:
            recommendations.append({
                'type': 'general',
                'priority': 'medium',
                'title': 'Resume Optimization',
                'description': 'Your resume shows potential but could be stronger.',
                'action': 'Add more quantifiable achievements and relevant keywords.'
            })
        else:
            recommendations.append({
                'type': 'general',
                'priority': 'low',
                'title': 'Strong Candidate',
                'description': 'Your resume is well-suited for this role!',
                'action': 'Focus on interview preparation and networking.'
            })
        
        return recommendations
    
    def get_ats_tips(self, found_skills, skill_gaps):
        """Generate ATS optimization tips"""
        tips = []
        
        total_found = sum(len(skills) for skills in found_skills.values())
        total_gaps = sum(len(skills) for skills in skill_gaps.values())
        
        tips.append({
            'tip': 'Use Standard Section Headings',
            'description': 'Use common headings like "Experience", "Education", "Skills" for better ATS parsing.'
        })
        
        if total_gaps > total_found:
            tips.append({
                'tip': 'Add More Keywords',
                'description': 'Include more relevant keywords from the job description in your resume.'
            })
        
        tips.append({
            'tip': 'Avoid Graphics and Tables',
            'description': 'Use simple formatting as ATS systems may not parse complex layouts.'
        })
        
        tips.append({
            'tip': 'Use Standard File Formats',
            'description': 'Submit your resume in PDF or DOCX format for best compatibility.'
        })
        
        tips.append({
            'tip': 'Include Full Skill Names',
            'description': 'Write out acronyms at least once (e.g., "Machine Learning (ML)").'
        })
        
        return tips
    
    def analyze(self, filepath, job_role, job_description=''):
        """Main analysis function"""
        # Extract text from resume
        resume_text = self.extract_text(filepath)
        
        if not resume_text or len(resume_text.strip()) < 50:
            raise ValueError("Could not extract sufficient text from the resume")
        
        # Extract skills
        found_skills = self.extract_skills(resume_text)
        
        # Extract contact info
        contact_info = self.extract_contact_info(resume_text)
        
        # Calculate experience
        experience_years = self.calculate_experience_years(resume_text)
        
        # Calculate education score
        education_score = self.calculate_education_score(resume_text)
        
        # Calculate similarity with job
        similarity_score = self.calculate_similarity_score(resume_text, job_description, job_role)
        
        # Identify skill gaps
        skill_gaps = self.identify_skill_gaps(found_skills, job_role)
        
        # Calculate skill match percentage
        role_skills = self.job_skills_database.get(job_role, {})
        total_required = sum(len(skills) for skills in role_skills.values())
        total_found = sum(len(skills) for skills in found_skills.values())
        
        # Calculate matched skills count
        matched_count = 0
        for category in ['technical', 'soft', 'tools']:
            required = set(s.lower() for s in role_skills.get(category, []))
            found = set(s.lower() for s in found_skills.get(category, []))
            matched_count += len(required.intersection(found))
        
        skill_match_percentage = (matched_count / total_required * 100) if total_required > 0 else 0
        
        # Calculate overall score
        overall_score = self.calculate_overall_score(
            similarity_score, skill_match_percentage, education_score, experience_years
        )
        
        # Get recommendations
        recommendations = self.get_recommendations(skill_gaps, overall_score)
        
        # Get ATS tips
        ats_tips = self.get_ats_tips(found_skills, skill_gaps)
        
        # Determine candidate rating
        if overall_score >= 80:
            rating = 'Excellent'
            rating_color = 'success'
        elif overall_score >= 60:
            rating = 'Good'
            rating_color = 'info'
        elif overall_score >= 40:
            rating = 'Fair'
            rating_color = 'warning'
        else:
            rating = 'Needs Improvement'
            rating_color = 'danger'
        
        return {
            'success': True,
            'job_role': job_role,
            'scores': {
                'overall': overall_score,
                'similarity': similarity_score,
                'skill_match': round(skill_match_percentage, 2),
                'education': education_score,
                'experience_years': experience_years
            },
            'rating': rating,
            'rating_color': rating_color,
            'contact_info': contact_info,
            'found_skills': found_skills,
            'skill_gaps': skill_gaps,
            'matched_skills_count': matched_count,
            'total_required_skills': total_required,
            'total_found_skills': total_found,
            'recommendations': recommendations,
            'ats_tips': ats_tips,
            'resume_length': len(resume_text)
        }
    
    def get_job_roles(self):
        """Return available job roles"""
        return list(self.job_skills_database.keys())
    
    def get_skills_for_role(self, job_role):
        """Return required skills for a specific job role"""
        return self.job_skills_database.get(job_role, {})
