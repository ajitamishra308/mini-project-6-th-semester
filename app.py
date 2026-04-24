from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3, os, json, csv, re
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import numpy as np
import easyocr
from PIL import Image
import requests
from bs4 import BeautifulSoup
from docx import Document
from skills_database import (
    SKILLS_BY_FIELD, JOBS_DATABASE, 
    get_field_from_requirement, get_improvements_for_field
)

# Google OAuth imports
try:
    from requests_oauthlib import OAuth2Session
except:
    pass

app = Flask(__name__)
app.secret_key = "secret"
app.config['UPLOAD_FOLDER'] = 'resumes/'

# Create resumes folder if it doesn't exist
if not os.path.exists('resumes'):
    os.makedirs('resumes')

conn = sqlite3.connect('database.db', check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS users(username TEXT, gmail TEXT PRIMARY KEY, password TEXT, role TEXT)")
conn.commit()

# Google OAuth Configuration
GOOGLE_CLIENT_ID = os.getenv('GOOGLE_CLIENT_ID', 'YOUR_GOOGLE_CLIENT_ID')
GOOGLE_CLIENT_SECRET = os.getenv('GOOGLE_CLIENT_SECRET', 'YOUR_GOOGLE_CLIENT_SECRET')
GOOGLE_REDIRECT_URI = 'http://localhost:5000/auth/google/callback'
SCOPES = ['https://www.googleapis.com/auth/userinfo.profile', 'https://www.googleapis.com/auth/userinfo.email']

# Paths
TRAINING_DATASET_PATH = os.path.join('data', 'resume_job_pairs.csv')

# Initialize OCR reader (lazy load)
ocr_reader = None

def validate_email(email):
    """Validate email format - must have user@domain.extension (e.g., user@gmail.com)"""
    # Email regex pattern: ensures proper format with @ and domain extension
    # Examples: user@gmail.com ✓, user@yahoo.co.uk ✓, user@gmail ✗, user@gmail.c ✗
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(email_pattern, email.strip().lower()))

def get_ocr_reader():
    global ocr_reader
    if ocr_reader is None:
        try:
            print("Initializing EasyOCR reader...")
            ocr_reader = easyocr.Reader(['en'], gpu=False)
            print("EasyOCR initialized successfully")
        except Exception as e:
            print(f"Failed to initialize EasyOCR: {str(e)}")
            ocr_reader = False
    return ocr_reader

def extract_text_from_url(url):
    """Extract text from URL/link"""
    try:
        response = requests.get(url, timeout=10)
        soup = BeautifulSoup(response.content, 'html.parser')
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        text = soup.get_text()
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        return text[:5000]  # Limit length
    except:
        return ""

def extract_text(path):
    """Extract text from file (PDF, Image, Word doc) with better error handling"""
    text = ""
    
    try:
        # Check if it's a URL
        if isinstance(path, str) and (path.startswith('http://') or path.startswith('https://')):
            return extract_text_from_url(path)
        
        # Check if file exists
        if not os.path.exists(path):
            print(f"ERROR: File not found: {path}")
            return ""
        
        file_size = os.path.getsize(path)
        print(f"File exists, size: {file_size} bytes")
        
        # Try PDF
        if path.lower().endswith('.pdf'):
            try:
                print("Attempting PDF extraction...")
                reader = PdfReader(path)
                if len(reader.pages) > 0:
                    for p in reader.pages:
                        try:
                            page_text = p.extract_text()
                            if page_text:
                                text += page_text + " "
                        except:
                            continue
                if text.strip():
                    print(f"PDF extracted successfully: {len(text)} characters")
                    return text
            except Exception as e:
                print(f"PDF extraction failed: {str(e)}")
        
        # Try Word document
        if path.lower().endswith('.docx'):
            try:
                print("Attempting DOCX extraction...")
                doc = Document(path)
                if doc.paragraphs:
                    for para in doc.paragraphs:
                        if para.text.strip():
                            text += para.text + " "
                if text.strip():
                    print(f"DOCX extracted successfully: {len(text)} characters")
                    return text
            except Exception as e:
                print(f"DOCX extraction failed: {str(e)}")
        
        # Try image OCR
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff']
        if any(path.lower().endswith(ext) for ext in image_extensions):
            try:
                print("Attempting Image OCR extraction...")
                from PIL import Image as PILImage
                img = PILImage.open(path)
                print(f"Image opened successfully: {img.size}")
                
                # Try easyocr if available
                try:
                    reader = get_ocr_reader()
                    if reader and reader != False:
                        result = reader.readtext(img)
                        if result:
                            text = '\n'.join([item[1] for item in result if item[1] and len(item) > 1])
                            if text.strip():
                                print(f"OCR extracted successfully: {len(text)} characters")
                                return text
                except Exception as e:
                    print(f"EasyOCR failed: {str(e)}")
                
                # If easyocr not working, try pytesseract as fallback
                try:
                    print("Trying pytesseract as fallback...")
                    import pytesseract
                    text = pytesseract.image_to_string(img)
                    if text.strip():
                        print(f"Pytesseract extracted: {len(text)} characters")
                        return text
                except:
                    print("Pytesseract not available")
                    
            except Exception as e:
                print(f"Image extraction failed: {str(e)}")
        
        if text.strip():
            return text
        
        print(f"No text extracted from file. Trying generic reader...")
        # Try to read as text file
        try:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                text = f.read()
                if text.strip():
                    return text
        except:
            pass
        
        print(f"Failed to extract any text from file")
        return ""
        
    except Exception as e:
        print(f"General extract_text error: {str(e)}")
        import traceback
        traceback.print_exc()
        return ""

