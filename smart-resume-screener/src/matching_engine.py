from typing import Dict, List, Any
import os
import sys

# Add the current directory to the path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from services.basic_ai_service import BasicAIService
from services.resume_processor import ResumeProcessor
from api.job_api import MockJobPostingAPI

class ResumeMatchingEngine:
    """Core engine that orchestrates the resume matching process."""
    
    def __init__(self):
        self.ai_service = BasicAIService()
        self.resume_processor = ResumeProcessor()
        self.job_api = MockJobPostingAPI()
    
    def analyze_single_resume(self, file_path: str) -> Dict[str, Any]:
        """Analyze a single resume file and extract key information."""
        # Process the resume file
        processed_resume = self.resume_processor.process_resume(file_path)
        
        if not processed_resume["success"]:
            return {
                "success": False,
                "error": processed_resume["error"],
                "analysis": None,
                "metadata": processed_resume["metadata"]
            }
        
        # Use local AI to analyze the resume
        resume_analysis = self.ai_service.analyze_resume(processed_resume["text"])
        
        return {
            "success": True,
            "error": None,
            "analysis": resume_analysis,
            "metadata": processed_resume["metadata"]
        }
    
    def match_resume_to_job(self, resume_file_path: str, job_id: int) -> Dict[str, Any]:
        """Match a single resume to a specific job posting."""
        # Get job posting
        job_posting = self.job_api.get_job_by_id(job_id)
        if not job_posting:
            return {
                "success": False,
                "error": f"Job posting with ID {job_id} not found",
                "match_result": None
            }
        
        # Analyze resume
        resume_analysis = self.analyze_single_resume(resume_file_path)
        if not resume_analysis["success"]:
            return {
                "success": False,
                "error": resume_analysis["error"],
                "match_result": None
            }
        
        # Perform matching using local AI
        match_result = self.ai_service.match_resume_to_job(
            resume_analysis["analysis"], 
            job_posting["description"]
        )
        
        # Enhance match result with job information
        enhanced_result = {
            "job_info": {
                "id": job_posting["id"],
                "title": job_posting["title"],
                "company": job_posting["company"],
                "location": job_posting["location"],
                "experience_level": job_posting["experience_level"]
            },
            "resume_info": {
                "filename": resume_analysis["metadata"]["filename"],
                "candidate_summary": resume_analysis["analysis"].get("summary", "")
            },
            "matching_analysis": match_result
        }
        
        return {
            "success": True,
            "error": None,
            "match_result": enhanced_result
        }
    
    def match_resume_to_real_job(self, resume_file_path: str, job_info: Dict[str, Any]) -> Dict[str, Any]:
        """Match a single resume to real job data."""
        # Analyze resume
        resume_analysis = self.analyze_single_resume(resume_file_path)
        if not resume_analysis["success"]:
            return {
                "success": False,
                "error": resume_analysis["error"],
                "match_result": None
            }
        
        # Perform matching using local AI
        match_result = self.ai_service.match_resume_to_job(
            resume_analysis["analysis"], 
            job_info.get("description", "")
        )
        
        # Enhance match result with job information
        enhanced_result = {
            "job_info": {
                "id": job_info.get("id", "real_job"),
                "title": job_info.get("title", "Unknown"),
                "company": job_info.get("company", "Unknown"),
                "location": job_info.get("location", "Unknown"),
                "experience_level": job_info.get("experience_level", "Unknown"),
                "source": job_info.get("source", "Real Job API")
            },
            "resume_info": {
                "filename": resume_analysis["metadata"]["filename"],
                "candidate_summary": resume_analysis["analysis"].get("summary", "")
            },
            "matching_analysis": match_result
        }
        
        return {
            "success": True,
            "error": None,
            "match_result": enhanced_result
        }
    
    def get_available_jobs(self) -> List[Dict[str, Any]]:
        """Get all available job postings."""
        return self.job_api.get_all_jobs()