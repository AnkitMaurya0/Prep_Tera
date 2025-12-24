from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3
import hashlib
import google.generativeai as genai
import json
from datetime import datetime
import os
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

# Load environment variables if .env file exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'your-secret-key-here-change-this-in-production'

# Gemini API configuration - Use environment variable first, then fallback
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'AIzaSyBvlSsQGPNG59Yl_j0ezaC3pBSiCYn33AE')
genai.configure(api_key=GEMINI_API_KEY)

# Initialize the Gemini model with fallback options
MODEL_OPTIONS = [
    'gemini-1.5-flash',
    'gemini-1.5-flash-latest', 
    'gemini-1.5-pro-latest',
    'gemini-2.0-flash-exp',
    'gemini-pro'
]

def get_working_model():
    """Find the first working model from our options"""
    for model_name in MODEL_OPTIONS:
        try:
            model = genai.GenerativeModel(model_name)
            # Test the model with a simple request
            test_response = model.generate_content("Hello")
            print(f"Successfully initialized model: {model_name}")
            return model, model_name
        except Exception as e:
            print(f"Model {model_name} failed: {str(e)}")
            continue
    
    raise Exception("No working Gemini models found. Please check your API key and available models.")

try:
    model, current_model_name = get_working_model()
except Exception as e:
    print(f"Error initializing Gemini model: {e}")
    model = None
    current_model_name = None

# Database configuration
DATABASE = 'preptera.db'

def get_db():
    """Get database connection"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with schema"""
    with app.app_context():
        conn = get_db()
        with open('schema.sql', 'r') as f:
            conn.executescript(f.read())
        
        # Insert default membership plans
        memberships = [
            ('Basic', 29.0, json.dumps([
                'Short Answer Generation',
                'Basic MCQ Practice', 
                'PDF Export'
            ])),
            ('Advanced', 49.0, json.dumps([
                'Short & Long Answers',
                'Advanced MCQ Generator',
                'PDF & Word Export',
                'Progress Dashboard'
            ])),
            ('Premium', 99.0, json.dumps([
                'Everything in Advanced',
                'Custom Study Plans',
                'Priority Support',
                'Early Access to New Features'
            ]))
        ]
        
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM memberships')
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                'INSERT INTO memberships (name, price, features) VALUES (?, ?, ?)',
                memberships
            )
            conn.commit()
        conn.close()

def login_required(f):
    """Decorator to require login for protected routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def get_gemini_response(prompt, max_tokens=500):
    """Get response from Gemini API with proper error handling"""
    try:
        if model is None:
            return "Error: Gemini model not available. Please check your API key."
        
        response = model.generate_content(prompt)
        return response.text.strip()
        
    except Exception as e:
        return f"Error generating content: {str(e)}"

def format_exam_prompt(question, question_type="general"):
    """Format the question with exam-specific instructions"""
    if question_type == "short":
        base_prompt = """I will give you exam questions. Please generate answers in simple English and in a human-written style, suitable for a student answer sheet.

GUIDELINES FOR SHORT ANSWERS (4 MARKS):
1. Write only what the question asks. Do NOT add extra sections (e.g., Advantages/Disadvantages) unless the question explicitly requires them.
2. Keep answers short and focused: about 4–6 sentences or ~80–100 words total.
3. If the question asks for **definition or explanation**, use a **bold heading** (e.g., **Definition**) and write a concise paragraph.
4. If the question asks for **importance, significance, or uses**, write 4–5 short points in bullet or numbered format under a **bold heading** (e.g., **Importance/Significance**).
5. For comparisons, differences, or classifications, use a simple table with 5–6 points.
6. Use simple, natural English; write like a student in an exam (no AI tone, no copied text).
7. Avoid unnecessary details — provide concise, exam-oriented points sufficient to score full marks.
8. Preserve formatting: use **double asterisks** for headings and plain paragraphs or bullets as instructed above.

Question: """

    elif question_type == "long":
        base_prompt = """I will give you exam questions. Please generate answers in simple English and human-written style, suitable for a student answer sheet.