def check_ats_friendliness(text, file_path=None):
    """Check if resume is ATS friendly based on format and content"""
    ats_friendly = True
    reasons = []
    
    # Check file format
    if file_path:
        file_ext = file_path.lower().split('.')[-1] if '.' in file_path else ''
        if file_ext in ['jpg', 'jpeg', 'png', 'bmp', 'gif', 'tiff']:
            ats_friendly = False
            reasons.append("Image format detected - ATS systems prefer PDF or Word documents")
        elif file_ext not in ['pdf', 'docx', 'doc']:
            reasons.append("Consider using PDF or Word format for better ATS compatibility")
    
    # Check for standard resume sections
    text_lower = text.lower()
    standard_sections = ['contact', 'summary', 'experience', 'education', 'skills', 'projects']
    found_sections = 0
    
    for section in standard_sections:
        if section in text_lower:
            found_sections += 1
    
    if found_sections < 3:
        ats_friendly = False
        reasons.append("Resume may be missing standard sections (Contact, Summary, Experience, Education, Skills)")
    
    # Check for keyword optimization (basic check)
    if len(text.split()) < 100:
        reasons.append("Resume appears short - consider adding more detailed content")
    
    # Check for common ATS issues
    if '•' in text or '●' in text:
        reasons.append("Bullet points detected - ensure they are properly formatted")
    
    return ats_friendly, reasons

def get_skills(text):
    """Extract skills from text by matching against all available skills from SKILLS_BY_FIELD."""
    # Collect all unique skills from all fields and roles
    all_skills = set()
    for field, roles in SKILLS_BY_FIELD.items():
        for role_skills in roles.values():
            all_skills.update(role_skills)

    # Add explicit generic skills
    generic_skills = [
        "python", "java", "html", "css", "javascript", "react", "sql", "machine learning", "data analysis",
        "c++", "node.js", "django", "flask", "aws", "docker", "kubernetes", "git", "tensorflow", "pytorch",
        "pandas", "numpy", "firebase", "mongodb", "postgresql", "mysql", "rest api", "graphql", "vue.js", "angular",
        "typescript", "kotlin", "swift", "android", "ios", "ui design", "ux design", "figma", "adobe", "excel",
        "powerpoint", "analytics", "tableau", "power bi", "agile", "scrum", "jira", "linux", "windows", "macos",
        "networking", "cybersecurity", "devops", "ci/cd", "jenkins", "selenium", "testing", "junit", "management",
        "leadership", "communication", "problem solving", "teamwork"
    ]
    all_skills.update(generic_skills)

    # Synonyms and equivalent terms
    synonyms = {
        "ai": "machine learning",
        "ml": "machine learning",
        "web development": "web development",
        "frontend": "frontend developer",
        "backend": "backend developer",
        "fullstack": "fullstack developer",
        "data analysis": "data analysis",
        "devops": "devops"
    }

    import re
    text_lower = text.lower()

    found_skills = set()
    for skill in all_skills:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, text_lower):
            found_skills.add(skill)

    for key, skill in synonyms.items():
        if re.search(r"\b" + re.escape(key) + r"\b", text_lower):
            found_skills.add(skill)

    # Add noun/verb variants and simple keyword presence checks
    if "analysis" in text_lower and "data analysis" not in found_skills:
        found_skills.add("data analysis")
    if "machine learning" in text_lower and "machine learning" not in found_skills:
        found_skills.add("machine learning")
    if "deep learning" in text_lower:
        found_skills.add("machine learning")

    return sorted(found_skills)

