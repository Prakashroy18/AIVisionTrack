from flask import Flask, render_template, request, redirect, url_for, send_file
from utils.generate_resume import generate_resume
import joblib
import os

app = Flask(__name__)

# Load ML model and encoder
model = joblib.load("model/career_model.pkl")
label_encoder = joblib.load("model/label_encoder.pkl")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/form', methods=['GET', 'POST'])
def form():
    if request.method == 'POST':
        session_data = request.form.to_dict(flat=False)
        return render_template('result.html', data=session_data)
    return render_template('form.html')

@app.route('/result', methods=['POST'])

def predict_career(skills, interests, education, work_type):
    """Predict career based on skills and interests"""
    all_text = ' '.join(skills + interests + [education, work_type]).lower()
    
    # Simple rule-based career prediction
    if any(word in all_text for word in ['python', 'java', 'programming', 'software', 'coding', 'web', 'app']):
        return "Software Developer"
    elif any(word in all_text for word in ['data', 'machine learning', 'ai', 'analytics', 'statistics']):
        return "Data Scientist"
    elif any(word in all_text for word in ['design', 'ui', 'ux', 'graphics', 'creative']):
        return "UI/UX Designer"
    elif any(word in all_text for word in ['doctor', 'medical', 'medicine', 'health', 'biology']):
        return "Medical Professional"
    elif any(word in all_text for word in ['business', 'management', 'mba', 'marketing', 'sales']):
        return "Business Analyst"
    elif any(word in all_text for word in ['cyber', 'security', 'network', 'ethical hacking']):
        return "Cybersecurity Analyst"
    elif any(word in all_text for word in ['cloud', 'aws', 'azure', 'devops']):
        return "Cloud Engineer"
    elif any(word in all_text for word in ['finance', 'accounting', 'ca', 'banking']):
        return "Financial Analyst"
    elif any(word in all_text for word in ['civil', 'mechanical', 'electrical', 'engineering']):
        return "Engineer"
    elif any(word in all_text for word in ['teacher', 'education', 'teaching']):
        return "Educator"
    else:
        return "Technology Professional"