GUIDELINES FOR LONG ANSWERS (6–10 MARKS):
1. Write in a structured format with an **Introduction**, **Explanation/Body**, and **Conclusion**.
2. Use **point-wise format** wherever appropriate to explain key points clearly.
3. Answer length should be around 400–500 words (~2 pages) for comprehensive coverage.
4. Use simple English, avoid AI tone, and write as if a student is answering in their own words.
5. Do not make answers look copied from the internet. Explain concepts in your own way.
6. Use **bold text** for headings (e.g., **Introduction**, **Explanation**, **Conclusion**) and bullets or numbered points inside the body wherever needed.
7. Avoid unnecessary details — focus on clarity, relevance, and exam-oriented content.

Question: """


    
    elif question_type == "quiz":
        base_prompt = """Generate multiple choice questions about the following topic/subject.

FORMATTING REQUIREMENTS:
1. Format each question as:
Q1. [Question]
A) [Option A]
B) [Option B] 
C) [Option C]
D) [Option D]
Correct Answer: [Letter]

2. Make questions challenging but fair for exam preparation
3. Include a variety of difficulty levels
4. Cover different aspects of the topic

Subject/Topic: """
    
    else:
        base_prompt = """Provide a helpful, educational answer for the following question: """
    
    return base_prompt + question

# Routes

@app.route('/')
def home():
    """Home page"""
    return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please fill in all fields', 'error')
            return render_template('login.html')
        
        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE email = ?', (email,)
        ).fetchone()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup page"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not name or not email or not password:
            flash('Please fill in all fields', 'error')
            return render_template('signup.html')
        
        conn = get_db()
        
        # Check if user already exists
        existing_user = conn.execute(
            'SELECT id FROM users WHERE email = ?', (email,)
        ).fetchone()
        
        if existing_user:
            flash('Email already registered', 'error')
            conn.close()
            return render_template('signup.html')
        
        # Create new user
        hashed_password = generate_password_hash(password)
        try:
            conn.execute(
                'INSERT INTO users (name, email, password) VALUES (?, ?, ?)',
                (name, email, hashed_password)
            )
            conn.commit()
            flash('Account created successfully! Please login.', 'success')
            conn.close()
            return redirect(url_for('login'))
        except Exception as e:
            flash('Error creating account', 'error')
            conn.close()
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out', 'success')
    return redirect(url_for('home'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Dashboard page"""
    return render_template('dashboard.html')

@app.route('/quiz', methods=['GET', 'POST'])
@app.route('/quiz.html', methods=['GET', 'POST'])
@login_required
def quiz():
    """Quiz generation page"""
    if request.method == 'POST':
        subject = request.form.get('subject')
        count = int(request.form.get('count', 10))
        
        if not subject:
            flash('Please enter a subject or syllabus', 'error')
            return render_template('quiz.html')
        
        # Generate quiz using Gemini with formatted prompt
        quiz_prompt = format_exam_prompt(f"Generate {count} multiple choice questions about: {subject}", "quiz")
        quiz_content = get_gemini_response(quiz_prompt, max_tokens=count * 100)
        
        if quiz_content.startswith('Error:'):
            flash(quiz_content, 'error')
            return render_template('quiz.html')
        
        # Save to database with better error handling
        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO quizzes (user_id, subject, question, options, answer) VALUES (?, ?, ?, ?, ?)',
                (session['user_id'], subject, quiz_content, json.dumps([]), quiz_content)
            )
            conn.commit()
            flash('Quiz generated successfully!', 'success')
        except Exception as e:
            flash(f'Error saving quiz: {str(e)}', 'error')
            print(f"Database error: {e}")  # For debugging
        finally:
            conn.close()
        
        return render_template('quiz.html', quiz_content=quiz_content, subject=subject)
    
    return render_template('quiz.html')

