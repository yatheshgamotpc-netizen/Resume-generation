from utils.nlp_engine import extractor, enhancer
import re

class ChatbotEngine:
    def __init__(self):
        # Strict "Senior Resume Architect" Flow
        self.flow = [
            # 1. HEADER (Mandatory Order: Name -> Phone -> Email -> LinkedIn)
            {"key": "name", "question": "Hello please enter your name", "type": "text"},
            {"key": "contact", "question": "What is your phone number?", "type": "text"},
            {"key": "email", "question": "What is your email address?", "type": "email"},
            {"key": "linkedin", "question": "Do you want to add a LinkedIn profile? (Reply NA if not)", "type": "text"},

            # 2. WORK EXPERIENCE (Loops/Check)
            {"key": "experience_check", "question": "Do you have work experience? (Yes/NA)", "type": "text", "skip_section_if_na": ["company", "job_title", "duration", "responsibilities"], "is_boolean": True},
            {"key": "company", "question": "Company name", "type": "text"},
            {"key": "job_title", "question": "Job title", "type": "text"},
            {"key": "duration", "question": "Duration (e.g., Jan 2024 - Present)", "type": "text"},
            {"key": "responsibilities", "question": "Responsibilities / technologies (keywords allowed)", "type": "text"},

            # 3. PROJECTS (Check)
            {"key": "project_check", "question": "Do you want to add projects? (Yes/NA)", "type": "text", "skip_section_if_na": ["project_title", "project_type", "project_year", "project_desc"], "is_boolean": True},
            {"key": "project_title", "question": "Project title", "type": "text"},
            {"key": "project_type", "question": "Type (Final Year Project / Internship / Personal Project)", "type": "text"},
            {"key": "project_year", "question": "Year", "type": "text"},
            {"key": "project_desc", "question": "Description / technologies", "type": "text"},

            # 4. EDUCATIONAL QUALIFICATIONS (Strict 3-Tier Structure)
            
            # Undergrad
            {"key": "edu_ug_check", "question": "Do you want to add Undergraduate education? (Yes/NA)", "type": "text", "skip_section_if_na": ["edu_ug_degree", "edu_ug_inst", "edu_ug_year", "edu_ug_cgpa"], "is_boolean": True},
            {"key": "edu_ug_degree", "question": "Degree / Certification", "type": "text"},
            {"key": "edu_ug_inst", "question": "Institution Name", "type": "text"},
            {"key": "edu_ug_year", "question": "Year of Completion", "type": "text"},
            {"key": "edu_ug_cgpa", "question": "CGPA / Percentage (Reply NA if skip)", "type": "text"},

            # Senior Secondary (12th)
            {"key": "edu_12_check", "question": "Do you want to add Senior Secondary (12th) education? (Yes/NA)", "type": "text", "skip_section_if_na": ["edu_12_degree", "edu_12_inst", "edu_12_year", "edu_12_cgpa"], "is_boolean": True},
            {"key": "edu_12_degree", "question": "Stream / Board (e.g., CBSE Science)", "type": "text"},
            {"key": "edu_12_inst", "question": "School Name", "type": "text"},
            {"key": "edu_12_year", "question": "Year of Completion", "type": "text"},
            {"key": "edu_12_cgpa", "question": "Percentage (Reply NA if skip)", "type": "text"},

            # Secondary (10th)
            {"key": "edu_10_check", "question": "Do you want to add Secondary School (10th) education? (Yes/NA)", "type": "text", "skip_section_if_na": ["edu_10_degree", "edu_10_inst", "edu_10_year", "edu_10_cgpa"], "is_boolean": True},
            {"key": "edu_10_degree", "question": "Board (e.g., CBSE)", "type": "text"},
            {"key": "edu_10_inst", "question": "School Name", "type": "text"},
            {"key": "edu_10_year", "question": "Year of Completion", "type": "text"},
            {"key": "edu_10_cgpa", "question": "Percentage (Reply NA if skip)", "type": "text"},

            # 5. TECHNICAL SKILLS (Mandatory)
            {"key": "tech_skills", "question": "List your technical skills (Programming, Data Science, Databases, etc.)", "type": "text"},
        ]

    def get_next_question(self, current_step_index):
        if current_step_index < len(self.flow):
            return self.flow[current_step_index]
        return None

    def process_input(self, user_input, current_step_index):
        if current_step_index >= len(self.flow):
            return False, None, 0
            
        step = self.flow[current_step_index]
        key = step['key']
        user_input_clean = user_input.strip()
        is_na = user_input_clean.upper() == 'NA'
        
        # --- VALIDATION LOGIC ---
        if not is_na:
            # 1. Email Validation
            if step['type'] == 'email':
                if not re.match(r"[^@]+@[^@]+\.[^@]+", user_input_clean):
                    return False, "Please enter a valid email address (e.g., user@example.com).", 0
            
            # 2. Phone Validation (Basic digit check)
            if key == 'contact':
                # Remove spaces/dashes for check
                phone_digits = re.sub(r'[\s\-\+\(\)]', '', user_input_clean)
                if not phone_digits.isdigit() or len(phone_digits) < 7:
                    return False, "Please enter a valid phone number with at least 7 digits.", 0

            # 3. Numeric Validation (Year, CGPA)
            if 'year' in key or 'cgpa' in key or 'percentage' in key.lower():
                # Allow floats
                if not re.match(r'^[\d\.]+$', user_input_clean):
                     return False, "Please enter a valid numeric value (e.g., 2024, 8.5).", 0
        
        processed_data = user_input_clean
        skip_count = 0
        
        # Logic for "Check" questions (Yes/NA check)
        if 'skip_section_if_na' in step:
            if is_na or (user_input_clean.lower() == 'no' and step.get('is_boolean')):
                processed_data = "NA" 
                to_skip = step['skip_section_if_na']
                skip_count = len(to_skip)
            else:
                processed_data = "Yes" if step.get('is_boolean') else user_input_clean

        else:
            # Regular Data Collection
            if is_na:
                processed_data = "NA"
            else:
                # Enhance content
                if key == 'tech_skills':
                     # Return as LIST for proper bullet rendering
                     processed_data = extractor.extract_list(user_input_clean)
                elif key == 'responsibilities':
                    # Generate 3-5 bullet points
                    # We might need the job title from context, but for now passing simple context
                    current_role = "Generic" # Context improvement possible
                    processed_data = enhancer.generate_experience_bullets(current_role, user_input_clean)
                elif key == 'project_desc':
                    # Generate bullets for project
                    processed_data = enhancer.generate_experience_bullets("Project", user_input_clean)
                elif 'duration' in key or 'year' in key:
                    # Normalize dates
                    processed_data = enhancer.normalize_month(user_input_clean)
                elif key == 'name':
                    processed_data = user_input_clean.title()
                elif key == 'job_title' or key == 'role':
                     processed_data = enhancer.normalize_title(user_input_clean)

        return True, processed_data, skip_count

chatbot = ChatbotEngine()
