class Recommender:
    def suggest_roles(self, skills_text):
        skills = [s.strip().lower() for s in skills_text.split(',')]
        suggestions = []
        
        if 'python' in skills or 'flask' in skills:
            suggestions.append('Backend Developer')
            suggestions.append('Python Developer')
        
        if 'html' in skills or 'css' in skills or 'javascript' in skills:
            suggestions.append('Frontend Developer')
            suggestions.append('Web Designer')
            
        if 'sql' in skills or 'data' in skills:
            suggestions.append('Data Analyst')
            
        return list(set(suggestions))

    def suggest_courses(self, skills_text):
        # Logic to map missing skills to courses
        return [
            {"title": "Complete Python Bootcamp", "link": "#"},
            {"title": "Web Development Masterclass", "link": "#"}
        ]

recommender = Recommender()