@app.route("/predict", methods=["POST"])
def predict():
    data = request.form

    # Personal & Academic Info
    name = data.get("name", "")
    email = data.get("email", "")
    phone = data.get("phone", "")
    location = data.get("location", "")
    career_objective = data.get("career_objective", "")
    cgpa = float(data.get("cgpa", 0) or 0)
    marks_12 = float(data.get("marks_12", 0) or 0)
    marks_10 = float(data.get("marks_10", 0) or 0)
    education = data.get("education", "")
    school_10 = data.get("school_10", "")
    college_12 = data.get("college_12", "")
    grad_college = data.get("grad_college", "")
    pg_college = data.get("pg_college", "")

    # Projects
    project_title_1 = data.get("project_title_1", "")
    project_details_1 = data.get("project_details_1", "")
    project_title_2 = data.get("project_title_2", "")
    project_details_2 = data.get("project_details_2", "")

    # Internships
    internship_1 = data.get("internship_1", "")
    internship_1_details = data.get("internship_1_details", "")
    internship_2 = data.get("internship_2", "")
    internship_2_details = data.get("internship_2_details", "")

    # Skills and Extras
    skills = [s.strip() for s in data.get("skills", "").split(",") if s.strip()]
    non_technical = [s.strip() for s in data.get("non_technical", "").split(",") if s.strip()]
    interests = [s.strip() for s in data.get("interests", "").split(",") if s.strip()]
    work_type = data.get("work_type", "")
    generate_resume_flag = "generate_resume" in data

    # Predict career using rule-based system
    career = predict_career(skills, interests, education, work_type)

    # Prepare projects and internships for resume
    projects = []
    if project_title_1 or project_details_1:
        projects.append(f"{project_title_1}: {project_details_1}")
    if project_title_2 or project_details_2:
        projects.append(f"{project_title_2}: {project_details_2}")

    internships = []
    if internship_1 or internship_1_details:
        internships.append(f"{internship_1}: {internship_1_details}")
    if internship_2 or internship_2_details:
        internships.append(f"{internship_2}: {internship_2_details}")

    # Generate resume if selected
    resume_file = None
    resume_filename = None
    if generate_resume_flag:
        resume_file = generate_resume(
            name, email, phone, location, career_objective,
            {
                "btech": {"college": grad_college, "duration": "2022–2026", "cgpa": cgpa},
                "inter": {"college": college_12, "duration": "2020–2022", "percentage": marks_12},
                "ssc": {"school": school_10, "duration": "2019–2020", "percentage": marks_10},
                "pg": {"college": pg_college, "duration": "", "cgpa": ""}
            },
            skills, non_technical,
            projects,
            [],  # miniprojects
            internships,
            [],  # achievements
            [],  # workshops
            ["English", "Telugu", "Hindi"],
            str(career[0]) if isinstance(career, (list, tuple)) else str(career)  # ensure string for career_path
        )
        resume_filename = os.path.basename(resume_file)


    # Generate suggested skills based on career
    skill_suggestions = {
        "Software Developer": ["Advanced Python", "Cloud Computing", "Docker", "Kubernetes", "Microservices"],
        "Data Scientist": ["Deep Learning", "TensorFlow", "Big Data", "SQL", "Data Visualization"],
        "UI/UX Designer": ["Figma", "Adobe XD", "Prototyping", "User Research", "Wireframing"],
        "Cybersecurity Analyst": ["Ethical Hacking", "Network Security", "Penetration Testing", "SIEM"],
        "Cloud Engineer": ["AWS Certification", "Azure", "Terraform", "CI/CD", "Container Orchestration"],
        "Medical Professional": ["Anatomy", "Pharmacology", "Clinical Skills", "Medical Research", "Patient Care"],
        "Business Analyst": ["Data Analytics", "SQL", "Business Intelligence", "Tableau", "Market Research"],
        "Financial Analyst": ["Financial Modeling", "Excel", "Investment Analysis", "Risk Management", "Accounting"],
        "Engineer": ["CAD Software", "Project Management", "Technical Documentation", "Quality Control"],
        "Educator": ["Curriculum Development", "Educational Technology", "Assessment Methods", "Classroom Management"],
        "Technology Professional": ["Digital Literacy", "Problem Solving", "Technical Communication", "Collaboration Tools"]
    }
    
    suggested_skills = skill_suggestions.get(career, ["Communication", "Problem Solving", "Leadership", "Technical Writing"])
    
    # Course recommendations from Unacademy and Coursera
    course_recommendations = {
        "Software Developer": [
            {"platform": "Coursera", "name": "Full-Stack Web Development", "url": "https://www.coursera.org/specializations/full-stack-react"},
            {"platform": "Coursera", "name": "Python for Everybody", "url": "https://www.coursera.org/specializations/python"},
            {"platform": "Unacademy", "name": "Complete Web Development Bootcamp", "url": "https://unacademy.com/goal/web-development"},
        ],
        "Data Scientist": [
            {"platform": "Coursera", "name": "IBM Data Science Professional Certificate", "url": "https://www.coursera.org/professional-certificates/ibm-data-science"},
            {"platform": "Coursera", "name": "Machine Learning by Andrew Ng", "url": "https://www.coursera.org/learn/machine-learning"},
            {"platform": "Unacademy", "name": "Data Science with Python", "url": "https://unacademy.com/goal/data-science"},
        ],
        "UI/UX Designer": [
            {"platform": "Coursera", "name": "Google UX Design Certificate", "url": "https://www.coursera.org/professional-certificates/google-ux-design"},
            {"platform": "Coursera", "name": "UI/UX Design Specialization", "url": "https://www.coursera.org/specializations/ui-ux-design"},
            {"platform": "Unacademy", "name": "Complete UI/UX Design Course", "url": "https://unacademy.com/"},
        ],
        "Cybersecurity Analyst": [
            {"platform": "Coursera", "name": "Google Cybersecurity Certificate", "url": "https://www.coursera.org/professional-certificates/google-cybersecurity"},
            {"platform": "Coursera", "name": "Cybersecurity Specialization", "url": "https://www.coursera.org/specializations/cyber-security"},
            {"platform": "Unacademy", "name": "Ethical Hacking & Cybersecurity", "url": "https://unacademy.com/"},
        ],
        "Cloud Engineer": [
            {"platform": "Coursera", "name": "AWS Fundamentals", "url": "https://www.coursera.org/specializations/aws-fundamentals"},
            {"platform": "Coursera", "name": "Cloud Computing by Google", "url": "https://www.coursera.org/professional-certificates/cloud-engineering-gcp"},
            {"platform": "Unacademy", "name": "AWS Solutions Architect", "url": "https://unacademy.com/"},
        ],
        "Medical Professional": [
            {"platform": "Coursera", "name": "Understanding Clinical Research", "url": "https://www.coursera.org/learn/clinical-research"},
            {"platform": "Coursera", "name": "Medical Neuroscience", "url": "https://www.coursera.org/learn/medical-neuroscience"},
            {"platform": "Unacademy", "name": "NEET Preparation", "url": "https://unacademy.com/goal/neet-ug"},
        ],
        "Business Analyst": [
            {"platform": "Coursera", "name": "Business Analytics Specialization", "url": "https://www.coursera.org/specializations/business-analytics"},
            {"platform": "Coursera", "name": "Data Analysis and Visualization", "url": "https://www.coursera.org/specializations/excel-data-analysis-visualization"},
            {"platform": "Unacademy", "name": "Business Analytics & Intelligence", "url": "https://unacademy.com/"},
        ],
        "Financial Analyst": [
            {"platform": "Coursera", "name": "Investment Management", "url": "https://www.coursera.org/specializations/investment-management"},
            {"platform": "Coursera", "name": "Financial Markets", "url": "https://www.coursera.org/learn/financial-markets-global"},
            {"platform": "Unacademy", "name": "CA Foundation Course", "url": "https://unacademy.com/goal/ca-foundation"},
        ],
    }
    
    recommended_courses = course_recommendations.get(career, [
        {"platform": "Coursera", "name": "Learning How to Learn", "url": "https://www.coursera.org/learn/learning-how-to-learn"},
        {"platform": "Coursera", "name": "Professional Skills", "url": "https://www.coursera.org/"},
        {"platform": "Unacademy", "name": "Skill Development Courses", "url": "https://unacademy.com/"},
    ])

    return render_template(
        "result.html",
        name=name,
        career=career,
        resume_filename=resume_filename,
        suggested_skills=suggested_skills,
        recommended_courses=recommended_courses
    )

