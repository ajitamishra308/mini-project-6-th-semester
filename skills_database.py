# Comprehensive Skills Database for Multiple Fields
# Each field has role-specific skills

SKILLS_BY_FIELD = {
    # ENGINEERING FIELD
    'mechanical': {
        'mechanical engineer': ['autocad', 'solidworks', 'catia', 'ansys', 'matlab', 'thermodynamics', 'mechanics', 'cfd', 'finite element', 'design', 'drawings', 'manufacturing', 'materials science', 'problem solving', 'teamwork', 'communication'],
        'design engineer': ['cad', 'autocad', 'solidworks', 'prototyping', 'design thinking', 'materials', '3d printing', 'drawing', 'simulation', 'problem solving'],
        'manufacturing engineer': ['manufacturing', 'lean', 'six sigma', 'quality control', 'cad', 'production', 'materials', 'problem solving', 'leadership'],
    },
    'civil': {
        'civil engineer': ['autocad', 'staad', 'revit', 'civil 3d', 'structural analysis', 'surveying', 'construction', 'materials', 'drawing', 'calculations', 'teamwork', 'project management', 'communication'],
        'structural engineer': ['staad', 'revit', 'autocad', 'structural analysis', 'calculations', 'concrete', 'steel', 'design', 'drawing', 'problem solving'],
        'site engineer': ['surveying', 'autocad', 'construction', 'site management', 'coordination', 'drawing', 'communication', 'leadership'],
    },
    'electrical': {
        'electrical engineer': ['autocad', 'matlab', 'circuit design', 'power systems', 'electrical machines', 'relay', 'plc', 'automation', 'drawing', 'calculations', 'problem solving', 'teamwork'],
        'electronics engineer': ['circuit design', 'pcb design', 'microcontrollers', 'embedded systems', 'arduino', 'raspberry pi', 'programming', 'simulation', 'problem solving'],
        'power systems engineer': ['power systems', 'relay coordination', 'load flow', 'fault analysis', 'calculations', 'matlab', 'communication'],
    },
    'chemical': {
        'chemical engineer': ['process design', 'material balance', 'energy balance', 'reactor design', 'heat transfer', 'mass transfer', 'thermodynamics', 'calculations', 'problem solving', 'teamwork', 'safety'],
        'process engineer': ['process optimization', 'material balance', 'calculations', 'problem solving', 'safety', 'quality control', 'communication'],
    },
    'bioprocess': {
        'bioprocess engineer': ['cell culture', 'fermentation', 'downstream processing', 'bioreactors', 'chromatography', 'purification', 'lab techniques', 'calculations', 'data analysis', 'problem solving', 'teamwork', 'safety', 'communication'],
        'biotech specialist': ['cell biology', 'molecular biology', 'lab techniques', 'pcr', 'sequencing', 'analysis', 'documentation', 'safety'],
    },

    # IT/CS FIELD
    'web_development': {
        'web developer': ['html', 'css', 'javascript', 'react', 'vue.js', 'angular', 'node.js', 'rest api', 'sql', 'mongodb', 'git', 'responsive design', 'web design', 'problem solving', 'communication'],
        'frontend developer': ['html', 'css', 'javascript', 'react', 'vue.js', 'angular', 'typescript', 'git', 'responsive design', 'ui design', 'problem solving'],
        'backend developer': ['python', 'java', 'node.js', 'django', 'flask', 'sql', 'mongodb', 'rest api', 'git', 'database design', 'problem solving'],
        'full stack developer': ['html', 'css', 'javascript', 'react', 'node.js', 'python', 'sql', 'mongodb', 'rest api', 'git', 'database design', 'problem solving'],
    },
    'data': {
        'data scientist': ['python', 'sql', 'machine learning', 'pandas', 'numpy', 'tensorflow', 'analytics', 'tableau', 'power bi', 'data visualization', 'statistics', 'problem solving'],
        'data analyst': ['sql', 'python', 'excel', 'tableau', 'power bi', 'analytics', 'statistics', 'data visualization', 'communication'],
        'machine learning engineer': ['python', 'machine learning', 'tensorflow', 'pytorch', 'sklearn', 'deep learning', 'numpy', 'pandas', 'problem solving'],
    },
    'devops': {
        'devops engineer': ['docker', 'kubernetes', 'aws', 'linux', 'ci/cd', 'jenkins', 'git', 'terraform', 'ansible', 'bash', 'python', 'problem solving'],
        'cloud engineer': ['aws', 'azure', 'gcp', 'cloud architecture', 'networking', 'security', 'automation'],
    },
    'mobile': {
        'mobile app developer': ['kotlin', 'swift', 'android', 'ios', 'java', 'typescript', 'flutter', 'react native', 'git', 'problem solving'],
        'android developer': ['kotlin', 'java', 'android', 'firebase', 'git', 'api integration', 'problem solving'],
        'ios developer': ['swift', 'objective-c', 'ios', 'firebase', 'git', 'api integration', 'problem solving'],
    },
    'qa': {
        'qa engineer': ['selenium', 'testing', 'junit', 'git', 'agile', 'api testing', 'automation', 'problem solving'],
        'quality assurance': ['testing', 'testing tools', 'bug tracking', 'documentation', 'communication'],
    },

    # DESIGN FIELD
    'design': {
        'ui designer': ['ui design', 'figma', 'adobe xd', 'sketch', 'prototyping', 'design thinking', 'color theory', 'typography', 'communication'],
        'ux designer': ['ux design', 'figma', 'adobe xd', 'user research', 'wireframing', 'prototyping', 'design thinking', 'communication'],
        'graphic designer': ['adobe', 'photoshop', 'illustrator', 'indesign', 'color theory', 'typography', 'design thinking', 'creativity'],
    },

    # MANAGEMENT/BUSINESS FIELD
    'management': {
        'project manager': ['project management', 'agile', 'scrum', 'jira', 'leadership', 'communication', 'teamwork', 'planning', 'risk management'],
        'business analyst': ['business analysis', 'requirements gathering', 'communication', 'problem solving', 'data analysis', 'documentation'],
        'product manager': ['product management', 'market research', 'communication', 'leadership', 'data analysis', 'strategic planning'],
    },

    # HEALTHCARE FIELD
    'healthcare': {
        'healthcare administrator': ['healthcare management', 'communication', 'leadership', 'data analysis', 'compliance', 'teamwork'],
        'clinical research coordinator': ['clinical research', 'data analysis', 'documentation', 'attention to detail', 'communication', 'organization'],
        'medical coder': ['medical coding', 'coding knowledge', 'documentation', 'accuracy', 'attention to detail'],
    },
}