@app.route('/short_question', methods=['GET', 'POST'])
@app.route('/short_question.html', methods=['GET', 'POST'])
@login_required
def short_question():
    """Short questions page"""
    if request.method == 'POST':
        questions = []
        
        # Handle both form field names (from HTML) and direct input
        for i in range(1, 11):
            # Try different possible field names
            question = (request.form.get(f'question_{i}') or 
                       request.form.get(f'question{i}') or
                       request.form.get(f'q{i}'))
            
            if question and question.strip():
                questions.append(question.strip())
        
        # Also check for direct input fields without numbers
        form_keys = list(request.form.keys())
        for key in form_keys:
            if key not in [f'question_{i}' for i in range(1, 11)]:
                value = request.form.get(key)
                if value and value.strip() and value.strip() not in questions:
                    questions.append(value.strip())
        
        if not questions:
            flash('Please enter at least one question', 'error')
            return render_template('short_question.html')
        
        answers = []
        conn = get_db()
        
        for question in questions:
            # Use the formatted exam prompt for short questions
            prompt = format_exam_prompt(question, "short")
            answer = get_gemini_response(prompt, max_tokens=200)
            answers.append({'question': question, 'answer': answer})
            
            # Save to database with better error handling
            try:
                conn.execute(
                    'INSERT INTO short_questions (user_id, question, answer) VALUES (?, ?, ?)',
                    (session['user_id'], question, answer)
                )
                print(f"Saved question: {question[:50]}...")  # Debug log
            except Exception as e:
                flash(f'Error saving question: {str(e)}', 'error')
                print(f"Database error: {e}")  # For debugging
        
        try:
            conn.commit()
            flash(f'{len(questions)} questions processed successfully!', 'success')
        except Exception as e:
            flash(f'Error saving to database: {str(e)}', 'error')
        finally:
            conn.close()
        
        return render_template('short_question.html', answers=answers)
    
    return render_template('short_question.html')

@app.route('/long_question', methods=['GET', 'POST'])
@app.route('/long_question.html', methods=['GET', 'POST'])
@login_required
def long_question():
    """Long questions page"""
    if request.method == 'POST':
        questions = []
        
        # Handle form input more flexibly
        for i in range(1, 6):
            question = (request.form.get(f'question_{i}') or 
                       request.form.get(f'question{i}') or
                       request.form.get(f'q{i}'))
            
            if question and question.strip():
                questions.append(question.strip())
        
        # Check for other form fields
        form_keys = list(request.form.keys())
        for key in form_keys:
            if key not in [f'question_{i}' for i in range(1, 6)]:
                value = request.form.get(key)
                if value and value.strip() and value.strip() not in questions:
                    questions.append(value.strip())
        
        if not questions:
            flash('Please enter at least one question', 'error')
            return render_template('long_question.html')
        
        answers = []
        conn = get_db()
        
        for question in questions:
            # Use the formatted exam prompt for long questions
            prompt = format_exam_prompt(question, "long")
            answer = get_gemini_response(prompt, max_tokens=400)
            answers.append({'question': question, 'answer': answer})
            
            # Save to database
            try:
                conn.execute(
                    'INSERT INTO long_questions (user_id, question, answer) VALUES (?, ?, ?)',
                    (session['user_id'], question, answer)
                )
                print(f"Saved long question: {question[:50]}...")  # Debug log
            except Exception as e:
                flash(f'Error saving question: {str(e)}', 'error')
                print(f"Database error: {e}")
        
        try:
            conn.commit()
            flash(f'{len(questions)} long questions processed successfully!', 'success')
        except Exception as e:
            flash(f'Error saving to database: {str(e)}', 'error')
        finally:
            conn.close()
        
        return render_template('long_question.html', answers=answers)
    
    return render_template('long_question.html')

