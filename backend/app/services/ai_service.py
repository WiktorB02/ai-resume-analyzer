import json
import logging
import re
from typing import Dict, List, Optional, Set
from openai import OpenAI
from app.core.config import settings

logger = logging.getLogger(__name__)


class AIService:
    """Service for AI-powered resume analysis using OpenAI API."""
    
    _instance: Optional['AIService'] = None
    
    def __new__(cls):
        """Singleton pattern with lazy initialization."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize AIService with OpenAI client only when needed."""
        if hasattr(self, '_initialized') and self._initialized:
            return
            
        try:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self.model = settings.OPENAI_MODEL
            self._initialized = True
            logger.info(f"AIService initialized with model: {self.model}")
        except Exception as e:
            logger.error(f"Failed to initialize AIService: {str(e)}")
            self._initialized = False
            # Don't raise - allow app to start
    
    STOPWORDS = {
        "the", "and", "for", "with", "from", "that", "this", "your", "have", "will", "are", "was",
        "were", "been", "into", "about", "using", "used", "our", "you", "their", "they", "them",
        "his", "her", "she", "him", "its", "all", "any", "but", "not", "can", "may", "has", "had",
        "per", "via", "etc", "also", "than", "then", "over", "under", "between", "across", "within"
    }

    SECTION_PATTERNS = {
        "education": [r"\beducation\b", r"\bacademic\b", r"\bqualification"],
        "experience": [r"\bexperience\b", r"\bemployment\b", r"\bwork history\b", r"\bprofessional experience\b"],
        "skills": [r"\bskills\b", r"\btechnical skills\b", r"\bcore competencies\b", r"\btechnologies\b"],
        "summary": [r"\bsummary\b", r"\bprofile\b", r"\bobjective\b", r"\babout me\b"],
    }

    def _extract_personal_info(self, resume_text: str) -> Dict[str, str]:
        email_match = re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", resume_text)
        phone_match = re.search(r"(?:\+?\d{1,3}[\s-]?)?(?:\(?\d{2,4}\)?[\s-]?)?\d{3}[\s-]?\d{3,4}", resume_text)

        lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
        possible_name = ""
        if lines:
            first_line = lines[0]
            if len(first_line.split()) <= 4 and len(first_line) <= 60 and not re.search(r"@|\d", first_line):
                possible_name = first_line

        info: Dict[str, str] = {}
        if possible_name:
            info["name"] = possible_name
        if email_match:
            info["email"] = email_match.group(0)
        if phone_match:
            info["phone"] = phone_match.group(0)
        return info

    def _split_sections(self, resume_text: str) -> Dict[str, List[str]]:
        lines = [line.strip() for line in resume_text.splitlines() if line.strip()]
        sections: Dict[str, List[str]] = {
            "education": [],
            "experience": [],
            "skills": [],
            "summary": [],
        }
        active_section: Optional[str] = None

        for line in lines:
            lower = line.lower()
            switched = False
            for section_name, patterns in self.SECTION_PATTERNS.items():
                if any(re.search(pattern, lower) for pattern in patterns):
                    active_section = section_name
                    switched = True
                    break

            if switched:
                continue

            if active_section:
                sections[active_section].append(line)

        return sections

    def _extract_keywords(self, text: str, limit: int = 30) -> List[str]:
        tokens = re.findall(r"[A-Za-z][A-Za-z+#\.]{2,}", text.lower())
        freq: Dict[str, int] = {}
        for token in tokens:
            if token in self.STOPWORDS or len(token) < 3:
                continue
            freq[token] = freq.get(token, 0) + 1

        sorted_items = sorted(freq.items(), key=lambda item: item[1], reverse=True)
        return [token for token, _ in sorted_items[:limit]]

    def _formatting_quality_score(self, resume_text: str) -> float:
        lines = [line for line in resume_text.splitlines() if line.strip()]
        if not lines:
            return 30.0

        avg_line_len = sum(len(line) for line in lines) / len(lines)
        bullet_lines = sum(1 for line in lines if re.match(r"^[-•*]\s+", line.strip()))
        bullet_ratio = bullet_lines / max(1, len(lines))

        score = 60.0
        if 35 <= avg_line_len <= 120:
            score += 15
        if bullet_ratio >= 0.15:
            score += 15
        if len(lines) >= 12:
            score += 10

        return max(0.0, min(100.0, score))

    def _build_heuristic_result(self, resume_text: str, job_description: Optional[str]) -> Dict:
        sections = self._split_sections(resume_text)
        personal_info = self._extract_personal_info(resume_text)
        resume_keywords = set(self._extract_keywords(resume_text, limit=40))
        jd_keywords: Set[str] = set(self._extract_keywords(job_description or "", limit=30))

        matched = sorted(list(resume_keywords.intersection(jd_keywords)))[:20]
        missing = sorted(list(jd_keywords - resume_keywords))[:20]
        suggested = missing[:8]

        section_presence = {
            "personal_info": 1.0 if personal_info else 0.0,
            "education": 1.0 if sections["education"] else 0.0,
            "experience": 1.0 if sections["experience"] else 0.0,
            "skills": 1.0 if sections["skills"] else 0.0,
        }
        completeness = (sum(section_presence.values()) / len(section_presence)) * 100

        if jd_keywords:
            relevance = (len(matched) / max(1, len(jd_keywords))) * 100
        else:
            relevance = 65.0

        readability = self._formatting_quality_score(resume_text)
        overall = (0.45 * relevance) + (0.30 * completeness) + (0.25 * readability)
        overall = max(0.0, min(100.0, round(overall, 1)))

        missing_sections = [name.replace("_", " ") for name, present in section_presence.items() if present == 0.0]

        strengths: List[str] = []
        weaknesses: List[str] = []
        suggestions: List[str] = []
        formatting_notes: List[str] = []

        if sections["experience"]:
            strengths.append("Work experience section is present, which improves recruiter confidence.")
        if sections["skills"]:
            strengths.append("Skills section is present and supports ATS keyword matching.")
        if personal_info.get("email"):
            strengths.append("Contact information includes an email address.")
        if matched:
            strengths.append(f"Matched {len(matched)} keywords from the job description.")

        if not sections["education"]:
            weaknesses.append("Education section is missing or not clearly labeled.")
        if not sections["skills"]:
            weaknesses.append("Skills section is missing; this reduces ATS compatibility.")
        if jd_keywords and not matched:
            weaknesses.append("No clear alignment between CV keywords and the job description was found.")
        if readability < 60:
            weaknesses.append("Formatting/readability can be improved for faster recruiter scanning.")

        suggestions.extend([
            "Add quantified achievements in experience bullets (e.g., impact metrics, percentages, time savings).",
            "Tailor your summary and skills section to match the target role wording.",
            "Use concise bullet points and consistent formatting across all sections.",
        ])
        if suggested:
            suggestions.append("Include missing role-relevant keywords where you have real experience.")

        if readability < 70:
            formatting_notes.append("Use shorter lines and clear bullet points for better readability.")
        if not re.search(r"\b(summary|profile|objective)\b", resume_text.lower()):
            formatting_notes.append("Add a short professional summary at the top.")

        return {
            "score": overall,
            "strengths": strengths[:5] or ["Resume contains core information for baseline review."],
            "weaknesses": weaknesses[:5] or ["No major structural weaknesses detected."],
            "suggestions": suggestions[:6],
            "score_breakdown": {
                "relevance": round(relevance, 1),
                "completeness": round(completeness, 1),
                "readability": round(readability, 1),
                "overall": overall,
            },
            "parsed_sections": {
                "personal_info": personal_info,
                "education": sections["education"][:8],
                "experience": sections["experience"][:12],
                "skills": sections["skills"][:20],
            },
            "keyword_match": {
                "matched": matched,
                "missing": missing,
                "suggested": suggested,
            },
            "actionable_tips": {
                "missing_sections": missing_sections,
                "missing_skills": suggested,
                "impact_recommendations": suggestions[:4],
            },
            "formatting_notes": formatting_notes,
        }

    def _normalize_result(self, result: Dict, fallback: Dict) -> Dict:
        normalized = {
            "score": float(result.get("score", fallback["score"])),
            "strengths": result.get("strengths") or fallback["strengths"],
            "weaknesses": result.get("weaknesses") or fallback["weaknesses"],
            "suggestions": result.get("suggestions") or fallback["suggestions"],
            "score_breakdown": result.get("score_breakdown") or fallback["score_breakdown"],
            "parsed_sections": result.get("parsed_sections") or fallback["parsed_sections"],
            "keyword_match": result.get("keyword_match") or fallback["keyword_match"],
            "actionable_tips": result.get("actionable_tips") or fallback["actionable_tips"],
            "formatting_notes": result.get("formatting_notes") or fallback["formatting_notes"],
        }

        normalized["score"] = max(0.0, min(100.0, round(normalized["score"], 1)))
        if normalized["score_breakdown"]:
            normalized["score_breakdown"]["overall"] = normalized["score"]
        return normalized

    def analyze_resume(self, resume_text: str, job_description: Optional[str] = None) -> Dict:
        """Analyze resume using OpenAI API.
        
        Args:
            resume_text: The resume text to analyze
            
        Returns:
            dict: {
                "score": float (0-100),
                "strengths": list of strings,
                "weaknesses": list of strings,
                "suggestions": list of strings
            }
            
        Raises:
            ValueError: If resume text is invalid
            Exception: If API call fails
        """
        if not resume_text or len(resume_text.strip()) < 10:
            raise ValueError("Resume text is too short or empty")
        
        if len(resume_text) > 50000:
            raise ValueError("Resume text is too long (max 50,000 characters)")
        
        logger.info(f"Analyzing resume, length: {len(resume_text)} characters")
        heuristic_result = self._build_heuristic_result(resume_text, job_description)

        if not hasattr(self, '_initialized') or not self._initialized:
            logger.warning("AIService not initialized, returning heuristic analysis")
            return heuristic_result

        prompt = f"""You are an expert ATS resume reviewer and career coach.

Analyze the CV and return strict JSON with these keys:
- score (0-100)
- strengths (3-5 items)
- weaknesses (3-5 items)
- suggestions (3-6 items)
- score_breakdown: relevance, completeness, readability, overall
- parsed_sections: personal_info(dict), education(list), experience(list), skills(list)
- keyword_match: matched(list), missing(list), suggested(list)
- actionable_tips: missing_sections(list), missing_skills(list), impact_recommendations(list)
- formatting_notes (list)

Score logic:
- relevance = match vs job description keywords (if provided)
- completeness = presence/quality of personal info, education, experience, skills
- readability = formatting and clarity
- overall = weighted blend (relevance 45%, completeness 30%, readability 25%)

Resume:
{resume_text}

Job description (optional):
{job_description or "Not provided"}

Return JSON only."""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an expert resume reviewer with 20 years of experience in HR and talent acquisition. Always respond with valid JSON only, no markdown or additional text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2500,
                response_format={"type": "json_object"}  # Ensure JSON response
            )
            
            # Extract the response content
            content = response.choices[0].message.content.strip()
            logger.debug(f"OpenAI response: {content[:200]}...")  # Log first 200 chars
            
            # Parse JSON response
            result = json.loads(content)
            
            normalized = self._normalize_result(result, heuristic_result)

            logger.info(f"Resume analysis completed successfully, score: {normalized['score']}")
            return normalized
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {str(e)}")
            return heuristic_result
        except ValueError as e:
            logger.error(f"Validation error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"OpenAI API error, using heuristic fallback: {str(e)}")
            return heuristic_result


# Singleton instance
ai_service = AIService()