def get_required_skills_for_role(job_requirement):
    """Extract required skills based on job role and field"""
    # Detect the field from job requirement
    field = get_field_from_requirement(job_requirement)
    job_text = job_requirement.lower()
    
    print(f"DEBUG - Detected field: {field}")
    
    # Get all roles in this field
    field_roles = SKILLS_BY_FIELD.get(field, {})
    
    if not field_roles:
        print(f"DEBUG - No roles found for field: {field}, using fallback")
        fallback_skills = get_skills(job_requirement)
        return fallback_skills if fallback_skills else ['communication', 'teamwork', 'problem solving']
    
    # Find matching role within this field
    best_match_skills = []
    for role_name, role_skills in field_roles.items():
        # Check if this role name appears in job requirement
        if role_name.lower() in job_text:
            print(f"DEBUG - Found exact role match: {role_name}")
            best_match_skills = role_skills
            break
    
    # If no exact role match, return all skills for this field (union of all roles)
    if not best_match_skills:
        all_skills = set()
        for role_skills in field_roles.values():
            all_skills.update(role_skills)
        best_match_skills = list(all_skills)
        print(f"DEBUG - No exact role match, returning all field skills: {len(best_match_skills)} skills")
    
    return best_match_skills if best_match_skills else ['communication', 'teamwork', 'problem solving']

def get_field_specific_jobs(field, resume_skills, limit=5):
    """Get field-specific job recommendations based on matched skills"""
    jobs = JOBS_DATABASE.get(field, [])
    
    if not jobs:
        return []
    
    # Score each job based on skill match
    scored_jobs = []
    for job in jobs:
        job_skills = job.get('skills', [])
        matched = len(set(resume_skills).intersection(set(job_skills)))
        score = (matched / len(job_skills)) * 100 if job_skills else 0
        
        scored_jobs.append({
            **job,
            'match_score': round(score, 1),
            'matched_skills_count': matched,
            'total_skills': len(job_skills)
        })
    
    # Sort by match score and return top jobs
    scored_jobs.sort(key=lambda x: x['match_score'], reverse=True)
    return scored_jobs[:limit]


