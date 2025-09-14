"""
Basic AI service for resume-job matching without advanced dependencies.
Uses only basic Python libraries and string matching algorithms.
"""

import re
import json
from typing import Dict, List, Any, Set
from collections import Counter
import math

class BasicAIService:
    """Basic AI service for resume matching using fundamental algorithms."""
    
    def __init__(self):
        """Initialize the basic AI service."""
        print("🤖 Basic AI Service initialized")
        
        # Common technical skills for matching
        self.technical_skills = {
            'python', 'java', 'javascript', 'typescript', 'react', 'node', 'sql', 
            'html', 'css', 'git', 'docker', 'kubernetes', 'aws', 'azure', 'linux',
            'machine learning', 'data science', 'artificial intelligence', 'api',
            'rest', 'graphql', 'mongodb', 'postgresql', 'mysql', 'redis', 'nginx',
            'flask', 'django', 'express', 'spring', 'angular', 'vue', 'tensorflow',
            'pytorch', 'pandas', 'numpy', 'scikit-learn', 'excel', 'powerbi',
            'tableau', 'spark', 'hadoop', 'kafka', 'elasticsearch', 'jenkins'
        }
        
        # Experience level keywords
        self.experience_keywords = {
            'entry': ['entry', 'junior', 'graduate', 'intern', 'trainee', 'associate'],
            'mid': ['mid', 'intermediate', 'experienced', 'developer', 'engineer'],
            'senior': ['senior', 'lead', 'principal', 'architect', 'manager', 'director']
        }
    
    def extract_resume_data(self, resume_text: str) -> Dict[str, Any]:
        """Extract key information from resume text using pattern matching."""
        resume_data = {
            'skills': self._extract_skills(resume_text),
            'experience_years': self._extract_experience_years(resume_text),
            'education': self._extract_education_level(resume_text),
            'organizations': self._extract_organizations(resume_text),
            'summary': self._create_summary(resume_text),
            'contact_info': self._extract_contact_info(resume_text)
        }
        
        return resume_data
    
    def analyze_resume(self, resume_text: str) -> Dict[str, Any]:
        """Analyze resume content and extract key information (alias for extract_resume_data)."""
        return self.extract_resume_data(resume_text)
    
    def match_resume_to_job(self, resume_data: Dict[str, Any], job_description: str) -> Dict[str, Any]:
        """Match resume to job using basic similarity algorithms."""
        try:
            # Extract job requirements
            job_skills = self._extract_skills(job_description)
            job_experience_level = self._extract_experience_level(job_description)
            
            # Get resume information
            resume_skills = resume_data.get('skills', [])
            resume_experience = resume_data.get('experience_years', 0)
            
            # Calculate matching scores
            skill_match_score = self._calculate_skill_similarity(resume_skills, job_skills)
            experience_match_score = self._calculate_experience_match(resume_experience, job_experience_level)
            text_similarity_score = self._calculate_text_similarity(
                resume_data.get('summary', ''), job_description
            )
            
            # Calculate weighted final score
            final_score = int(
                (skill_match_score * 0.5) +
                (experience_match_score * 0.3) +
                (text_similarity_score * 0.2)
            )
            
            # Find matching and missing skills
            matching_skills = list(set(resume_skills) & set(job_skills))
            missing_skills = list(set(job_skills) - set(resume_skills))
            
            # Generate assessment
            assessment = self._generate_assessment(final_score, matching_skills, missing_skills)
            
            return {
                "match_score": str(final_score),
                "matching_skills": matching_skills,
                "missing_skills": missing_skills,
                "skill_similarity": f"{skill_match_score:.1f}%",
                "experience_match": f"{experience_match_score:.1f}%",
                "text_similarity": f"{text_similarity_score:.1f}%",
                "relevant_experience": f"Experience: {resume_experience} years",
                "education_match": f"Education: {resume_data.get('education', 'Not specified')}",
                "overall_assessment": assessment,
                "strengths": matching_skills[:5],
                "recommendations": self._generate_recommendations(missing_skills)
            }
            
        except Exception as e:
            print(f"Error in matching analysis: {str(e)}")
            return {
                "match_score": "50",
                "matching_skills": [],
                "missing_skills": [],
                "skill_similarity": "50.0%",
                "experience_match": "50.0%",
                "text_similarity": "50.0%",
                "relevant_experience": "Experience: Unknown",
                "education_match": "Education: Not specified",
                "overall_assessment": "Unable to perform detailed analysis due to processing error.",
                "strengths": [],
                "recommendations": ["Please check resume format and try again."]
            }
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract technical skills from text using keyword matching."""
        text_lower = text.lower()
        found_skills = []
        
        for skill in self.technical_skills:
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(skill.lower()) + r'\b'
            if re.search(pattern, text_lower):
                found_skills.append(skill.title())
        
        # Also look for skills in a skills section
        skills_section_pattern = r'(?:skills?|technologies?|tools?)[:\-\s]*(.*?)(?:\n\n|\n[A-Z]|$)'
        skills_match = re.search(skills_section_pattern, text, re.IGNORECASE | re.DOTALL)
        
        if skills_match:
            skills_text = skills_match.group(1)
            # Split by common delimiters
            skill_items = re.split(r'[,;•\|\n\t]+', skills_text)
            for item in skill_items:
                item = item.strip()
                if item and len(item) > 1:
                    found_skills.append(item.title())
        
        return list(set(found_skills))  # Remove duplicates
    
    def _extract_experience_years(self, text: str) -> int:
        """Extract years of experience from resume text."""
        # Look for patterns like "5 years of experience", "3+ years", etc.
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?(?:experience|exp)',
            r'(\d+)\+?\s*yrs?\s*(?:of\s*)?(?:experience|exp)',
            r'experience[:\-\s]*(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s*in\s*(?:software|development|programming|tech)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return int(match.group(1))
        
        return 0  # Default to 0 if not found
    
    def _extract_education_level(self, text: str) -> str:
        """Extract education level from resume text."""
        text_lower = text.lower()
        
        if any(degree in text_lower for degree in ['phd', 'ph.d', 'doctorate', 'doctoral']):
            return 'PhD'
        elif any(degree in text_lower for degree in ['master', 'msc', 'm.sc', 'mba', 'm.b.a']):
            return 'Masters'
        elif any(degree in text_lower for degree in ['bachelor', 'bsc', 'b.sc', 'ba', 'b.a', 'bs', 'b.s']):
            return 'Bachelors'
        elif any(degree in text_lower for degree in ['associate', 'diploma', 'certificate']):
            return 'Associate/Certificate'
        else:
            return 'Not specified'
    
    def _extract_organizations(self, text: str) -> List[str]:
        """Extract company/organization names using basic pattern matching."""
        organizations = []
        
        # Look for common patterns in experience section
        company_patterns = [
            r'(?:at|@)\s+([A-Z][a-zA-Z\s&.,]+(?:Inc|LLC|Corp|Ltd|Company))',
            r'([A-Z][a-zA-Z\s&.,]+(?:Inc|LLC|Corp|Ltd|Company))',
            r'(?:worked\s+at|employed\s+by)\s+([A-Z][a-zA-Z\s&.,]+)'
        ]
        
        for pattern in company_patterns:
            matches = re.findall(pattern, text)
            organizations.extend([match.strip() for match in matches])
        
        return list(set(organizations))  # Remove duplicates
    
    def _create_summary(self, text: str) -> str:
        """Create a brief summary of the resume."""
        # Take first few sentences or summary section
        lines = text.split('\n')
        summary_lines = []
        
        for line in lines[:10]:  # First 10 lines
            if line.strip() and len(line.strip()) > 20:
                summary_lines.append(line.strip())
                if len(' '.join(summary_lines)) > 200:
                    break
        
        return ' '.join(summary_lines)[:300]  # Limit to 300 characters
    
    def _extract_contact_info(self, text: str) -> Dict[str, str]:
        """Extract contact information using regex patterns."""
        contact_info = {}
        
        # Email pattern
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text)
        if email_match:
            contact_info['email'] = email_match.group()
        
        # Phone pattern
        phone_pattern = r'(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}'
        phone_match = re.search(phone_pattern, text)
        if phone_match:
            contact_info['phone'] = phone_match.group()
        
        return contact_info
    
    def _extract_experience_level(self, job_description: str) -> str:
        """Extract required experience level from job description."""
        text_lower = job_description.lower()
        
        for level, keywords in self.experience_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                return level
        
        return 'mid'  # Default to mid-level
    
    def _calculate_skill_similarity(self, resume_skills: List[str], job_skills: List[str]) -> float:
        """Calculate skill matching percentage."""
        if not job_skills:
            return 50.0
        
        resume_skills_lower = {skill.lower() for skill in resume_skills}
        job_skills_lower = {skill.lower() for skill in job_skills}
        
        matching = len(resume_skills_lower & job_skills_lower)
        return (matching / len(job_skills_lower)) * 100
    
    def _calculate_experience_match(self, resume_years: int, job_level: str) -> float:
        """Calculate experience level match."""
        level_requirements = {
            'entry': (0, 2),
            'mid': (2, 5),
            'senior': (5, 15)
        }
        
        min_years, max_years = level_requirements.get(job_level, (2, 5))
        
        if min_years <= resume_years <= max_years:
            return 100.0
        elif resume_years < min_years:
            return max(0, 100 - (min_years - resume_years) * 20)
        else:
            return max(50, 100 - (resume_years - max_years) * 10)
    
    def _calculate_text_similarity(self, resume_text: str, job_text: str) -> float:
        """Calculate text similarity using word overlap."""
        def get_words(text):
            return set(re.findall(r'\b\w+\b', text.lower()))
        
        resume_words = get_words(resume_text)
        job_words = get_words(job_text)
        
        if not job_words:
            return 50.0
        
        intersection = len(resume_words & job_words)
        union = len(resume_words | job_words)
        
        return (intersection / union) * 100 if union > 0 else 0
    
    def _generate_assessment(self, score: int, matching_skills: List[str], missing_skills: List[str]) -> str:
        """Generate overall assessment based on matching results."""
        if score >= 80:
            return f"Excellent match! Strong alignment with {len(matching_skills)} key skills. This candidate shows great potential for the role."
        elif score >= 60:
            return f"Good match with {len(matching_skills)} relevant skills. Some areas for development, but overall a solid candidate."
        elif score >= 40:
            return f"Moderate match. Has {len(matching_skills)} relevant skills but missing {len(missing_skills)} key requirements."
        else:
            return f"Limited match. Significant skill gaps identified. Consider if candidate has transferable skills or growth potential."
    
    def _generate_recommendations(self, missing_skills: List[str]) -> List[str]:
        """Generate recommendations based on missing skills."""
        recommendations = []
        
        if missing_skills:
            recommendations.append(f"Consider developing skills in: {', '.join(missing_skills[:3])}")
            
        if len(missing_skills) > 5:
            recommendations.append("Focus on building core technical skills for this role")
        elif len(missing_skills) > 0:
            recommendations.append("Consider taking online courses or certifications in missing areas")
        else:
            recommendations.append("Great skill alignment! Focus on showcasing relevant experience")
            
        return recommendations