# Field keywords to identify from job requirement
FIELD_KEYWORDS = {
    'mechanical': ['mechanical', 'mech', 'machine', 'manufacturing', 'automotive', 'thermal'],
    'civil': ['civil', 'construction', 'structural', 'surveying', 'infrastructure', 'building'],
    'electrical': ['electrical', 'power', 'circuit', 'electronics', 'automation', 'control'],
    'chemical': ['chemical', 'chemistry', 'process', 'reactor', 'pharma', 'petroleum'],
    'bioprocess': ['bioprocess', 'bioengineer', 'biotech', 'fermentation', 'cell culture', 'biomedical'],
    'web_development': ['web', 'frontend', 'backend', 'full stack', 'react', 'angular', 'vue', 'node'],
    'data': ['data scientist', 'data analyst', 'machine learning', 'ml engineer', 'nlp', 'analytics'],
    'devops': ['devops', 'sre', 'infrastructure', 'cloud', 'containerization', 'kubernetes'],
    'mobile': ['mobile', 'android', 'ios', 'app developer', 'flutter', 'react native'],
    'qa': ['qa', 'quality assurance', 'testing', 'automation tester'],
    'design': ['ui designer', 'ux designer', 'graphic designer', 'design', 'figma'],
    'management': ['project manager', 'product manager', 'business analyst'],
    'healthcare': ['healthcare', 'clinical', 'medical', 'nurse', 'doctor'],
}

