from xhtml2pdf import pisa
from flask import render_template
import os

class ResumeGenerator:
    def generate_pdf(self, resume_data, output_path):
        # 1. Render HTML with data
        # We need to manually render the template string if outside of a request context context, 
        # but here we can assume app context or mock it.
        # Ideally, we pass the HTML string.
        
        # NOTE: render_template requires active app context. 
        # We will assume this method is called within a route.
        try:
            html_content = render_template('resume_pdf.html', data=resume_data)
            
            with open(output_path, "wb") as pdf_file:
                pisa_status = pisa.CreatePDF(html_content, dest=pdf_file)
                
            return not pisa_status.err
        except Exception as e:
            print(f"Error generating PDF: {e}")
            return False

generator = ResumeGenerator()
