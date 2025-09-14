from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import os
import sys
from werkzeug.utils import secure_filename
from werkzeug.datastructures import FileStorage
import json
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.matching_engine import ResumeMatchingEngine
from src.api.real_job_api import RealJobAPI, setup_real_job_api

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'doc', 'txt'}
MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB max file size

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize the matching engine and real job API
matching_engine = ResumeMatchingEngine()
real_job_api = RealJobAPI()

# Print setup instructions on startup
print("\n" + "="*60)
print(setup_real_job_api())
print("="*60 + "\n")

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Home page with option to use real or mock jobs."""
    # Default to mock jobs for initial load
    jobs = matching_engine.get_available_jobs()
    return render_template('index.html', jobs=jobs, show_real_jobs_option=True)

@app.route('/real-jobs')
def real_jobs():
    """Display real job postings."""
    query = request.args.get('query', 'software developer')
    location = request.args.get('location', 'United States')
    
    try:
        jobs = real_job_api.search_jobs(query, location)
        return render_template('real_jobs.html', jobs=jobs, query=query, location=location)
    except Exception as e:
        flash(f"Error fetching real jobs: {str(e)}")
        return redirect(url_for('index'))

@app.route('/api/search-real-jobs')
def api_search_real_jobs():
    """API endpoint to search real jobs."""
    query = request.args.get('query', 'software developer')
    location = request.args.get('location', 'United States')
    
    try:
        jobs = real_job_api.search_jobs(query, location)
        return jsonify({'success': True, 'jobs': jobs, 'count': len(jobs)})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and processing."""
    if 'resume' not in request.files:
        flash('No file selected')
        return redirect(url_for('index'))
    
    file = request.files['resume']
    job_id = request.form.get('job_id')
    job_id_real = request.form.get('job_id_real')
    
    if file.filename == '':
        flash('No file selected')
        return redirect(url_for('index'))
    
    if not job_id and not job_id_real:
        flash('Please select a job posting')
        return redirect(url_for('index'))
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        try:
            # Handle different job sources
            if job_id:
                # Mock job from database
                result = matching_engine.match_resume_to_job(filepath, int(job_id))
            elif job_id_real:
                # Real job data from form fields
                job_title = request.form.get('job_title', '').strip()
                job_description = request.form.get('job_description', '').strip()
                
                if not job_title or not job_description:
                    raise Exception("Invalid job data - missing title or description")
                
                job_info = {
                    "id": request.form.get('job_id_real', ''),
                    "title": job_title,
                    "company": request.form.get('job_company', 'Unknown Company'),
                    "location": request.form.get('job_location', 'Unknown Location'),
                    "description": job_description,
                    "experience_level": request.form.get('job_experience_level', 'Not specified'),
                    "source": request.form.get('job_source', 'Real Job API')
                }
                result = matching_engine.match_resume_to_real_job(filepath, job_info)
            else:
                raise Exception("No valid job information provided")
            
            # Clean up uploaded file
            os.remove(filepath)
            
            if result['success']:
                return render_template('match_result.html', result=result['match_result'])
            else:
                flash(f'Error processing resume: {result["error"]}')
                return redirect(url_for('index'))
                
        except Exception as e:
            # Clean up uploaded file on error
            if os.path.exists(filepath):
                os.remove(filepath)
            flash(f'Error processing resume: {str(e)}')
            return redirect(url_for('index'))
    
    flash('Invalid file format. Please upload PDF, DOCX, or TXT files.')
    return redirect(url_for('index'))

@app.route('/jobs')
def jobs():
    """Display all available jobs."""
    all_jobs = matching_engine.get_available_jobs()
    return render_template('jobs.html', jobs=all_jobs)

@app.route('/api/status')
def api_status():
    """Check API status and connectivity."""
    status = {
        "jsearch_api": bool(real_job_api.jsearch_api_key),
        "adzuna_api": bool(real_job_api.adzuna_api_key and real_job_api.adzuna_app_id),
        "cache_entries": len(getattr(real_job_api, 'cache', {})),
        "timestamp": datetime.now().isoformat()
    }
    return jsonify(status)

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error."""
    flash('File too large. Maximum size is 10MB.')
    return redirect(url_for('index'))

if __name__ == '__main__':
    print("Starting Zeann Palma Resume Screener...")
    print("Loading local AI models (this may take a moment on first run)...")
    print("All processing runs locally - no API keys required!")
    print("Visit http://localhost:5000 to use the application")
    app.run(debug=True, host='0.0.0.0', port=5000)