@app.route('/notes', methods=['GET', 'POST'])
@app.route('/notes.html', methods=['GET', 'POST'])
@login_required
def notes():
    """Notes page"""
    if request.method == 'POST':
        title = request.form.get('title') or request.form.get('note-title')
        content = request.form.get('content') or request.form.get('note-content')
        
        if not title or not content:
            flash('Please fill in both title and content', 'error')
            return render_template('notes.html')
        
        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO notes (user_id, subject, content) VALUES (?, ?, ?)',
                (session['user_id'], title, content)
            )
            conn.commit()
            flash('Note saved successfully!', 'success')
        except Exception as e:
            flash(f'Error saving note: {str(e)}', 'error')
            print(f"Database error: {e}")
        finally:
            conn.close()
    
    # Get saved notes
    conn = get_db()
    try:
        notes = conn.execute(
            'SELECT * FROM notes WHERE user_id = ? ORDER BY created_at DESC',
            (session['user_id'],)
        ).fetchall()
    except Exception as e:
        notes = []
        flash(f'Error loading notes: {str(e)}', 'error')
    finally:
        conn.close()
    
    return render_template('notes.html', notes=notes)

@app.route('/progress')
@app.route('/progress.html')
@login_required
def progress():
    """Progress tracking page"""
    conn = get_db()
    
    # Get user statistics with error handling
    stats = {}
    
    try:
        # Count questions solved
        quiz_count = conn.execute(
            'SELECT COUNT(*) FROM quizzes WHERE user_id = ?', (session['user_id'],)
        ).fetchone()[0]
        
        short_count = conn.execute(
            'SELECT COUNT(*) FROM short_questions WHERE user_id = ?', (session['user_id'],)
        ).fetchone()[0]
        
        long_count = conn.execute(
            'SELECT COUNT(*) FROM long_questions WHERE user_id = ?', (session['user_id'],)
        ).fetchone()[0]
        
        stats['total_questions'] = quiz_count + short_count + long_count
        stats['quiz_count'] = quiz_count
        stats['short_count'] = short_count
        stats['long_count'] = long_count
        
        # Get recent activities
        activities = []
        
        # Recent quizzes
        recent_quizzes = conn.execute(
            'SELECT subject, created_at FROM quizzes WHERE user_id = ? ORDER BY created_at DESC LIMIT 5',
            (session['user_id'],)
        ).fetchall()
        
        for quiz in recent_quizzes:
            activities.append({
                'type': 'quiz',
                'title': f"{quiz['subject']} Quiz",
                'time': quiz['created_at'],
                'score': '92%'  # Mock score
            })
            
    except Exception as e:
        stats = {'total_questions': 0, 'quiz_count': 0, 'short_count': 0, 'long_count': 0}
        activities = []
        flash(f'Error loading progress data: {str(e)}', 'error')
    finally:
        conn.close()
    
    return render_template('progress.html', stats=stats, activities=activities)

@app.route('/membership')
@app.route('/membership.html')
@login_required
def membership():
    """Membership plans page"""
    conn = get_db()
    
    try:
        # Get membership plans
        plans = conn.execute('SELECT * FROM memberships ORDER BY price').fetchall()
        
        # Get user's payment history (mock data for now)
        payments = [
            {
                'date': 'Jan 15, 2025',
                'plan': 'Basic Plan',
                'amount': '₹29.00',
                'status': 'Paid'
            },
            {
                'date': 'Dec 15, 2024',
                'plan': 'Basic Plan',
                'amount': '₹29.00',
                'status': 'Paid'
            }
        ]
    except Exception as e:
        plans = []
        payments = []
        flash(f'Error loading membership data: {str(e)}', 'error')
    finally:
        conn.close()
    
    return render_template('membership.html', plans=plans, payments=payments)

# PDF Export functionality
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from flask import send_file
import io

@app.route('/export/short_questions/pdf')
@login_required
def export_short_questions_pdf():
    """Export short questions to PDF"""
    conn = get_db()
    try:
        questions = conn.execute(
            'SELECT question, answer FROM short_questions WHERE user_id = ? ORDER BY created_at DESC LIMIT 10',
            (session['user_id'],)
        ).fetchall()
        
        if not questions:
            flash('No questions to export', 'error')
            return redirect(url_for('short_question'))
        
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
        )
        question_style = ParagraphStyle(
            'QuestionStyle',
            parent=styles['Normal'],
            fontSize=12,
            spaceAfter=10,
            textColor='blue'
        )
        answer_style = ParagraphStyle(
            'AnswerStyle',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=20,
            leftIndent=20
        )
        
        # Add title
        story.append(Paragraph("Short Answer Questions - Preptera", title_style))
        story.append(Spacer(1, 12))
        
        # Add questions and answers
        for i, q in enumerate(questions, 1):
            story.append(Paragraph(f"Q{i}: {q['question']}", question_style))
            # Clean up the answer text and format it
            clean_answer = q['answer'].replace('**', '').replace('\n', '<br/>')
            story.append(Paragraph(f"Answer: {clean_answer}", answer_style))
            story.append(Spacer(1, 12))
        
        doc.build(story)
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f'short_questions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
            mimetype='application/pdf'
        )
        
    except Exception as e:
        flash(f'Error exporting PDF: {str(e)}', 'error')
        return redirect(url_for('short_question'))
    finally:
        conn.close()

