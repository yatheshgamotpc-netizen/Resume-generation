from flask import Flask, render_template, jsonify, request, redirect, url_for, flash, session
from flask_migrate import Migrate
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from config import Config
from models import db, User, Resume, Template, JobRole, Course
from utils.chatbot_engine import chatbot
import json
import os

app = Flask(__name__)
app.config.from_object(Config)

# Add JSON filter
import json
app.jinja_env.filters['from_json'] = json.loads

db.init_app(app)
migrate = Migrate(app, db)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- Routes ---

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        # In production use werkzeug.security.check_password_hash
        if user and user.password_hash == password: 
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        if User.query.filter_by(email=email).first():
            flash('Email already exists')
        else:
            # In production use werkzeug.security.generate_password_hash
            new_user = User(name=name, email=email, password_hash=password) 
            db.session.add(new_user)
            db.session.commit()
            login_user(new_user)
            return redirect(url_for('dashboard'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_resumes = Resume.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', resumes=user_resumes)

@app.route('/chat')
@login_required
def chat():
    # Reset chat session
    session['chat_step'] = 0
    session['resume_data'] = {}
    
    # Get first question
    first_q = chatbot.get_next_question(0)
    return render_template('chat.html', initial_question=first_q['question'])

@app.route('/admin')
@login_required
def admin_dashboard():
    if not current_user.is_admin:
        return redirect(url_for('dashboard'))
    return render_template('admin.html')

# --- API Endpoints ---
@app.route('/api/chat', methods=['POST'])
@login_required
def chat_api():
    data = request.json
    user_message = data.get('message')
    
    current_step = session.get('chat_step', 0)
    resume_data = session.get('resume_data', {})
    
    # Process current answer
    step_info = chatbot.get_next_question(current_step)
    
    if step_info:
        valid, processed_input, skip_count = chatbot.process_input(user_message, current_step)
        
        if not valid:
            # Validation Error: processed_input contains the error message
            return jsonify({"response": processed_input, "status": "retry"})

        if valid:
            if processed_input is not None:
                resume_data[step_info['key']] = processed_input
            
            # Store resume data
            session['resume_data'] = resume_data
            
            # Update Step (Skip if needed)
            next_step = current_step + 1 + skip_count
            session['chat_step'] = next_step
            
            next_q = chatbot.get_next_question(next_step)
            if next_q:
                return jsonify({"response": next_q['question'], "status": "continue"})
            else:
                # Flow complete
                # Save resume logic here
                
                # 1. Save Resume Object
                new_resume_name = f"resume_{current_user.id}_{session.get('chat_step', 0)}.pdf"
                new_resume_path = os.path.join("static", "resumes", new_resume_name)
                
                # Ensure directory exists
                os.makedirs(os.path.dirname(new_resume_path), exist_ok=True)
                
                # 2. Generate PDF
                from utils.resume_generator import generator
                
                success = generator.generate_pdf(resume_data, new_resume_path)
                
                if success:
                    new_resume = Resume(
                        user_id=current_user.id,
                        content_json=json.dumps(resume_data),
                        template_id=1 
                    )
                    # Hack: Store path in content_json or add a column. 
                    resume_data['file_path'] = new_resume_path
                    new_resume.content_json = json.dumps(resume_data)
                    
                    db.session.add(new_resume)
                    db.session.commit()
                    return jsonify({"response": "Thank you! I have collected all the necessary information. Generating your professional PDF resume now...", "status": "finished"})
                else:
                    return jsonify({"response": "Error generating PDF.", "status": "error"})
    
    return jsonify({"response": "I didn't understand that.", "status": "error"})

@app.route('/delete_resume/<int:resume_id>', methods=['POST'])
@login_required
def delete_resume(resume_id):
    resume = Resume.query.get_or_404(resume_id)
    
    # Strict Authorization Check
    if resume.user_id != current_user.id and not current_user.is_admin:
        flash('You are not authorized to delete this resume.')
        return redirect(url_for('dashboard'))
    
    # 1. Delete Physical File
    try:
        data = json.loads(resume.content_json)
        file_path = data.get('file_path')
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
    except Exception as e:
        print(f"Error deleting file: {e}")
        # We proceed to delete the record even if file deletion fails (e.g. file already gone)

    # 2. Delete DB Record and Update Analytics (Implicit via count)
    db.session.delete(resume)
    db.session.commit()
    
    flash('Resume deleted successfully.')
    return redirect(url_for('dashboard'))


# CLI command to init db
@app.cli.command("init-db")
def init_db_command():
    with app.app_context():
        db.create_all()
        print("Database initialized!")

if __name__ == '__main__':
    app.run(debug=True)