# Sample Jobs and Internships Database
JOBS_DATABASE = {
    'mechanical': [
        {'title': 'Mechanical Engineer', 'company': 'TechMotors Inc', 'type': 'Full-time', 'salary': '4-6 LPA', 'skills': ['autocad', 'solidworks', 'matlab']},
        {'title': 'Design Engineer', 'company': 'AutoDesign Ltd', 'type': 'Full-time', 'salary': '3.5-5 LPA', 'skills': ['cad', 'solidworks', 'design thinking']},
        {'title': 'Manufacturing Engineer Internship', 'company': 'ProTech Manufacturing', 'type': 'Internship', 'duration': '6 months', 'stipend': '₹15,000/month', 'skills': ['manufacturing', 'cad', 'quality control']},
    ],
    'civil': [
        {'title': 'Civil Engineer', 'company': 'BuildCorp', 'type': 'Full-time', 'salary': '4-5.5 LPA', 'skills': ['autocad', 'staad', 'structural analysis']},
        {'title': 'Structural Designer', 'company': 'StructureWorks', 'type': 'Full-time', 'salary': '3.5-5 LPA', 'skills': ['revit', 'staad', 'drawing']},
        {'title': 'Site Engineer Internship', 'company': 'ConstroTech', 'type': 'Internship', 'duration': '3 months', 'stipend': '₹12,000/month', 'skills': ['surveying', 'autocad', 'site management']},
    ],
    'electrical': [
        {'title': 'Electrical Engineer', 'company': 'PowerSystems Inc', 'type': 'Full-time', 'salary': '4-6 LPA', 'skills': ['circuit design', 'power systems', 'matlab']},
        {'title': 'Electronics Design Engineer', 'company': 'CircuitTech', 'type': 'Full-time', 'salary': '3.5-5 LPA', 'skills': ['pcb design', 'microcontrollers', 'simulation']},
        {'title': 'PCB Design Internship', 'company': 'ElectroLabs', 'type': 'Internship', 'duration': '4 months', 'stipend': '₹15,000/month', 'skills': ['pcb design', 'circuit design', 'simulation']},
    ],
    'chemical': [
        {'title': 'Process Engineer', 'company': 'ChemProc Solutions', 'type': 'Full-time', 'salary': '4-5.5 LPA', 'skills': ['process design', 'material balance', 'calculations']},
        {'title': 'Chemical Engineer', 'company': 'PharmaChemical Ltd', 'type': 'Full-time', 'salary': '3.5-5 LPA', 'skills': ['reactor design', 'thermodynamics', 'safety']},
    ],
    'bioprocess': [
        {'title': 'Bioprocess Engineer', 'company': 'BioTechInnov', 'type': 'Full-time', 'salary': '4-5.5 LPA', 'skills': ['fermentation', 'cell culture', 'downstream processing']},
        {'title': 'Biotech Specialist', 'company': 'LifeSciences Corp', 'type': 'Full-time', 'salary': '3.5-4.5 LPA', 'skills': ['cell biology', 'lab techniques', 'analysis']},
        {'title': 'Bioprocess Research Internship', 'company': 'ResearchBiotech', 'type': 'Internship', 'duration': '6 months', 'stipend': '₹18,000/month', 'skills': ['fermentation', 'lab techniques', 'documentation']},
    ],
    'web_development': [
        {'title': 'React Developer', 'company': 'WebTech Solutions', 'type': 'Full-time', 'salary': '5-7 LPA', 'skills': ['react', 'javascript', 'rest api']},
        {'title': 'Full Stack Developer', 'company': 'FullStackCorp', 'type': 'Full-time', 'salary': '6-8 LPA', 'skills': ['react', 'node.js', 'mongodb']},
        {'title': 'Frontend Developer Internship', 'company': 'WebStart', 'type': 'Internship', 'duration': '4 months', 'stipend': '₹20,000/month', 'skills': ['react', 'javascript', 'css']},
    ],
    'data': [
        {'title': 'Data Scientist', 'company': 'DataAnalytics Pro', 'type': 'Full-time', 'salary': '6-9 LPA', 'skills': ['python', 'machine learning', 'tensorflow']},
        {'title': 'Data Analyst', 'company': 'InsightData', 'type': 'Full-time', 'salary': '4-6 LPA', 'skills': ['sql', 'python', 'tableau']},
        {'title': 'ML Engineer Internship', 'company': 'AIInnovate', 'type': 'Internship', 'duration': '3 months', 'stipend': '₹25,000/month', 'skills': ['python', 'machine learning', 'tensorflow']},
    ],
    'devops': [
        {'title': 'DevOps Engineer', 'company': 'CloudOps Inc', 'type': 'Full-time', 'salary': '7-10 LPA', 'skills': ['docker', 'kubernetes', 'aws']},
        {'title': 'Cloud Engineer', 'company': 'CloudFirst', 'type': 'Full-time', 'salary': '6-8 LPA', 'skills': ['aws', 'terraform', 'automation']},
    ],
    'mobile': [
        {'title': 'Android Developer', 'company': 'MobileApp Studios', 'type': 'Full-time', 'salary': '5-7 LPA', 'skills': ['kotlin', 'android', 'firebase']},
        {'title': 'Flutter Developer', 'company': 'AppDev Solutions', 'type': 'Full-time', 'salary': '5-7 LPA', 'skills': ['flutter', 'dart', 'api integration']},
    ],
    'qa': [
        {'title': 'QA Automation Engineer', 'company': 'QualityFirst', 'type': 'Full-time', 'salary': '4-6 LPA', 'skills': ['selenium', 'automation', 'java']},
        {'title': 'QA Engineer Internship', 'company': 'TestingLabs', 'type': 'Internship', 'duration': '3 months', 'stipend': '₹15,000/month', 'skills': ['selenium', 'testing', 'agile']},
    ],
    'design': [
        {'title': 'UI/UX Designer', 'company': 'DesignStudio', 'type': 'Full-time', 'salary': '4-6 LPA', 'skills': ['figma', 'ux design', 'prototyping']},
        {'title': 'UI Designer Internship', 'company': 'CreativeDesign', 'type': 'Internship', 'duration': '3 months', 'stipend': '₹15,000/month', 'skills': ['figma', 'ui design', 'adobe']},
    ],
    'management': [
        {'title': 'Project Manager', 'company': 'ProjMgmt Pro', 'type': 'Full-time', 'salary': '5-8 LPA', 'skills': ['project management', 'agile', 'leadership']},
        {'title': 'Business Analyst', 'company': 'BizAnalytics', 'type': 'Full-time', 'salary': '4-6 LPA', 'skills': ['business analysis', 'communication', 'data analysis']},
    ],
    'healthcare': [
        {'title': 'Healthcare Administrator', 'company': 'MediCare Solutions', 'type': 'Full-time', 'salary': '3-4.5 LPA', 'skills': ['healthcare management', 'communication', 'compliance']},
        {'title': 'Clinical Research Internship', 'company': 'ResearchMed', 'type': 'Internship', 'duration': '6 months', 'stipend': '₹12,000/month', 'skills': ['clinical research', 'documentation', 'data analysis']},
    ],
}