@app.route('/export/long_questions/pdf')
@login_required
def export_long_questions_pdf():
    """Export long questions to PDF"""
    conn = get_db()
    try:
        questions = conn.execute(
            'SELECT question, answer FROM long_questions WHERE user_id = ? ORDER BY created_at DESC LIMIT 5',
            (session['user_id'],)
        ).fetchall()
        
        if not questions:
            flash('No questions to export', 'error')
            return redirect(url_for('long_question'))
        
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
        )
        question_style = ParagraphStyle(
            'QuestionStyle',
            parent=styles['Normal'],
            fontSize=12,
            spaceAfter=10,
            textColor='blue'
        )
        answer_style = ParagraphStyle(
            'AnswerStyle',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=20,
            leftIndent=20
        )
        
        # Add title
        story.append(Paragraph("Long Answer Questions - Preptera", title_style))
        story.append(Spacer(1, 12))
        
        # Add questions and answers
        for i, q in enumerate(questions, 1):
            story.append(Paragraph(f"Q{i}: {q['question']}", question_style))
            # Clean up the answer text and format it
            clean_answer = q['answer'].replace('**', '').replace('\n', '<br/>')
            story.append(Paragraph(f"Answer: {clean_answer}", answer_style))
            story.append(Spacer(1, 24))
        
        doc.build(story)
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f'long_questions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
            mimetype='application/pdf'
        )
        
    except Exception as e:
        flash(f'Error exporting PDF: {str(e)}', 'error')
        return redirect(url_for('long_question'))
    finally:
        conn.close()

@app.route('/export/quiz/pdf')
@login_required
def export_quiz_pdf():
    """Export quiz to PDF"""
    conn = get_db()
    try:
        # Get the most recent quiz for this user
        quiz = conn.execute(
            'SELECT subject, question FROM quizzes WHERE user_id = ? ORDER BY created_at DESC LIMIT 1',
            (session['user_id'],)
        ).fetchone()
        
        if not quiz:
            flash('No quiz to export', 'error')
            return redirect(url_for('quiz'))
        
        # Create PDF in memory
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        subject_style = ParagraphStyle(
            'SubjectStyle',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=20,
            textColor='blue'
        )
        question_style = ParagraphStyle(
            'QuestionStyle',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=15,
            leftIndent=0
        )
        
        # Add title
        story.append(Paragraph("Quiz - Preptera", title_style))
        story.append(Paragraph(f"Subject: {quiz['subject']}", subject_style))
        story.append(Spacer(1, 20))
        
        # Process and add quiz content
        quiz_text = quiz['question']
        # Split by lines and format questions
        lines = quiz_text.split('\n')
        for line in lines:
            if line.strip():
                story.append(Paragraph(line.strip(), question_style))
                story.append(Spacer(1, 6))
        
        doc.build(story)
        buffer.seek(0)
        
        return send_file(
            buffer,
            as_attachment=True,
            download_name=f'quiz_{quiz["subject"].replace(" ", "_")}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf',
            mimetype='application/pdf'
        )
        
    except Exception as e:
        flash(f'Error exporting PDF: {str(e)}', 'error')
        return redirect(url_for('quiz'))
    finally:
        conn.close()

# API Routes for AJAX requests