def result():
    form = request.form
    name = form['name']
    email = form['email']
    phone = form['phone']
    location = form['location']
    career_objective = form['career_objective']
    skills = form.getlist('skills')
    interests = form.getlist('interests')
    personality = form['personality']
    education = form['education']
    work_type = form['work_type']

    # Combine and predict
    input_text = f"{education} {', '.join(skills + interests)} {personality} {work_type}"
    prediction = model.predict([input_text])[0]
    career = label_encoder.inverse_transform([prediction])[0]

    # Generate resume if requested
    
    if 'generate_resume' in form:
        resume_path = generate_resume(name, email, phone, location, career_objective, career)
        resume_filename = os.path.basename(resume_path)
        return render_template('result.html', career=career, resume_filename=resume_filename)

    return render_template('result.html', career=career)

@app.route('/roadmap')
def roadmap():
    return render_template('roadmap.html')

@app.route('/roadmap-doctor')
def roadmap_doctor():
    # This renders your dedicated doctor roadmap page
    return render_template('roadmap-doctor.html')

@app.route('/roadmap-carrer')
def roadmap_carrer():
    career = request.args.get('career', 'engineering')
    return render_template('roadmap-carrer.html', career=career)

@app.route('/download_resume/<filename>')
def download_resume(filename):
    file_path = os.path.join('generated_resumes', filename)
    if os.path.exists(file_path):
        return send_file(file_path, mimetype='application/pdf', as_attachment=True)
    else:
        return "File not found", 404

if __name__ == '__main__':
    app.run(debug=True, port=8080)