def load_training_dataset(path):
    """Load a resume-job training dataset from a CSV file."""
    if not os.path.exists(path):
        return []

    dataset = []
    try:
        with open(path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            if reader.fieldnames is None:
                return []

            for row in reader:
                resume = row.get('resume') or row.get('resume_text') or row.get('resume_description')
                job = row.get('job') or row.get('job_description') or row.get('job_desc')
                label = row.get('label')
                if resume is None or job is None or label is None:
                    continue
                try:
                    label_value = int(label)
                except ValueError:
                    continue

                dataset.append({
                    'resume': resume.strip(),
                    'job': job.strip(),
                    'label': 1 if label_value == 1 else 0
                })
    except Exception as e:
        print(f"Error loading training dataset: {e}")
        return []

    return dataset


# ===== MACHINE LEARNING MODELS =====

# Global ML model variables
rf_classifier = None
nn_model = None
scaler = None

def generate_training_data():
    """Generate training data for ML models, using a real dataset if available."""
    training_data = []
    labels = []  # 1 = good fit, 0 = poor fit

    # Prefer a real dataset if available
    dataset_pairs = load_training_dataset(TRAINING_DATASET_PATH)
    if dataset_pairs:
        print(f"Using real training dataset: {TRAINING_DATASET_PATH} ({len(dataset_pairs)} rows)")
        sample_pairs = dataset_pairs
    else:
        print("Real training dataset not found, using synthetic sample pairs")
        sample_pairs = [
        # Good fits (label = 1)
        {
            'resume': 'Python developer with 3 years experience in Django, Flask, SQL, JavaScript, React',
            'job': 'Python Backend Developer needed with Django, Flask, SQL database experience',
            'label': 1
        },
        {
            'resume': 'Data Scientist skilled in Python, Machine Learning, TensorFlow, Pandas, NumPy',
            'job': 'ML Engineer position requiring Python, TensorFlow, Machine Learning expertise',
            'label': 1
        },
        {
            'resume': 'Mechanical Engineer with AutoCAD, SolidWorks, ANSYS, MATLAB experience',
            'job': 'Design Engineer role needing CAD software and analysis tools',
            'label': 1
        },
        {
            'resume': 'Web Developer proficient in HTML, CSS, JavaScript, React, Node.js',
            'job': 'Frontend Developer position with React and JavaScript requirements',
            'label': 1
        },
        {
            'resume': 'DevOps Engineer experience with AWS, Docker, Kubernetes, Jenkins, CI/CD pipelines',
            'job': 'DevOps role requiring Docker, Kubernetes and CI/CD automation',
            'label': 1
        },
        {
            'resume': 'Backend developer with Node.js, Express, MongoDB, PostgreSQL and REST API design',
            'job': 'Backend developer opening needing Node.js, API design, and database knowledge',
            'label': 1
        },
        {
            'resume': 'UI/UX Designer comfortable with Figma, Adobe XD, wireframes, and user research',
            'job': 'UX Designer position requiring Figma, prototyping, and usability testing',
            'label': 1
        },
        {
            'resume': 'Data Analyst with Excel, SQL, Power BI, Tableau, and strong analytics skills',
            'job': 'Business Intelligence Analyst position requiring SQL and Power BI',
            'label': 1
        },

        # Moderate fits (label = 1, lower confidence)
        {
            'resume': 'Junior software engineer familiar with Java, Spring, and REST services',
            'job': 'Java Developer role needing Spring and backend service development',
            'label': 1
        },
        {
            'resume': 'Quality assurance tester experienced with Selenium, unit tests, and automation',
            'job': 'QA Automation Engineer position requiring Selenium and test frameworks',
            'label': 1
        },

        # Poor fits (label = 0)
        {
            'resume': 'Marketing specialist with content writing and social media experience',
            'job': 'Software Engineer position requiring Python and Java programming',
            'label': 0
        },
        {
            'resume': 'Graphic Designer with Photoshop, Illustrator, Figma skills',
            'job': 'Data Analyst role needing SQL, Python, and statistics knowledge',
            'label': 0
        },
        {
            'resume': 'HR Manager with recruitment and employee relations experience',
            'job': 'DevOps Engineer position requiring AWS, Docker, Kubernetes',
            'label': 0
        },
        {
            'resume': 'Sales representative with customer service and negotiation skills',
            'job': 'Chemical Engineer role needing process design and safety knowledge',
            'label': 0
        },
        {
            'resume': 'Customer support officer focusing on calls and ticket resolution',
            'job': 'Network Engineer role requiring Cisco, routing, switching, and network security',
            'label': 0
        },
        {
            'resume': 'Operations manager experienced in logistics and vendor management',
            'job': 'Mobile app developer job requiring Android, Kotlin, and UI design skills',
            'label': 0
        },
    ]

    for pair in sample_pairs:
        # Calculate features
        resume_skills = get_skills(pair['resume'])
        job_skills = get_required_skills_for_role(pair['job'])

        # TF-IDF similarity
        try:
            vectorizer = TfidfVectorizer(max_features=50)
            tfidf_matrix = vectorizer.fit_transform([pair['resume'], pair['job']])
            tfidf_sim = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])[0][0] * 100
        except:
            tfidf_sim = 0

        # Skill-based features
        skill_match_count = len(set(resume_skills).intersection(set(job_skills)))
        skill_match_ratio = (skill_match_count / len(job_skills)) * 100 if job_skills else 0

        # Text length features
        resume_length = len(pair['resume'].split())
        job_length = len(pair['job'].split())

        # Create feature vector
        features = [
            tfidf_sim,                    # TF-IDF similarity score
            skill_match_ratio,           # Skill match percentage
            skill_match_count,           # Number of matching skills
            len(resume_skills),          # Total skills in resume
            len(job_skills),             # Total skills required
            resume_length,               # Resume text length
            job_length,                  # Job text length
            abs(resume_length - job_length),  # Text length difference
        ]

        training_data.append(features)
        labels.append(pair['label'])

    return np.array(training_data), np.array(labels)

def initialize_ml_models():
    """Initialize and train ML models"""
    global rf_classifier, nn_model, scaler

    try:
        print("Initializing ML models...")

        # Generate training data
        X, y = generate_training_data()

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)

        # ===== RANDOM FOREST CLASSIFIER =====
        rf_classifier = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        rf_classifier.fit(X_train_scaled, y_train)

        # Test accuracy
        rf_accuracy = rf_classifier.score(X_test_scaled, y_test)
        print(f"Random Forest Accuracy: {rf_accuracy:.2f}")

        # ===== NEURAL NETWORK (MLP Classifier) =====
        # Adjusted Neural Network hyperparameters to reduce overfitting
        nn_model = MLPClassifier(
            hidden_layer_sizes=(32, 16),  # Reduced number of layers and neurons
            activation='relu',
            solver='adam',
            alpha=0.001,  # Increased regularization strength
            batch_size='auto',
            learning_rate='constant',
            learning_rate_init=0.001,
            max_iter=500,  # Reduced maximum iterations
            random_state=42,
            early_stopping=True,
            validation_fraction=0.2,
            n_iter_no_change=10
        )
        
        nn_model.fit(X_train_scaled, y_train)

        # Test neural network
        nn_accuracy = nn_model.score(X_test_scaled, y_test)
        print(f"Neural Network Accuracy: {nn_accuracy:.2f}")

        print("ML models initialized successfully!")

    except Exception as e:
        print(f"Error initializing ML models: {str(e)}")
        rf_classifier = None
        nn_model = None
        scaler = None

