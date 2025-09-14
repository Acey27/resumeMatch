import requests
import json
from typing import List, Dict, Any, Optional
import os
from datetime import datetime, timedelta
import time

class RealJobAPI:
    """Real job API service that fetches actual job postings from various sources."""
    
    def __init__(self):
        """Initialize with API keys from environment variables."""
        # JSearch API (RapidAPI) - Free tier available
        self.jsearch_api_key = os.getenv('JSEARCH_API_KEY', '')
        self.jsearch_base_url = "https://jsearch.p.rapidapi.com"
        
        # Adzuna API - Free tier available
        self.adzuna_app_id = os.getenv('ADZUNA_APP_ID', '')
        self.adzuna_api_key = os.getenv('ADZUNA_API_KEY', '')
        self.adzuna_base_url = "https://api.adzuna.com/v1/api/jobs"
        
        # Simple caching to prevent excessive API calls
        self.cache = {}
        self.cache_duration = timedelta(minutes=10)  # Cache for 10 minutes
        self.last_request_time = 0
        self.min_request_interval = 2  # Minimum 2 seconds between requests
        
        print("Real Job API initialized. Available sources:")
        if self.jsearch_api_key:
            print("✓ JSearch API (RapidAPI) with caching")
        if self.adzuna_api_key and self.adzuna_app_id:
            print("✓ Adzuna API")
        print("✓ Fallback mock data")
    
    def search_jobs(self, query: str = "software developer", location: str = "United States", 
                   num_pages: int = 1) -> List[Dict[str, Any]]:
        """Search for real job postings from multiple sources with caching."""
        # Create cache key
        cache_key = f"{query}_{location}_{num_pages}"
        
        # Check cache first
        if cache_key in self.cache:
            cache_entry = self.cache[cache_key]
            if datetime.now() - cache_entry['timestamp'] < self.cache_duration:
                print(f"✓ Using cached results for '{query}' in {location}")
                return cache_entry['jobs']
            else:
                # Remove expired cache entry
                del self.cache[cache_key]
        
        all_jobs = []
        
        # Rate limiting - ensure minimum time between requests
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            print(f"⏳ Rate limiting: waiting {sleep_time:.1f}s...")
            time.sleep(sleep_time)
        
        # Try JSearch API first (most comprehensive)
        if self.jsearch_api_key:
            try:
                jsearch_jobs = self._fetch_jsearch_jobs(query, location, num_pages)
                all_jobs.extend(jsearch_jobs)
                print(f"✓ Fetched {len(jsearch_jobs)} jobs from JSearch API")
                self.last_request_time = time.time()
            except Exception as e:
                print(f"⚠ JSearch API error: {str(e)}")
        
        # Try Adzuna API as backup
        if not all_jobs and self.adzuna_api_key and self.adzuna_app_id:
            try:
                adzuna_jobs = self._fetch_adzuna_jobs(query, location)
                all_jobs.extend(adzuna_jobs)
                print(f"✓ Fetched {len(adzuna_jobs)} jobs from Adzuna API")
            except Exception as e:
                print(f"⚠ Adzuna API error: {str(e)}")
        
        # If no API keys or all APIs fail, use enhanced mock data
        if not all_jobs:
            print("ℹ Using enhanced mock job data")
            all_jobs = self._get_enhanced_mock_jobs(query)
        
        # Cache the results
        limited_jobs = all_jobs[:10]  # Limit to 10 jobs for demo
        self.cache[cache_key] = {
            'jobs': limited_jobs,
            'timestamp': datetime.now()
        }
        
        return limited_jobs
    
    def _fetch_jsearch_jobs(self, query: str, location: str, num_pages: int = 1) -> List[Dict[str, Any]]:
        """Fetch jobs from JSearch API (RapidAPI)."""
        headers = {
            "X-RapidAPI-Key": self.jsearch_api_key,
            "X-RapidAPI-Host": "jsearch.p.rapidapi.com"
        }
        
        params = {
            "query": f"{query} in {location}",
            "page": "1",
            "num_pages": str(num_pages),
            "date_posted": "all"
        }
        
        response = requests.get(
            f"{self.jsearch_base_url}/search",
            headers=headers,
            params=params,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            jobs = []
            
            for job in data.get('data', []):
                formatted_job = {
                    "id": hash(job.get('job_id', str(len(jobs)))),
                    "title": job.get('job_title', 'Unknown Title'),
                    "company": job.get('employer_name', 'Unknown Company'),
                    "location": f"{job.get('job_city', '')}, {job.get('job_state', '')}".strip(', '),
                    "type": job.get('job_employment_type', 'Full-time'),
                    "experience_level": self._infer_experience_level(job.get('job_title', '')),
                    "salary_range": job.get('job_salary', 'Not specified'),
                    "description": job.get('job_description', 'No description available'),
                    "skills_required": self._extract_skills_from_description(job.get('job_description', '')),
                    "posted_date": job.get('job_posted_at_datetime_utc', datetime.now().isoformat()),
                    "source": "JSearch API"
                }
                jobs.append(formatted_job)
            
            return jobs
        else:
            raise Exception(f"JSearch API returned status {response.status_code}")
    
    def _fetch_adzuna_jobs(self, query: str, location: str) -> List[Dict[str, Any]]:
        """Fetch jobs from Adzuna API."""
        # Convert location to country code (simplified)
        country = "us" if "united states" in location.lower() else "us"
        
        url = f"{self.adzuna_base_url}/{country}/search/1"
        params = {
            "app_id": self.adzuna_app_id,
            "app_key": self.adzuna_api_key,
            "what": query,
            "where": location,
            "results_per_page": 10
        }
        
        response = requests.get(url, params=params, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            jobs = []
            
            for job in data.get('results', []):
                formatted_job = {
                    "id": hash(job.get('id', str(len(jobs)))),
                    "title": job.get('title', 'Unknown Title'),
                    "company": job.get('company', {}).get('display_name', 'Unknown Company'),
                    "location": job.get('location', {}).get('display_name', 'Unknown Location'),
                    "type": "Full-time",  # Adzuna doesn't always specify
                    "experience_level": self._infer_experience_level(job.get('title', '')),
                    "salary_range": self._format_salary(job.get('salary_min'), job.get('salary_max')),
                    "description": job.get('description', 'No description available'),
                    "skills_required": self._extract_skills_from_description(job.get('description', '')),
                    "posted_date": job.get('created', datetime.now().isoformat()),
                    "source": "Adzuna API"
                }
                jobs.append(formatted_job)
            
            return jobs
        else:
            raise Exception(f"Adzuna API returned status {response.status_code}")
    
    def _get_enhanced_mock_jobs(self, query: str) -> List[Dict[str, Any]]:
        """Enhanced mock jobs with variety based on query."""
        base_jobs = [
            {
                "title": "Senior Python Developer",
                "company": "InnovateTech Solutions", 
                "skills": ["Python", "Django", "PostgreSQL", "Docker", "AWS"]
            },
            {
                "title": "Full Stack JavaScript Engineer",
                "company": "WebFlow Dynamics",
                "skills": ["JavaScript", "React", "Node.js", "MongoDB", "Express"]
            },
            {
                "title": "Data Scientist",
                "company": "DataVision Analytics",
                "skills": ["Python", "Machine Learning", "Pandas", "TensorFlow", "SQL"]
            },
            {
                "title": "DevOps Engineer", 
                "company": "CloudFirst Technologies",
                "skills": ["Kubernetes", "Docker", "Jenkins", "Terraform", "AWS"]
            },
            {
                "title": "Mobile App Developer",
                "company": "AppCraft Studios",
                "skills": ["React Native", "Swift", "Kotlin", "Flutter", "Firebase"]
            }
        ]
        
        # Filter based on query
        relevant_jobs = []
        query_lower = query.lower()
        
        for job in base_jobs:
            if any(skill.lower() in query_lower for skill in job["skills"]) or \
               any(word in job["title"].lower() for word in query_lower.split()):
                formatted_job = {
                    "id": hash(job["title"]),
                    "title": job["title"],
                    "company": job["company"],
                    "location": "Remote / San Francisco, CA",
                    "type": "Full-time",
                    "experience_level": "Mid-Senior",
                    "salary_range": "$90,000 - $150,000",
                    "description": f"Join our team as a {job['title']}. We're looking for someone with expertise in {', '.join(job['skills'][:3])}.",
                    "skills_required": job["skills"],
                    "posted_date": datetime.now().isoformat(),
                    "source": "Enhanced Mock Data"
                }
                relevant_jobs.append(formatted_job)
        
        return relevant_jobs if relevant_jobs else base_jobs[:3]
    
    def _infer_experience_level(self, title: str) -> str:
        """Infer experience level from job title."""
        title_lower = title.lower()
        if any(word in title_lower for word in ['senior', 'lead', 'principal', 'staff']):
            return "Senior"
        elif any(word in title_lower for word in ['junior', 'entry', 'associate']):
            return "Entry Level"
        else:
            return "Mid-Level"
    
    def _format_salary(self, min_sal: Optional[float], max_sal: Optional[float]) -> str:
        """Format salary range."""
        if min_sal and max_sal:
            return f"${int(min_sal):,} - ${int(max_sal):,}"
        elif min_sal:
            return f"${int(min_sal):,}+"
        else:
            return "Salary not specified"
    
    def _extract_skills_from_description(self, description: str) -> List[str]:
        """Extract skills from job description using keyword matching."""
        if not description:
            return []
        
        # Common tech skills to look for
        skills_keywords = [
            'python', 'java', 'javascript', 'react', 'angular', 'vue', 'node.js',
            'django', 'flask', 'express', 'mysql', 'postgresql', 'mongodb',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
            'git', 'html', 'css', 'typescript', 'graphql', 'rest api',
            'machine learning', 'tensorflow', 'pytorch', 'pandas', 'numpy'
        ]
        
        found_skills = []
        description_lower = description.lower()
        
        for skill in skills_keywords:
            if skill in description_lower:
                found_skills.append(skill.title())
        
        return list(set(found_skills))[:8]  # Limit to 8 skills
    
    def get_job_by_id(self, job_id: int) -> Optional[Dict[str, Any]]:
        """Get a specific job by ID."""
        # For demo purposes, search for a general query and find by ID
        all_jobs = self.search_jobs("software developer", "United States")
        for job in all_jobs:
            if job.get('id') == job_id:
                return job
        return None

# Example usage and setup instructions
def setup_real_job_api():
    """Setup instructions for real job APIs."""
    instructions = """
    🔧 Setup Instructions for Real Job APIs:
    
    1. JSearch API (Recommended - Free tier available):
       - Go to: https://rapidapi.com/letscrape-6bRBa3QguO5/api/jsearch
       - Sign up for RapidAPI account
       - Subscribe to JSearch (free tier: 2500 requests/month)
       - Add to your environment: JSEARCH_API_KEY=your_key_here
    
    2. Adzuna API (Alternative - Free tier available):
       - Go to: https://developer.adzuna.com/
       - Create account and get App ID and API Key
       - Add to environment: 
         ADZUNA_APP_ID=your_app_id
         ADZUNA_API_KEY=your_api_key
    
    3. Environment Setup:
       Create a .env file in your project root:
       JSEARCH_API_KEY=your_jsearch_key
       ADZUNA_APP_ID=your_adzuna_app_id  
       ADZUNA_API_KEY=your_adzuna_key
    
    Without API keys, the system will use enhanced mock data.
    """
    return instructions

if __name__ == "__main__":
    print(setup_real_job_api())