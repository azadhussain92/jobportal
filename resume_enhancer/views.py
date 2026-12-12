import io
import json
import re
import time
from django.conf import settings
from google import genai
from pypdf import PdfReader
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser


class ResumeEnhanceAPIView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    def post(self, request):
        # Candidate access only
        if getattr(request.user, "role", None) != "candidate":
            return Response(
                {"error": "Only candidates can use this feature."},
                status=403
            )
        # Get uploaded resume
        resume_file = request.FILES.get("resume")
        if not resume_file:
            return Response(
                {"error": "Please upload your resume."},
                status=400
            )
        # Validate PDF size
        if resume_file.size > 2 * 1024 * 1024:
            return Response(
                {"error": "PDF size must be below 2 MB."},
                status=400
            )
        # Validate PDF format
        file_bytes = resume_file.read()
        if not file_bytes.startswith(b"%PDF"):
            return Response(
                {"error": "Please upload a valid PDF file."},
                status=400
            )
        # Extract PDF text
        try:
            pdf = PdfReader(io.BytesIO(file_bytes))
            if len(pdf.pages) > 10:
                return Response(
                    {"error": "Resume must contain 10 pages or fewer."},
                    status=400
                )
            resume_text = "\n".join(
                page.extract_text() or ""
                for page in pdf.pages
            )
        except Exception:
            return Response(
                {"error": "Unable to read this PDF."},
                status=400
            )
        if not resume_text.strip():
            return Response(
                {"error": "No readable text found in this PDF."},
                status=400
            )
        if len(resume_text) > 20000:
            return Response(
                {"error": "Resume text is too long."},
                status=400
            )
        # Optional job details
        target_role = request.data.get(
            "target_job_role", ""
        ).strip()
        job_description = request.data.get(
            "target_job_description", ""
        ).strip()
        # Check API key
        api_key = getattr(settings, "GEMINI_API_KEY", None)
        if not api_key:
            return Response(
                {"error": "Gemini API key is not configured."},
                status=503
            )
        # AI prompt
        prompt = f"""
You are an expert professional resume writer and ATS resume analyzer.
Your task is to improve the candidate's resume and generate a detailed
ATS evaluation report.
ORIGINAL RESUME:
{resume_text}
TARGET ROLE:
Python Backend Developer
INSTRUCTIONS:
1. Improve grammar, spelling, and sentence structure.
2. Write a professional and impactful summary.
3. Organize technical skills into clear categories.
4. Improve professional experience descriptions.
5. Improve project descriptions using professional action verbs.
6. Identify relevant ATS keywords.
7. Evaluate resume strengths and weaknesses.
8. Suggest missing information that could improve the resume.
IMPORTANT RULES:
- Never invent experience, skills, qualifications, or achievements.
- Never invent company names, project names, dates, or certifications.
- Preserve all original dates exactly.
- Do not change future dates automatically.
- Mark uncertain information as [CONFIRM].
- Do not create fake performance metrics.
- Only suggest additional technologies if the candidate genuinely knows them.
- Use ATS-friendly headings and bullet points.
- Keep the resume professional and easy to read.
- The ATS score is an estimate, not a guaranteed ATS result.
OUTPUT FORMAT:
# CANDIDATE NAME
Python Backend Developer
## PROFESSIONAL SUMMARY
Write a strong professional summary based on the original resume.
## TECHNICAL SKILLS
Organize skills into:
- Programming Languages
- Backend Frameworks
- Databases
- API & Security
- Frontend Technologies
- Developer Tools
Only include skills supported by the original resume.
## PROFESSIONAL EXPERIENCE
Include:
- Company name
- Location
- Job designation
- Original employment dates
- Improved responsibility bullet points
## KEY PROJECTS
For each project include:
- Project name
- Technologies used
- Original project dates
- 3 to 5 detailed professional bullet points
## CERTIFICATIONS
List the original certifications.
## EDUCATION
Include:
- College name
- Degree
- University
- Graduation year
- CGPA or percentage
# ATS & RESUME EVALUATION REPORT
## 1. ATS Keywords Identified & Leveraged
List relevant technical and role-specific keywords.
## 2. Resume Strengths
Explain the strongest areas of the candidate's resume.
## 3. Weaknesses & Critical Issues
Identify genuine issues in formatting, content, grammar,
missing information, and project descriptions.
## 4. Suggested Missing Information
Suggest useful improvements such as testing, deployment,
GitHub links, and additional technical skills.
Clearly mark these as suggestions, not existing qualifications.
## 5. ATS SCORE BREAKDOWN
Calculate an estimated score out of 100:
- Resume structure and readability: 20 points
- Relevant skills and keywords: 30 points
- Experience and projects: 25 points
- Education and qualifications: 10 points
- Grammar and presentation: 15 points
Return a total score between 0 and 100.
RETURN ONLY VALID JSON in this exact structure:
{{
    "ats_score": 80,
    "enhanced_resume": "Complete improved resume and detailed ATS evaluation report"
}}
"""
        # Call Gemini with automatic retry
        try:
            client = genai.Client(api_key=api_key)

            response = None

            for attempt in range(3):
                try:
                    response = client.models.generate_content(
                        model="gemini-3.8-flash",
                        contents=prompt
                    )
                    break

                except Exception as e:
                    error_message = str(e).upper()

                    temporary_error = any(
                        error in error_message
                        for error in [
                            "503",
                            "UNAVAILABLE",
                            "429",
                            "RESOURCE_EXHAUSTED",
                            "500",
                            "502",
                            "504"
                        ]
                    )

                    if temporary_error and attempt < 2:
                        wait_time = 2 ** (attempt + 1)

                        print(
                            f"Gemini temporarily unavailable. "
                            f"Retrying in {wait_time} seconds..."
                        )

                        time.sleep(wait_time)
                    else:
                        raise

            if response is None:
                return Response(
                    {"error": "Gemini is temporarily unavailable. Please try again later."},
                    status=503
                )

            ai_result = response.text

            if not ai_result:
                return Response(
                    {"error": "AI did not return a response."},
                    status=502
                )

            # Remove Markdown JSON code fences
            ai_result = ai_result.strip()

            ai_result = re.sub(
                r"^```(?:json)?\s*|\s*```$",
                "",
                ai_result
            )

            # Parse AI JSON response
            result = json.loads(ai_result)

            ats_score = result.get("ats_score")
            enhanced_resume = result.get("enhanced_resume")

            # Validate ATS score
            if (
                isinstance(ats_score, bool)
                or not isinstance(ats_score, (int, float))
                or not 0 <= ats_score <= 100
            ):
                raise ValueError("Invalid ATS score returned by AI.")

            if (
                not isinstance(enhanced_resume, str)
                or not enhanced_resume.strip()
            ):
                raise ValueError("Invalid enhanced resume returned by AI.")

            return Response({
                "message": "Resume analyzed successfully.",
                "original_text": resume_text,
                "enhanced_resume": enhanced_resume,
                "ats_score": round(ats_score)
            })

        except Exception as e:
            print("GEMINI API ERROR:", repr(e))

            return Response({
                "error": "AI analysis failed. Please try again later."
            }, status=502)