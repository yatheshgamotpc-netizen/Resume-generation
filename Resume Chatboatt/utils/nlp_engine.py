from textblob import TextBlob
import re
import random

class TextEnhancer:
    def __init__(self):
        # A dictionary for keyword refinement
        self.keyword_map = {
            "react": "React.js",
            "reactjs": "React.js",
            "js": "JavaScript",
            "py": "Python",
            "ml": "Machine Learning",
            "ai": "Artificial Intelligence",
            "sql": "SQL (Structured Query Language)",
            "aws": "Amazon Web Services (AWS)",
            "docker": "Docker Containerization",
            "seo": "Search Engine Optimization (SEO)",
            "google ads": "Google Ads",
            "html": "HTML5",
            "css": "CSS3",
            "node": "Node.js",
            "express": "Express.js",
            "mongo": "MongoDB",
            "ci/cd": "CI/CD Pipelines",
            "git": "Git Version Control"
        }

        # Job Title Normalization
        self.title_map = {
            "sde": "Software Development Engineer",
            "swe": "Software Engineer",
            "fe": "Frontend Developer",
            "be": "Backend Developer",
            "qa": "Quality Assurance Engineer",
            "devops": "DevOps Engineer",
            "full stack": "Full Stack Developer",
            "pm": "Product Manager",
            "ba": "Business Analyst",
            "da": "Data Analyst",
            "da": "Data Analyst",
            "ds": "Data Scientist"
        }
        
        # Professional patterns for expansion
        self.action_verbs = {
            "developed": "Designed and developed",
            "created": "Spearheaded the creation of",
            "managed": "Successfully managed and optimized",
            "used": "Leveraged",
            "worked": "Executed and delivered",
            "built": "Architected and built",
            "tested": "Conducted rigorous testing for",
            "optimized": "Analyzed and optimized",
            "led": "Led and mentored a team to deliver",
            "designed": "Conceptualized and designed"
        }

        # Keywords to be bolded in descriptions
        self.bold_keywords = [
            "analyzed", "designed", "developed", "implemented", "created", "managed", "spearheaded",
            "python", "sql", "xml", "odoo", "flask", "django", "machine learning", "nlp", "mysql",
            "postgresql", "tableau", "power bi", "git", "github", "docker", "aws", "azure"
        ]
        # Content Templates for Generation
        self.template_db = {
            "python": [
                "Designed and developed robust Python applications to solve complex business problems.",
                "Automated critical workflows using Python scripting, reducing manual effort by 40%.",
                "Implemented scalable backend services and APIs using Python frameworks."
            ],
            "sql": [
                "Designed and optimized complex SQL queries to improve data retrieval speeds.",
                "Managed and maintained relational databases ensuring high data integrity.",
                "Architected efficient database schemas to support growing data needs."
            ],
            "react": [
                "Built responsive and interactive user interfaces using React.js and Redux.",
                "Optimized frontend performance to ensure a seamless user experience.",
                "Developed reusable UI components to accelerate development cycles."
            ],
            "api": [
                "Designed and implemented RESTful APIs to enable seamless system integration.",
                "Secured and optimized API endpoints for high-throughput usage.",
                "Documented API specifications to facilitate cross-team collaboration."
            ],
            "cloud": [
                "Deployed and managed scalable applications on cloud infrastructure (AWS/Azure).",
                "Implemented CI/CD pipelines to automate deployment and ensure code quality.",
                "Optimized cloud resource usage to reduce operational costs."
            ],
            "generic": [
                "Collaborated with cross-functional teams to deliver high-quality software solutions.",
                "Analyzed requirements and translated them into technical specifications.",
                "Participated in code reviews and adhered to best coding practices.",
                "Troubleshot and resolved critical production issues in a timely manner.",
                "Contributed to the continuous improvement of development processes."
            ]
        }

    def generate_experience_bullets(self, role, keywords_text):
        """
        Generates 3-5 professional bullet points based on role and keywords.
        Returns a LIST of strings.
        """
        if not keywords_text:
            return self.template_db["generic"][:3]
            
        keywords = [k.strip().lower() for k in keywords_text.split(',')]
        bullets = []
        
        # 1. Keyword-based matching
        for k in keywords:
            # Simple substring matching against keys
            for key, templates in self.template_db.items():
                if key in k and key != "generic":
                    # Pick a random template or the first unused one
                    # For stability, we'll pick based on a simple hash/mod or just cycle
                    # Here we just take the first one for now, could be improved to random.sample
                    bullets.append(templates[0]) 
                    # If we have space, verify we don't duplicate
                    break
        
        # 2. De-duplicate
        bullets = list(dict.fromkeys(bullets))
        
        # 3. Fill with Generic if needed (Target 3-5)
        needed = 3 - len(bullets)
        if needed > 0:
            bullets.extend(self.template_db["generic"][:needed])
            
        # 4. Cap at 5
        return bullets[:5]

    def correct_spelling(self, text):
        """Uses TextBlob to correct spelling."""
        if not text: return ""
        blob = TextBlob(text)
        return str(blob.correct())

    def normalize_month(self, text):
        """Standardizes month names."""
        months = {
            "jan": "January", "feb": "February", "mar": "March", "apr": "April",
            "may": "May", "jun": "June", "jul": "July", "aug": "August", 
            "sep": "September", "sept": "September", "oct": "October", 
            "nov": "November", "dec": "December"
        }
        for k, v in months.items():
            text = re.sub(r'\b' + k + r'\b', v, text, flags=re.IGNORECASE)
        return text

    def refine_keywords(self, text):
        """Maps slang/short-codes to professional terms."""
        if not text: return ""
        # Tech Stack Normalization Map
        tech_map = {
            "react": "React.js", "reactjs": "React.js", "js": "JavaScript", "py": "Python",
            "ml": "Machine Learning", "ai": "Artificial Intelligence", "sql": "SQL",
            "aws": "Amazon Web Services (AWS)", "docker": "Docker", "k8s": "Kubernetes",
            "seo": "Search Engine Optimization", "mongo": "MongoDB", "node": "Node.js",
            "express": "Express.js", "odoo": "Odoo ERP", "django": "Django Framework",
            "flask": "Flask Microframework", "git": "Git", "github": "GitHub"
        }
        
        words = text.split()
        refined = []
        for w in words:
            clean = re.sub(r'[^\w\.]', '', w).lower() # Keep dots for Node.js etc
            if clean in tech_map:
                refined.append(tech_map[clean])
            else:
                refined.append(w)
        return " ".join(refined)

    def normalize_title(self, text):
        """Normalizes job titles (e.g., SDE -> Software Development Engineer)."""
        if not text: return ""
        lower_text = text.lower().strip()
        if lower_text in self.title_map:
            return self.title_map[lower_text]
        return text.title()

    def embolden_keywords(self, text):
        """Wraps important keywords in <b> tags."""
        if not text: return ""
        # Create a regex pattern for case-insensitive matching boundaries
        for kw in self.bold_keywords:
             pattern = re.compile(re.escape(kw), re.IGNORECASE)
             # Replace with <b>Matched</b>
             text = pattern.sub(lambda m: f"<b>{m.group(0)}</b>", text)
        return text

    def expand_content(self, text, detailed=True):
        """Expands keywords into full professional sentences."""
        if not text: return ""
        
        # If detailed expansion is requested, check for keywords to build sentences
        if detailed:
            lower_text = text.lower()
            if "python" in lower_text:
                return f"Designed and developed scalable backend solutions using **Python** to optimize data processing pipelines."
            if "sql" in lower_text or "database" in lower_text:
                return f"Architected and optimized **SQL** database schemas to ensure data integrity and high performance."
            if "react" in lower_text or "frontend" in lower_text:
                return f"Built responsive and dynamic user interfaces using **React.js** and modern JavaScript frameworks."
            if "odoo" in lower_text:
                return f"Customized and deployed **Odoo ERP** modules to streamline critical business workflows."
            if "aws" in lower_text or "cloud" in lower_text:
                return f"Implemented secure and scalable cloud infrastructure on **Amazon Web Services (AWS)**."
        
        # Fallback to standard enhancement
        return self.enhance_content(text)

    def enhance_content(self, text):
        """
        Transforms raw text into professional bullet points.
        """
        if not text: return ""
        
        # 1. Basic cleaning and correction
        text = self.correct_spelling(text)
        text = self.refine_keywords(text)
        text = self.normalize_month(text)
        
        # 2. Heuristic Expansion
        words = text.split()
        if not words: return text
        
        first_word = words[0].lower()
        if first_word in self.action_verbs:
            words[0] = self.action_verbs[first_word]
            text = " ".join(words)
        else:
            if len(words) > 2:
                text = f"Orchestrated the initiative to {text.lower()}"
                
        # 3. Capitalize and Punctuate
        text = text[0].upper() + text[1:]
        if not text.endswith('.'):
            text += "."
            
        # 4. Bolding
        text = self.embolden_keywords(text)
            
        return text

class InsightExtractor:
    def extract_list(self, text):
        """Extracts comma separated items."""
        if not text or text.lower() == 'na':
            return []
        items = [x.strip() for x in text.split(',') if x.strip()]
        # Enhance tech spelling in lists too
        enhancer = TextEnhancer()
        return [enhancer.refine_keywords(x) for x in items]

enhancer = TextEnhancer()
extractor = InsightExtractor()
