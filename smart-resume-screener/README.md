# Resume Screener

## Summary

The Resume Screener is an intelligent web application designed to revolutionize the job search process by automatically matching resumes with relevant job opportunities. Built with privacy and cost-effectiveness in mind, this application processes all data locally while providing access to real job market data.

## Description

This project demonstrates a comprehensive approach to resume analysis and job matching using modern web technologies and AI algorithms. The application serves as a bridge between job seekers and opportunities by:

**🔍 Intelligent Resume Analysis**
- Extracts and analyzes key information from uploaded resumes (PDF, DOCX, TXT formats)
- Identifies skills, experience levels, and professional qualifications
- Uses local AI processing to ensure complete privacy of personal data

**💼 Real Job Market Integration**
- Connects to live job posting APIs (JSearch via RapidAPI) for current market data
- Provides smart caching to optimize API usage and improve performance
- Falls back to enhanced mock data when API services are unavailable

**🤖 Smart Matching Algorithm**
- Compares resume content against job requirements using similarity algorithms
- Scores matches based on skill alignment, experience relevance, and qualification fit
- Provides detailed explanations for match scores and recommendations

**🌐 User-Friendly Web Interface**
- Clean, responsive design built with Flask and Bootstrap 5
- Intuitive upload and search functionality
- Real-time results with detailed match breakdowns

**🔒 Privacy-Focused Design**
- All resume processing happens locally on your machine
- No personal data is sent to external AI services
- API keys and sensitive information protected with environment variables

This project showcases full-stack development skills, API integration, basic AI/ML concepts, and modern web development practices, making it an excellent portfolio piece for demonstrating technical versatility and problem-solving capabilities.

## Features

- **Resume Processing**: Upload and analyze PDF, DOCX, and TXT resume files
- **Local AI Analysis**: Basic AI service for resume analysis without heavy dependencies
- **Real Job Integration**: Search real job postings using JSearch API (RapidAPI)
- **Smart Matching**: Match resumes to job postings based on skills and experience
- **Web Interface**: Clean, responsive web interface built with Flask and Bootstrap

## Project Structure

```
smart-resume-screener/
├── app.py                           # Main Flask application
├── requirements.txt                 # Python dependencies
├── .env                            # Environment variables (API keys)
├── .gitignore                      # Git ignore file
├── README.md                       # This file
├── src/
│   ├── api/
│   │   ├── job_api.py              # Mock job posting API
│   │   └── real_job_api.py         # Real job API (JSearch integration)
│   ├── services/
│   │   ├── basic_ai_service.py     # Local AI service
│   │   └── resume_processor.py     # Resume file processing
│   └── matching_engine.py          # Core matching logic
├── templates/
│   ├── index.html                  # Home page
│   ├── real_jobs.html              # Real job search page
│   └── results.html                # Matching results page
└── uploads/                        # Resume upload directory
```

## Setup Instructions

1. **Clone or download the project files**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   - Copy the `.env` file and update with your API keys:
   ```
   JSEARCH_API_KEY=your_jsearch_api_key_here
   JSEARCH_HOST=jsearch.p.rapidapi.com
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. **Open your browser** and navigate to `http://localhost:5000`

## Usage

### Mock Job Matching
1. Go to the home page
2. Upload a resume file (PDF, DOCX, or TXT)
3. View matching results with mock job postings

### Real Job Search
1. Navigate to "Real Jobs" page
2. Upload a resume file
3. Enter search criteria (job title, location, etc.)
4. View real job matches from JSearch API

## API Integration

The application supports real job data through the JSearch API (RapidAPI):
- Caches results for 10 minutes to avoid rate limiting
- Falls back to enhanced mock data if API is unavailable
- Requires RapidAPI subscription for JSearch access

## Local AI Service

The BasicAIService provides:
- Resume text extraction and analysis
- Skill identification using keyword matching
- Experience level assessment
- Job-resume similarity scoring
- No heavy ML dependencies required

## Dependencies

### Core Dependencies
- **Flask**: Web framework
- **PyPDF2**: PDF file processing
- **python-docx**: DOCX file processing
- **requests**: HTTP requests for APIs
- **python-dotenv**: Environment variable management

### Optional Advanced Dependencies
Advanced NLP libraries are commented out in requirements.txt but can be enabled:
- transformers, sentence-transformers, torch, numpy, scikit-learn, nltk, spacy, textblob

## Development

- The application uses local AI processing to minimize external dependencies
- Real job data requires API subscription but has fallback functionality
- All resume processing happens locally for privacy
- Modular design allows easy extension of AI capabilities

## Contributing

Feel free to extend the AI service, add new job APIs, or improve the matching algorithms!