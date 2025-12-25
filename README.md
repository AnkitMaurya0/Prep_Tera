# Preptera 📚

An AI-powered exam preparation and study platform that leverages Google's Gemini AI to generate personalized exam questions, answers, quizzes, and study materials for students.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [System Workflow](#system-workflow)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Database Schema](#database-schema)
- [API Endpoints](#api-endpoints)
- [Security Features](#security-features)
- [Technologies Used](#technologies-used)
- [Future Enhancements](#future-enhancements)

## 🎯 Overview

Preptera is a comprehensive exam preparation platform that uses artificial intelligence to help students prepare for exams more effectively. The platform generates human-like answers for short and long questions, creates multiple-choice quizzes, and provides tools for note-taking and progress tracking.

### Key Highlights

- **AI-Powered Content Generation**: Uses Google Gemini AI for intelligent content creation
- **Exam-Oriented Answers**: Generates answers formatted specifically for exam requirements
- **Multi-Format Support**: Short answers (4 marks), long answers (6-10 marks), and MCQ quizzes
- **PDF Export**: Export generated content to professional PDF documents
- **Progress Tracking**: Monitor learning progress and statistics
- **Membership Tiers**: Flexible subscription plans with different feature sets

## ✨ Features

### Core Features

#### 1. **Short Answer Generation** (4 Marks)
- Generate concise, exam-style answers (80-100 words)
- Structured formatting with headings and bullet points
- Support for multiple questions simultaneously (up to 10)
- Automatic answer formatting based on question type

#### 2. **Long Answer Generation** (6-10 Marks)
- Comprehensive answers (400-500 words)
- Structured with Introduction, Explanation, and Conclusion
- Point-wise format for clarity
- Professional academic writing style

#### 3. **Quiz Generator**
- Generate multiple-choice questions (MCQs)
- Customizable question count (default: 10)
- Subject/topic-based generation
- Includes correct answers for self-assessment

#### 4. **Notes Management**
- Create and save study notes
- Organize notes by subject/topic
- View notes history with timestamps
- Rich text formatting support

#### 5. **Progress Dashboard**
- Track total questions solved
- View statistics by question type
- Recent activity timeline
- Performance analytics

#### 6. **PDF Export**
- Export short questions to PDF
- Export long questions to PDF
- Export quizzes to PDF
- Professional formatting with ReportLab

#### 7. **Membership Plans**
- **Basic Plan** (₹29/month): Short answers, basic MCQ, PDF export
- **Advanced Plan** (₹49/month): Short & long answers, advanced MCQ, PDF & Word export, progress dashboard
- **Premium Plan** (₹99/month): All features, custom study plans, priority support, early access

### User Management

- Secure registration with password hashing
- Session-based authentication
- Role-based access control
- Password recovery system
- Profile management

## 🏗️ Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT LAYER                             │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐  ┌──────────┐    │
│  │  Web      │  │  Mobile   │  │  Desktop  │  │ Browsers │    │
│  │  Users    │  │  Users    │  │  Users    │  │          │    │
│  └─────┬─────┘  └─────┬─────┘  └─────┬─────┘  └─────┬────┘    │
└────────┼──────────────┼──────────────┼──────────────┼──────────┘
         │              │              │              │
         └──────────────┴──────────────┴──────────────┘
                            │
                      HTTP/HTTPS
                            │
┌───────────────────────────▼──────────────────────────────────────┐
│                    PRESENTATION LAYER                             │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │         Flask Web Application (app.py)                   │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │    │
│  │  │  Routes  │  │ Sessions │  │Templates │  │  Static │ │    │
│  │  │ Handler  │  │ Manager  │  │  Engine  │  │  Assets │ │    │
│  │  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │    │
│  │  ┌──────────────────────────────────────────────────────┐│   │
│  │  │   Authentication & Authorization Middleware          ││   │
│  │  └──────────────────────────────────────────────────────┘│   │
│  └─────────────────────────────────────────────────────────┘    │
└───────────────────────────┬──────────────────────────────────────┘
                            │
┌───────────────────────────▼──────────────────────────────────────┐
│                   BUSINESS LOGIC LAYER                            │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐   │
│  │  Auth Service  │  │ Question Gen   │  │  Quiz Generator  │   │
│  │  - Login       │  │  - Short Q&A   │  │  - MCQ Creator   │   │
│  │  - Register    │  │  - Long Q&A    │  │  - Subject-based │   │
│  │  - Logout      │  │  - Formatting  │  │  - Answer Key    │   │
│  └────────────────┘  └────────────────┘  └──────────────────┘   │
│  ┌────────────────┐  ┌────────────────┐  ┌──────────────────┐   │
│  │  Notes Service │  │ Progress Track │  │  Export Service  │   │
│  │  - CRUD Ops    │  │  - Statistics  │  │  - PDF Gen       │   │
│  │  - Search      │  │  - Analytics   │  │  - Formatting    │   │
│  └────────────────┘  └────────────────┘  └──────────────────┘   │
│  ┌────────────────┐  ┌────────────────┐                         │
│  │ Membership Mgr │  │  Prompt Engine │                         │
│  │  - Plans       │  │  - Short Q     │                         │
│  │  - Billing     │  │  - Long Q      │                         │
│  └────────────────┘  │  - Quiz Format │                         │
│                      └────────────────┘                          │
└───────────────────────────┬──────────────────────────────────────┘
                            │
                            ├────────────────┬──────────────────┐
                            ▼                ▼                  ▼
┌────────────────────────────────┐  ┌─────────────────┐  ┌─────────────┐
│       DATA LAYER               │  │   AI LAYER      │  │ FILE SYSTEM │
│  ┌──────────────────────────┐ │  │  ┌───────────┐  │  │ ┌─────────┐ │
│  │  SQLite (preptera.db)    │ │  │  │  Gemini   │  │  │ │ Static  │ │
│  │  ┌──────┐  ┌───────────┐ │ │  │  │    AI     │  │  │ │  Files  │ │
│  │  │Users │  │Short Qs   │ │ │  │  │  Models   │  │  │ └─────────┘ │
│  │  └──────┘  └───────────┘ │ │  │  │           │  │  │ ┌─────────┐ │
│  │  ┌──────┐  ┌───────────┐ │ │  │  │ - Flash   │  │  │ │Templates│ │
│  │  │Long  │  │  Quizzes  │ │ │  │  │ - Pro     │  │  │ └─────────┘ │
│  │  │Qs    │  └───────────┘ │ │  │  │ - Exp     │  │  │             │
│  │  └──────┘  ┌───────────┐ │ │  │  └───────────┘  │  │             │
│  │  ┌──────┐  │  Notes    │ │ │  │                 │  │             │
│  │  │Member│  └───────────┘ │ │  └─────────────────┘  └─────────────┘
│  │  │ships │                │ │
│  │  └──────┘                │ │
│  └──────────────────────────┘ │
└────────────────────────────────┘
                 │
┌────────────────▼─────────────────┐
│    EXTERNAL SERVICES             │
│  ┌────────────────────────────┐ │
│  │  Google Gemini API         │ │
│  │  - Content Generation      │ │
│  │  - Model Selection         │ │
│  │  - Fallback Handling       │ │
│  └────────────────────────────┘ │
└──────────────────────────────────┘
```

## 🔄 System Workflow

### 1. User Registration & Authentication Flow

```
┌─────────┐
│  Start  │
└────┬────┘
     │
     ▼
┌─────────────────┐
│ User visits     │
│ signup page     │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Fill form:      │
│ - Name          │
│ - Email         │
│ - Password      │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Check if email  │
│ already exists  │
└────┬────────────┘
     │
     ├─── Yes ───┐
     │           ▼
     │      ┌─────────────┐
     │      │ Show error  │
     │      │ message     │
     │      └─────────────┘
     │ No
     ▼
┌─────────────────┐
│ Hash password   │
│ with Werkzeug   │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Insert user     │
│ into database   │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Success! Show   │
│ login prompt    │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ User logs in    │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Verify email &  │
│ password hash   │
└────┬────────────┘
     │
     ├─── Invalid ───┐
     │               ▼
     │          ┌─────────────┐
     │          │ Show error  │
     │          └─────────────┘
     │ Valid
     ▼
┌─────────────────┐
│ Create session  │
│ - user_id       │
│ - user_name     │
└────┬────────────┘
     │
     ▼
┌─────────────────┐
│ Redirect to     │
│ Dashboard       │
└────┬────────────┘
     │
     ▼
┌─────────┐
│   End   │
└─────────┘
```

### 2. AI Question Generation Flow

```
┌──────────────────┐
│ User accesses    │
│ question page    │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Select type:     │
│ - Short (4 mk)   │
│ - Long (6-10 mk) │
│ - Quiz (MCQ)     │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Enter questions/ │
│ topic/syllabus   │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ System formats   │
│ prompt based on  │
│ question type    │
└────┬─────────────┘
     │
     ├─────────────┬─────────────┬──────────────┐
     │             │             │              │
     ▼             ▼             ▼              ▼
┌──────────┐  ┌─────────┐  ┌──────────┐  ┌──────────┐
│  Short   │  │  Long   │  │   Quiz   │  │  Notes   │
│  Prompt  │  │ Prompt  │  │  Prompt  │  │  Save    │
└────┬─────┘  └────┬────┘  └────┬─────┘  └────┬─────┘
     │             │             │              │
     └─────────────┴─────────────┴──────────────┘
                      │
                      ▼
            ┌──────────────────┐
            │ Initialize       │
            │ Gemini AI model  │
            └────┬─────────────┘
                 │
                 ▼
            ┌──────────────────┐
            │ Check available  │
            │ models:          │
            │ - Flash          │
            │ - Pro            │
            │ - Exp            │
            └────┬─────────────┘
                 │
                 ▼
            ┌──────────────────┐
            │ Send prompt to   │
            │ Gemini API       │
            └────┬─────────────┘
                 │
                 ▼
            ┌──────────────────┐      ┌─────────────┐
            │ API Response OK? │─────►│ Show error  │
            └────┬─────────────┘ No   │ message     │
                 │ Yes                └─────────────┘
                 ▼
            ┌──────────────────┐
            │ Parse & format   │
            │ AI response      │
            └────┬─────────────┘
                 │
                 ▼
            ┌──────────────────┐
            │ Save to database:│
            │ - Question       │
            │ - Answer         │
            │ - User ID        │
            │ - Timestamp      │
            └────┬─────────────┘
                 │
                 ▼
            ┌──────────────────┐
            │ Display formatted│
            │ answer to user   │
            └────┬─────────────┘
                 │
                 ▼
            ┌──────────────────┐
            │ Offer export     │
            │ options (PDF)    │
            └──────────────────┘
```

### 3. Progress Tracking & Analytics Flow

```
┌──────────────────┐
│ User accesses    │
│ Progress page    │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Fetch user data  │
│ from database    │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Calculate stats: │
│                  │
├──────────────────┤
│ SELECT COUNT(*)  │
│ FROM quizzes     │
│ WHERE user_id=?  │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ SELECT COUNT(*)  │
│ FROM short_qs    │
│ WHERE user_id=?  │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ SELECT COUNT(*)  │
│ FROM long_qs     │
│ WHERE user_id=?  │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Aggregate data:  │
│ - Total Qs       │
│ - Quiz count     │
│ - Short count    │
│ - Long count     │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Fetch recent     │
│ activities       │
│ (last 5 items)   │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Format data for  │
│ visualization    │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Render progress  │
│ dashboard with:  │
│ - Stats cards    │
│ - Activity feed  │
│ - Charts/graphs  │
└──────────────────┘
```

### 4. PDF Export Flow

```
┌──────────────────┐
│ User clicks      │
│ Export PDF       │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Identify content │
│ type to export   │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Fetch relevant   │
│ data from DB     │
│ (last N items)   │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐      ┌─────────────┐
│ Data found?      │─────►│ Show error: │
└────┬─────────────┘ No   │ No content  │
     │ Yes                └─────────────┘
     ▼
┌──────────────────┐
│ Create PDF in    │
│ memory (BytesIO) │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Initialize       │
│ ReportLab doc    │
│ with styles      │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Add title &      │
│ header info      │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Loop through     │
│ questions/items  │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Format each:     │
│ - Question       │
│ - Answer         │
│ - Spacing        │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Clean markdown   │
│ formatting (**, │
│ newlines, etc.)  │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Build PDF doc    │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ Send file to     │
│ user browser     │
│ with download    │
│ headers          │
└────┬─────────────┘
     │
     ▼
┌──────────────────┐
│ User downloads   │
│ PDF file         │
└──────────────────┘
```

## 📁 Project Structure

```
preptera/
│
├── app.py                          # Main Flask application
├── init_db.py                      # Database initialization script
├── schema.sql                      # Database schema definition
├── preptera.db                     # SQLite database
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (API keys)
├── .gitignore                      # Git ignore file
│
├── static/                         # Static assets
│   ├── css/
│   │   ├── style.css              # Main stylesheet
│   │   ├── dashboard.css          # Dashboard styles
│   │   ├── questions.css          # Question page styles
│   │   └── responsive.css         # Mobile responsive styles
│   │
│   ├── js/
│   │   ├── main.js                # Main JavaScript
│   │   ├── quiz.js                # Quiz functionality
│   │   ├── questions.js           # Question handlers
│   │   └── export.js              # Export functionality
│   │
│   └── images/
│       ├── logo.png
│       ├── hero-banner.jpg
│       └── icons/
│
└── templates/                      # HTML templates (Jinja2)
    ├── base.html                   # Base template
    ├── home.html                   # Landing page
    ├── login.html                  # Login page
    ├── signup.html                 # Registration page
    │
    ├── dashboard.html              # Main dashboard
    ├── short_question.html         # Short answer generator
    ├── long_question.html          # Long answer generator
    ├── quiz.html                   # Quiz generator
    ├── notes.html                  # Notes management
    ├── progress.html               # Progress tracking
    └── membership.html             # Membership plans
```

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- SQLite3
- Google Gemini API key

### Step-by-Step Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/preptera.git
   cd preptera
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   
   Create a `.env` file in the root directory:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   SECRET_KEY=your_secret_key_here
   FLASK_ENV=development
   ```

5. **Initialize database**
   ```bash
   python init_db.py
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   - Open browser: `http://localhost:5000`
   - Create an account and start using Preptera!

## ⚙️ Configuration

### Gemini API Configuration

The application supports multiple Gemini models with automatic fallback:

```python
MODEL_OPTIONS = [
    'gemini-1.5-flash',          # Fastest, recommended
    'gemini-1.5-flash-latest',   
    'gemini-1.5-pro-latest',     # Most capable
    'gemini-2.0-flash-exp',      # Experimental
    'gemini-pro'                 # Legacy fallback
]
```

### Getting Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Create a new API key
4. Copy the key to your `.env` file

### Secret Key Configuration

For production, generate a secure secret key:

```python
import secrets
print(secrets.token_hex(32))
```

Update `app.py`:
```python
app.secret_key = 'your-generated-secret-key'
```

### Database Configuration

Default SQLite database location:
```python
DATABASE = 'preptera.db'
```

For production, consider PostgreSQL:
```python
DATABASE_URL = 'postgresql://user:password@localhost/preptera'
```

## 📊 Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Short Questions Table
```sql
CREATE TABLE short_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### Long Questions Table
```sql
CREATE TABLE long_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### Quizzes Table
```sql
CREATE TABLE quizzes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    question TEXT NOT NULL,
    options TEXT,
    answer TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### Notes Table
```sql
CREATE TABLE notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### Memberships Table
```sql
CREATE TABLE memberships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    price REAL NOT NULL,
    features TEXT NOT NULL
);
```

## 🔌 API Endpoints

### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/` | Home page | No |
| GET/POST | `/signup` | User registration | No |
| GET/POST | `/login` | User login | No |
| GET | `/logout` | User logout | Yes |

### Core Feature Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/dashboard` | Main dashboard | Yes |
| GET/POST | `/short_question` | Short answer generator | Yes |
| GET/POST | `/long_question` | Long answer generator | Yes |
| GET/POST | `/quiz` | Quiz generator | Yes |
| GET/POST | `/notes` | Notes management | Yes |
| GET | `/progress` | Progress tracking | Yes |
| GET | `/membership` | Membership plans | Yes |

### Export Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/export/short_questions/pdf` | Export short Q&A to PDF | Yes |
| GET | `/export/long_questions/pdf` | Export long Q&A to PDF | Yes |
| GET | `/export/quiz/pdf` | Export quiz to PDF | Yes |

### API Endpoints (AJAX)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/generate_quiz` | Generate quiz via AJAX | Yes |
| POST | `/api/save_note` | Save note via AJAX | Yes |

### Debug Endpoints (Development Only)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/debug/db` | Database diagnostics | Yes (Debug mode) |

## 🔒 Security Features

### Password Security
- **Werkzeug Security**: Uses industry-standard password hashing
- **Salt & Hash**: Automatic salt generation for each password
- **No Plain Text**: Passwords never stored in plain text

### Session Management
- **Flask Sessions**: Secure server-side session handling
- **Session Timeout**: Automatic session expiration
- **CSRF Protection**: Built-in CSRF token validation

### SQL Injection Prevention
- **Parameterized Queries**: All database queries use parameters
- **ORM-style Access**: SQLite Row factory for safe data access

### Authentication
- **Login Required Decorator**: Protected routes require authentication
- **Session Verification**: Continuous session validation
- **Logout Functionality**: Secure session cleanup

### API Security
- **Environment Variables**: API keys stored in .env file
- **Rate Limiting**: (Recommended for production)
- **Error Handling**: Graceful error messages without exposing internals

## 🛠️ Technologies Used

### Backend
- **Flask** (3.0.0): Python web framework
- **SQLite3**: Lightweight database
- **Werkzeug**: Password hashing and security utilities
- **Google Generative AI**: Gemini API integration

### Frontend
- **HTML5**: Modern semantic markup
- **CSS3**: Responsive styling
- **JavaScript**: Interactive functionality
- **Jinja2**: Template engine

### AI & ML
- **Google Gemini AI**: Content generation
- **Multiple Model Support**: Automatic fallback between models

### PDF Generation
- **ReportLab**: Professional PDF creation
- **Platypus**: Document layout engine

### Development Tools
- **python-dotenv**: Environment variable management
- **functools**: Decorator utilities

## 📝 Usage

### For Students

1. **Sign Up**: Create a free account
2. **Choose Feature**:
   - Generate short answers (4 marks)
   - Generate long answers (6-10 marks)
   - Create MCQ quizzes
   - Take notes
3. **Enter Questions/Topic**: Input your questions or exam topics
4. **Get AI-Generated Content**: Receive formatted, exam-ready answers
5. **Export to PDF**: Download your study materials
6. **Track Progress**: Monitor your preparation stats

### Question Types Supported

#### Short Questions (4 Marks)
- Definitions and explanations
- Importance and significance
- Uses and applications
- Comparisons and differences

#### Long Questions (6-10 Marks)
- Detailed explanations
- Conceptual understanding
- Comprehensive analysis
- Structured essays

#### Quiz Questions
- Multiple choice (MCQ)
- Subject-specific
- Exam-oriented
- With answer keys

### Prompt Engineering

The system uses specialized prompts for each question type:

**Short Answer Prompt Structure:**
```
- Focus on exam requirements
- 80-100 words (4-6 sentences)
- Use bold headings
- Point-wise format when needed
- Simple, student-like language
```

**Long Answer Prompt Structure:**
```
- Introduction + Body + Conclusion
- 400-500 words (~2 pages)