def predict_job_fit_with_ml(resume_text, job_requirement):
    """Use ML models to predict job fit probability"""
    global rf_classifier, nn_model, scaler

    if not rf_classifier or not nn_model or not scaler:
        return None, None

    try:
        # Extract features (same as training)
        resume_skills = get_skills(resume_text)
        job_skills = get_required_skills_for_role(job_requirement)

        # TF-IDF similarity
        try:
            vectorizer = TfidfVectorizer(max_features=50)
            tfidf_matrix = vectorizer.fit_transform([resume_text, job_requirement])
            tfidf_sim = cosine_similarity(tfidf_matrix[0], tfidf_matrix[1])[0][0] * 100
        except:
            tfidf_sim = 0

        # Skill-based features
        skill_match_count = len(set(resume_skills).intersection(set(job_skills)))
        skill_match_ratio = (skill_match_count / len(job_skills)) * 100 if job_skills else 0

        # Text length features
        resume_length = len(resume_text.split())
        job_length = len(job_requirement.split())

        # Create feature vector
        features = np.array([[
            tfidf_sim,                    # TF-IDF similarity score
            skill_match_ratio,           # Skill match percentage
            skill_match_count,           # Number of matching skills
            len(resume_skills),          # Total skills in resume
            len(job_skills),             # Total skills required
            resume_length,               # Resume text length
            job_length,                  # Job text length
            abs(resume_length - job_length),  # Text length difference
        ]])

        # Scale features
        features_scaled = scaler.transform(features)

        # Get predictions
        rf_prediction = rf_classifier.predict_proba(features_scaled)[0][1] * 100  # Probability of good fit
        nn_prediction = nn_model.predict_proba(features_scaled)[0][1] * 100  # Neural network prediction

        # Debug info: feature vector and predictions
        print("DEBUG - ML features:", {
            'tfidf_sim': tfidf_sim,
            'skill_match_ratio': skill_match_ratio,
            'skill_match_count': skill_match_count,
            'resume_skill_count': len(resume_skills),
            'job_skill_count': len(job_skills),
            'resume_length': resume_length,
            'job_length': job_length,
            'length_diff': abs(resume_length - job_length)
        })
        print("DEBUG - Predictions: RF=", round(rf_prediction, 2), " NN=", round(nn_prediction, 2), "skills=", resume_skills, "job_skills=", job_skills)

        return round(rf_prediction, 2), round(nn_prediction, 2)

    except Exception as e:
        print(f"Error in ML prediction: {str(e)}")
        return None, None

# Initialize ML models when module loads
initialize_ml_models()

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    username = request.form['username'].strip()
    gmail = request.form['gmail'].strip().lower()
    password = request.form['password']
    role = request.form['role']
    
    # Validate username
    if not username or len(username) < 2:
        return render_template('login.html', error='❌ Username must be at least 2 characters long!', error_type='register')
    
    # Validate gmail format - must have proper email format with domain extension
    if not validate_email(gmail):
        return render_template('login.html', error='❌ Please enter a valid email address (e.g., user@gmail.com)!', error_type='register')
    
    # Gmail must be unique
    cur.execute("SELECT * FROM users WHERE gmail=?", (gmail,))
    if cur.fetchone():
        return render_template('login.html', error=f'❌ Gmail "{gmail}" is already registered! Please use a different Gmail.', error_type='register')
    
    # Check if password is empty
    if not password or len(password) < 3:
        return render_template('login.html', error='❌ Password must be at least 3 characters long!', error_type='register')
    
    # Register new user
    try:
        cur.execute("INSERT INTO users VALUES (?,?,?,?)",
                    (username, gmail, password, role))
        conn.commit()
        return render_template('login.html', success=f'✓ Account created!\nUsername: {username}\nGmail: {gmail}\nNow login with your credentials.', success_type='register')
    except Exception as e:
        return render_template('login.html', error=f'❌ Error during registration: {str(e)}', error_type='register')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username'].strip()
    password = request.form['password']
    role = request.form['role']
    
    # Check if user exists with matching credentials (search by username)
    cur.execute("SELECT * FROM users WHERE username=? AND password=? AND role=?",
                (username, password, role))
    user = cur.fetchone()
    
    if user:
        session['role'] = role
        session['username'] = username
        session['gmail'] = user[1]  # Store gmail from database
        return redirect('/student' if role == 'student' else '/hr')
    else:
        # Check if username exists
        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        existing_user = cur.fetchone()
        if existing_user:
            # Username exists, check if role matches
            if existing_user[3] != role:
                return render_template('login.html', error=f'❌ Username "{username}" is registered as {existing_user[3].upper()}, not {role.upper()}!', error_type='login')
            else:
                return render_template('login.html', error='❌ Incorrect password!', error_type='login')
        else:
            return render_template('login.html', error='❌ Username not found! Please register first.', error_type='login')