@app.route('/api/generate_quiz', methods=['POST'])
@login_required
def api_generate_quiz():
    """API endpoint to generate quiz"""
    data = request.get_json()
    subject = data.get('subject')
    count = data.get('count', 10)
    
    if not subject:
        return jsonify({'error': 'Subject is required'}), 400
    
    quiz_prompt = format_exam_prompt(f"Generate {count} multiple choice questions about: {subject}", "quiz")
    quiz_content = get_gemini_response(quiz_prompt, max_tokens=count * 100)
    
    if quiz_content.startswith('Error:'):
        return jsonify({'error': quiz_content}), 500
    
    return jsonify({'quiz_content': quiz_content})

@app.route('/api/save_note', methods=['POST'])
@login_required
def api_save_note():
    """API endpoint to save note"""
    data = request.get_json()
    title = data.get('title')
    content = data.get('content')
    
    if not title or not content:
        return jsonify({'error': 'Title and content are required'}), 400
    
    conn = get_db()
    try:
        conn.execute(
            'INSERT INTO notes (user_id, subject, content) VALUES (?, ?, ?)',
            (session['user_id'], title, content)
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'message': 'Note saved successfully'})
    except Exception as e:
        return jsonify({'error': f'Failed to save note: {str(e)}'}), 500

# Debug route to check database
@app.route('/debug/db')
@login_required
def debug_db():
    """Debug route to check database tables"""
    if not app.debug:
        return "Debug mode only", 403
    
    conn = get_db()
    try:
        # Check if tables exist
        tables = conn.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
        """).fetchall()
        
        table_info = {}
        for table in tables:
            table_name = table['name']
            count = conn.execute(f'SELECT COUNT(*) FROM {table_name}').fetchone()[0]
            table_info[table_name] = count
            
        return jsonify({
            'tables': table_info,
            'user_id': session.get('user_id'),
            'gemini_model': current_model_name,
            'gemini_key_set': bool(GEMINI_API_KEY and GEMINI_API_KEY.startswith('AIza'))
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        conn.close()

# Error handlers

@app.errorhandler(404)
def not_found(error):
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>404 - Page Not Found</title>
        <style>
            body {{ font-family: Arial, sans-serif; text-align: center; margin-top: 50px; }}
            h1 {{ color: #333; }}
            p {{ color: #666; }}
            a {{ color: #007bff; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
        <h1>404 - Page Not Found</h1>
        <p>The page you are looking for does not exist.</p>
        <a href="/">Go back to Home</a>
    </body>
    </html>
    """, 404

@app.errorhandler(500)
def internal_error(error):
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>500 - Internal Server Error</title>
        <style>
            body {{ font-family: Arial, sans-serif; text-align: center; margin-top: 50px; }}
            h1 {{ color: #d32f2f; }}
            p {{ color: #666; }}
            a {{ color: #007bff; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
        </style>
    </head>
    <body>
        <h1>500 - Internal Server Error</h1>
        <p>Something went wrong on our end. Please try again later.</p>
        <a href="/">Go back to Home</a>
    </body>
    </html>
    """, 500

# Template filters

@app.template_filter('datetime')
def datetime_filter(value):
    """Format datetime for templates"""
    if isinstance(value, str):
        try:
            dt = datetime.strptime(value, '%Y-%m-%d %H:%M:%S')
        except:
            return value
    else:
        dt = value
    return dt.strftime('%B %d, %Y at %I:%M %p')

# Context processors

@app.context_processor
def inject_user():
    """Inject user data into all templates"""
    if 'user_id' in session:
        return {
            'current_user': {
                'id': session['user_id'],
                'name': session.get('user_name', 'User')
            }
        }
    return {}

if __name__ == '__main__':
    # Initialize database
    try:
        init_db()
        print("Database initialized successfully!")
    except Exception as e:
        print(f"Error initializing database: {e}")
    
    # Print Gemini model status
    if model:
        print(f"✅ Gemini model '{current_model_name}' initialized successfully!")
    else:
        print("❌ Failed to initialize Gemini model. Check your API key.")
    
    # Run the application
    app.run(debug=True, host='0.0.0.0', port=5000)