import json
from typing import List, Dict, Any

class MockJobPostingAPI:
    """Mock API service that provides sample job postings."""
    
    def __init__(self):
        self.job_postings = [
            {
                "id": 1,
                "title": "Senior Software Engineer",
                "company": "TechCorp Inc.",
                "location": "San Francisco, CA",
                "type": "Full-time",
                "experience_level": "Senior",
                "salary_range": "$120,000 - $180,000",
                "description": """
                We are seeking a Senior Software Engineer to join our growing team. The ideal candidate will have:
                
                Requirements:
                - 5+ years of software development experience
                - Strong proficiency in Python, JavaScript, and React
                - Experience with cloud platforms (AWS, Azure, or GCP)
                - Knowledge of database systems (PostgreSQL, MongoDB)
                - Experience with containerization (Docker, Kubernetes)
                - Strong understanding of software architecture and design patterns
                
                Responsibilities:
                - Design and develop scalable web applications
                - Collaborate with cross-functional teams
                - Mentor junior developers
                """,
                "skills_required": ["Python", "JavaScript", "React", "AWS", "Docker", "PostgreSQL", "CI/CD"],
                "posted_date": "2024-01-15"
            },
            {
                "id": 2,
                "title": "Data Scientist",
                "company": "DataViz Analytics",
                "location": "New York, NY",
                "type": "Full-time",
                "experience_level": "Mid-level",
                "salary_range": "$90,000 - $130,000",
                "description": """
                Join our data science team to help drive business insights through advanced analytics.
                
                Requirements:
                - 3+ years of experience in data science or analytics
                - Strong programming skills in Python and R
                - Experience with machine learning libraries (scikit-learn, TensorFlow, PyTorch)
                - Proficiency in SQL and data manipulation
                - Experience with data visualization tools (Tableau, Power BI)
                """,
                "skills_required": ["Python", "R", "Machine Learning", "SQL", "Tableau", "Statistics", "TensorFlow"],
                "posted_date": "2024-01-12"
            },
            {
                "id": 3,
                "title": "Frontend Developer",
                "company": "Creative Solutions LLC",
                "location": "Austin, TX",
                "type": "Full-time",
                "experience_level": "Junior to Mid-level",
                "salary_range": "$65,000 - $95,000",
                "description": """
                We're looking for a passionate Frontend Developer to create amazing user experiences.
                
                Requirements:
                - 2+ years of frontend development experience
                - Proficiency in HTML5, CSS3, and JavaScript (ES6+)
                - Experience with modern frontend frameworks (React, Vue.js, or Angular)
                - Knowledge of responsive design and mobile-first development
                """,
                "skills_required": ["HTML", "CSS", "JavaScript", "React", "Git", "Responsive Design"],
                "posted_date": "2024-01-10"
            }
        ]
    
    def get_all_jobs(self) -> List[Dict[str, Any]]:
        """Return all available job postings."""
        return self.job_postings
    
    def get_job_by_id(self, job_id: int) -> Dict[str, Any]:
        """Return a specific job posting by ID."""
        for job in self.job_postings:
            if job["id"] == job_id:
                return job
        return {}