@app.route('/auth/google')
def google_login():
    """Start Google OAuth flow"""
    try:
        if GOOGLE_CLIENT_ID == 'YOUR_GOOGLE_CLIENT_ID' or not GOOGLE_CLIENT_SECRET:
            return render_template('login.html', error='❌ Google OAuth not configured. Please check GOOGLE_OAUTH_SETUP.md for instructions.', error_type='login', show_google_error=True)
        
        google = OAuth2Session(GOOGLE_CLIENT_ID, scope=SCOPES, redirect_uri=GOOGLE_REDIRECT_URI)
        authorization_url, state = google.authorization_url(
            'https://accounts.google.com/o/oauth2/auth',
            access_type='offline',
            prompt='consent'
        )
        
        session['oauth_state'] = state
        return redirect(authorization_url)
    except Exception as e:
        print(f"Google OAuth Error: {str(e)}")
        return render_template('login.html', error=f'❌ Google login error: {str(e)}', error_type='login', show_google_error=True)

@app.route('/auth/google/callback')
def google_callback():
    """Handle Google OAuth callback"""
    try:
        if GOOGLE_CLIENT_ID == 'YOUR_GOOGLE_CLIENT_ID' or not GOOGLE_CLIENT_SECRET:
            return render_template('login.html', error='❌ Google OAuth not configured.', error_type='login')
        
        google = OAuth2Session(GOOGLE_CLIENT_ID, state=session.get('oauth_state'), redirect_uri=GOOGLE_REDIRECT_URI)
        token = google.fetch_token(
            'https://oauth2.googleapis.com/token',
            client_secret=GOOGLE_CLIENT_SECRET,
            authorization_response=request.url
        )
        
        # Get user info
        user_info = google.get('https://www.googleapis.com/oauth2/v1/userinfo').json()
        
        email = user_info.get('email')
        name = user_info.get('name', email.split('@')[0])
        
        # Check if user exists
        cur.execute("SELECT * FROM users WHERE gmail=?", (email,))
        user = cur.fetchone()
        
        if user:
            # Existing user - auto login
            session['role'] = user[3]  # role
            session['username'] = user[0]  # username
            session['gmail'] = email
            return redirect('/student' if user[3] == 'student' else '/hr')
        else:
            # New user - store temporarily and redirect to role selection
            session['google_email'] = email
            session['google_name'] = name
            return render_template('login.html', 
                                 google_user=True,
                                 google_name=name,
                                 google_email=email,
                                 message='👤 Select your role to complete signup')
    
    except Exception as e:
        print(f"Google Callback Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return render_template('login.html', error=f'❌ Authentication failed: {str(e)}', error_type='login')

@app.route('/auth/google/register', methods=['POST'])
def google_register():
    """Complete registration for Google users"""
    try:
        email = session.get('google_email')
        name = session.get('google_name')
        role = request.form.get('role', 'student')
        
        if not email or not name:
            return render_template('login.html', error='❌ Session expired. Please try again.', error_type='login')
        
        # Create user account
        cur.execute("INSERT INTO users(username, gmail, password, role) VALUES(?, ?, ?, ?)",
                   (name, email, 'google_oauth', role))
        conn.commit()
        
        # Auto login
        session['role'] = role
        session['username'] = name
        session['gmail'] = email
        
        # Clean up temporary session data
        session.pop('google_email', None)
        session.pop('google_name', None)
        
        return redirect('/student' if role == 'student' else '/hr')
    
    except Exception as e:
        print(f"Google Register Error: {str(e)}")
        return render_template('login.html', error=f'❌ Error: {str(e)}', error_type='login')

@app.route('/student')
def student():
    return render_template('student_dashboard.html')

@app.route('/student_dashboard')
def student_dashboard():
    return render_template('student_dashboard.html')

@app.route('/student_analyze', methods=['POST'])
def student_analyze():
    text = ""
    job_requirement = request.form.get('job_requirement', '').strip()
    
    try:
        # Job requirement is mandatory
        if not job_requirement:
            return render_template('student_dashboard.html', error='Please enter the job requirement!')
        
        # Check if URL is provided
        resume_url = request.form.get('resume_url', '').strip()
        if resume_url:
            print(f"Extracting from URL: {resume_url}")
            text = extract_text(resume_url)
            if not text:
                return render_template('student_dashboard.html', error='Could not read the resume from URL. Try uploading a file instead.')
        else:
            # Use file upload
            if 'resume' not in request.files:
                return render_template('student_dashboard.html', error='Please upload a resume file!')
            
            file = request.files['resume']
            if file.filename == '':
                return render_template('student_dashboard.html', error='Please select a file!')
            
            # Create resumes folder if it doesn't exist
            if not os.path.exists('resumes'):
                os.makedirs('resumes')
            
            path = os.path.join("resumes", file.filename)
            print(f"Saving file to: {path}")
            file.save(path)
            
            # Wait a moment for file to be written
            import time
            time.sleep(0.5)
            
            print(f"Extracting text from: {path}")
            print(f"File exists: {os.path.exists(path)}")
            print(f"File size: {os.path.getsize(path) if os.path.exists(path) else 0}")
            text = extract_text(path)
            print(f"Extracted text length: {len(text)}")
            print(f"Extracted text (first 100 chars): {text[:100]}")
        
        if not text or len(text.strip()) < 10:
            error_msg = 'Could not extract text from your resume. '
            if text:
                error_msg += f'(Got {len(text)} characters, need at least 10). '
            error_msg += 'Try uploading a PDF, Word document, or clear image (JPG/PNG). Make sure the file is not corrupted.'
            return render_template('student_dashboard.html', error=error_msg)
        
        # Extract skills from resume and job
        skills = get_skills(text)
        print(f"DEBUG - get_skills returned: {skills}")
        
        # Use role-based skill extraction (more intelligent)
        job_skills = get_required_skills_for_role(job_requirement)
        print(f"DEBUG - get_required_skills_for_role returned: {job_skills}")
        print(f"DEBUG - job_skills type: {type(job_skills)}, is None: {job_skills is None}, is empty: {len(job_skills) if job_skills else 'N/A'}")
        
        if not job_skills:
            print(f"WARNING - job_skills is empty or None, falling back to get_skills")
            job_skills = get_skills(job_requirement)
            print(f"DEBUG - After fallback, job_skills: {job_skills}")
        
        # Find missing skills
        missing = list(set(job_skills) - set(skills))
        
        # Calculate matched skills count FIRST
        matched_skills_count = len(set(skills).intersection(set(job_skills)))
        
        # Calculate match score using COMBINATION of TF-IDF + Skill Matching
        try:
            # TF-IDF similarity score (0-100)
            v = TfidfVectorizer(max_features=100).fit_transform([text, job_requirement])
            tfidf_score = cosine_similarity(v[0], v[1])[0][0] * 100
            tfidf_score = max(0, min(100, tfidf_score))
        except:
            tfidf_score = 0
        
        # Skill-based score (0-100)
        if job_skills and len(job_skills) > 0:
            skill_match_score = (matched_skills_count / len(job_skills)) * 100
        else:
            skill_match_score = 0
        
        # HYBRID SCORE: 40% TF-IDF + 60% Skill Matching (skill matching is more important)
        score = (tfidf_score * 0.4) + (skill_match_score * 0.6)
        score = max(0, min(100, score))  # Keep between 0-100
        
        # Extract job title from job requirement
        job_title = job_requirement.split('\n')[0][:60] if job_requirement else "Job Position"
        
        # Get field and field-specific suggestions
        field = get_field_from_requirement(job_requirement)
        suggestions = get_improvements_for_field(field)
        
        # Get field-specific job recommendations
        field_jobs = get_field_specific_jobs(field, skills, limit=5)

        # ===== ATS FRIENDLINESS CHECK =====
        file_path = request.files.get('resume').filename if 'resume' in request.files and request.files['resume'].filename else None
        ats_friendly, ats_reasons = check_ats_friendliness(text, file_path)

        print(f"DEBUG - Score: {round(score, 2)}")
        print(f"DEBUG - Skills found: {len(skills)} - {skills[:5]}")
        print(f"DEBUG - Job skills required: {len(job_skills)} - {job_skills[:5]}")
        print(f"DEBUG - Field detected: {field}")
        print(f"DEBUG - ATS Friendly: {ats_friendly}")
        if ats_reasons:
            print(f"DEBUG - ATS Issues: {ats_reasons}")
        
        return render_template("student_dashboard.html",
                               score=round(score, 2),
                               skills=skills,
                               missing=missing,
                               suggestions=suggestions,
                               job_requirement=job_requirement,
                               job_title=job_title,
                               matched_skills=matched_skills_count,
                               field=field,
                               recommended_jobs=field_jobs,
                               ats_friendly=ats_friendly,
                               ats_reasons=ats_reasons)
    except Exception as e:
        print(f"Error in student_analyze: {str(e)}")
        import traceback
        traceback.print_exc()
        return render_template('student_dashboard.html', error=f'Error: {str(e)}')

@app.route('/hr')
def hr():
    return render_template('hr_dashboard.html')

@app.route('/hr_analyze', methods=['POST'])
def hr_analyze():
    files = request.files.getlist('resumes')
    resume_urls = request.form.get('resume_urls', '').strip()
    job = request.form['job']
    results = []

    try:
        # Extract required skills from job description (using role-based extraction for better accuracy)
        required_skills = get_required_skills_for_role(job)
        print(f"DEBUG - HR: Job = {job}")
        print(f"DEBUG - HR: Required skills = {required_skills}")
        
        # Process file uploads
        for f in files:
            if f.filename:
                path = os.path.join("resumes", f.filename)
                f.save(path)
                text = extract_text(path)
                
                if text:
                    # Extract skills from resume
                    resume_skills = get_skills(text)
                    
                    # Calculate skill-based match score
                    if required_skills:
                        # Percentage of required skills found in resume
                        matching_skills = set(resume_skills).intersection(set(required_skills))
                        skill_match_score = (len(matching_skills) / len(required_skills)) * 100
                    else:
                        skill_match_score = 0
                    
                    # Use TF-IDF as secondary score
                    try:
                        v = TfidfVectorizer().fit_transform([text, job])
                        tfidf_score = cosine_similarity(v[0], v[1])[0][0] * 100
                    except:
                        tfidf_score = 0
                    
                    # Get ML prediction (Random Forest only)
                    rf_prediction, _ = predict_job_fit_with_ml(text, job)
                    # Combine scores: 70% skill match + 10% TF-IDF + 20% RF for comprehensive scoring
                    final_score = (skill_match_score * 0.7) + (tfidf_score * 0.1) + (rf_prediction * 0.2)
                    print(f"DEBUG - HR: {f.filename} -> Skill Match: {skill_match_score:.2f}%, TF-IDF: {tfidf_score:.2f}%, RF: {rf_prediction:.2f}%, Final: {final_score:.2f}%")
                    results.append({
                        "name": f.filename, 
                        "score": round(final_score, 2),
                        "skills": resume_skills,
                        "type": "file"
                    })
        
        # Process URLs
        if resume_urls:
            urls = [url.strip() for url in resume_urls.split('\n') if url.strip()]
            for i, url in enumerate(urls):
                text = extract_text(url)
                if text:
                    # Extract skills from resume
                    resume_skills = get_skills(text)
                    
                    # Calculate skill-based match score
                    if required_skills:
                        matching_skills = set(resume_skills).intersection(set(required_skills))
                        skill_match_score = (len(matching_skills) / len(required_skills)) * 100
                    else:
                        skill_match_score = 0
                    
                    # Use TF-IDF as secondary score
                    try:
                        v = TfidfVectorizer().fit_transform([text, job])
                        tfidf_score = cosine_similarity(v[0], v[1])[0][0] * 100
                    except:
                        tfidf_score = 0
                    
                    # Get ML prediction (Random Forest only)
                    rf_prediction, _ = predict_job_fit_with_ml(text, job)
                    # Combine scores: 70% skill match + 10% TF-IDF + 20% RF for comprehensive scoring
                    final_score = (skill_match_score * 0.7) + (tfidf_score * 0.1) + (rf_prediction * 0.2)
                    print(f"DEBUG - HR: URL {i+1} -> Skill Match: {skill_match_score:.2f}%, TF-IDF: {tfidf_score:.2f}%, RF: {rf_prediction:.2f}%, Final: {final_score:.2f}%")
                    results.append({
                        "name": f"URL {i+1}: {url[:50]}...", 
                        "score": round(final_score, 2),
                        "skills": resume_skills,
                        "type": "url"
                    })

        # Sort and get top 10
        results = sorted(results, key=lambda x: x["score"], reverse=True)[:10]
        total_resumes = len(request.files.getlist('resumes')) + len(resume_urls.split('\n') if resume_urls else [])
        
        return render_template("hr_dashboard.html", results=results, total_resumes=total_resumes, job_desc=job)
    except Exception as e:
        print(f"DEBUG - HR Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return render_template("hr_dashboard.html", error=f'Error processing: {str(e)}')

if __name__ == "__main__":
    app.run(debug=True)