def get_field_from_requirement(job_requirement):
    """Identify the field from job requirement text"""
    text = job_requirement.lower()
    
    for field, keywords in FIELD_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text:
                return field
    
    # Default to web_development if no field detected
    return 'web_development'

def get_improvements_for_field(field):
    """Get field-specific improvement suggestions"""
    improvements = {
        'mechanical': [
            '🔧 Enhance your CAD skills - Solidworks & AutoCAD are industry standard',
            '📐 Include ANSYS experience for FEA simulations',
            '📊 Add projects demonstrating design optimization',
            '🔬 Showcase thermodynamics & mechanics knowledge',
        ],
        'civil': [
            '🏗️ Master structural analysis tools like STAAD Pro',
            '🎨 Include detailed technical drawings & designs',
            '📋 Show compliance with Indian building codes (IS)',
            '📊 Add quantity surveys and project costing examples',
        ],
        'electrical': [
            '⚡ Develop expertise in power systems & relay coordination',
            '🔌 Include circuit design & PCB layout experience',
            '🤖 Learn PLC & automation for modern roles',
            '📊 Show calculations & technical documentation',
        ],
        'chemical': [
            '⚗️ Master process design & material/energy balance calculations',
            '🔬 Include reactor design projects',
            '📈 Add thermodynamics & mass transfer knowledge',
            '🛡️ Emphasize safety protocols & compliance',
        ],
        'bioprocess': [
            '🧬 Develop hands-on fermentation & cell culture skills',
            '🔬 Include chromatography & purification techniques',
            '📊 Add bioreactor operation & optimization experience',
            '📝 Document lab protocols & quality control procedures',
            '🔍 Show data analysis from bioprocess experiments',
        ],
        'web_development': [
            '💻 Master modern frameworks - React, Vue, or Angular',
            '🔗 Learn full-stack development for better opportunities',
            '🎨 Include responsive design & UI/UX basics',
            '📱 Build portfolio projects showcasing your skills',
        ],
        'data': [
            '🤖 Develop machine learning expertise with TensorFlow/PyTorch',
            '📊 Master data visualization - Tableau & Power BI',
            '🐍 Strengthen Python & SQL skills',
            '📈 Build end-to-end data projects for your portfolio',
        ],
        'devops': [
            '🐳 Master Docker & Kubernetes for containerization',
            '☁️ Get hands-on with AWS, GCP, or Azure',
            '🔧 Learn Infrastructure-as-Code with Terraform',
            '🔄 Understand CI/CD pipelines & automation',
        ],
        'mobile': [
            '📱 Choose between Android (Kotlin/Java) or iOS (Swift)',
            '🚀 Learn cross-platform frameworks like React Native/Flutter',
            '🔗 Master API integration & backend communication',
            '💾 Include Firebase or backend database experience',
        ],
        'qa': [
            '🧪 Master automation frameworks - Selenium, Cypress',
            '🔍 Learn API testing tools - Postman, Rest-Assured',
            '📊 Understand Agile & continuous testing',
            '🐛 Build debugging & problem-solving portfolio',
        ],
        'design': [
            '🎨 Master Figma or Adobe XD for prototyping',
            '📐 Learn user research & wireframing techniques',
            '🎯 Build an impressive portfolio with case studies',
            '♿ Understand accessibility & design principles',
        ],
        'management': [
            '👥 Get certified in Agile/Scrum (CSM certification)',
            '📊 Learn data-driven decision making',
            '💬 Enhance communication & stakeholder management',
            '🎯 Build case studies of successful projects led',
        ],
        'healthcare': [
            '🏥 Get healthcare management certifications',
            '📊 Learn healthcare regulations & compliance',
            '💻 Develop EHR/EMR system knowledge',
            '🔬 Build research methodology expertise',
        ],
    }
    
    return improvements.get(field, ['Improve your ATS resume score', 'Add measurable achievements', 'Include relevant project descriptions', 'Use keywords from job description'])
