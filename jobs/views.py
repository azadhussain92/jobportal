from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework  import status
from rest_framework.permissions import AllowAny
from .permissions import IsJobOwner
from .models import Job, SavedJob, ParsedResume
from .serializers import JobSerializer,JobApplicationSerializer,JobApplication,SavedJobSerializer,ApplicationStatusSerializer
from accounts.permissions import IsRecruiter,IsCandidate,IsAdmin
from .pagination import JobPagination
import hashlib
import json
from django.utils import timezone
from django.conf import settings
from google import genai
from pypdf import PdfReader
import io
# Create your views here.
class PostJobAPIView(generics.CreateAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated,IsRecruiter]
    def perform_create(self, serializer):
        serializer.save(recruiter=self.request.user)
class JobDetailAPIview(generics.RetrieveAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [AllowAny]
class JobUpdateAPIView(generics.UpdateAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated,IsRecruiter,IsJobOwner]
class JobDeleteAPIView(generics.DestroyAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated,IsRecruiter,IsJobOwner]
# AI RESUME PARSER
# ==========================================
def parse_candidate_resume(application):
    if not application.resume:
        return
    try:
        # Read uploaded PDF
        with application.resume.open("rb") as pdf_file:
            file_bytes = pdf_file.read()
        # Generate resume hash
        resume_hash = hashlib.sha256(file_bytes).hexdigest()
        # Reuse existing parsed resume if unchanged
        existing = ParsedResume.objects.filter(
            candidate=application.candidate,
            resume_hash=resume_hash,
            status="completed"
        ).first()
        if existing:
            return
        # Extract PDF text
        pdf = PdfReader(io.BytesIO(file_bytes))
        if len(pdf.pages) > 10:
            raise ValueError("Resume must contain 10 pages or fewer.")
        resume_text = "\n".join(
            page.extract_text() or ""
            for page in pdf.pages
        )
        if not resume_text.strip():
            raise ValueError("No readable text found in resume.")
        if len(resume_text) > 20000:
            raise ValueError("Resume text is too long.")
        # Gemini API key
        api_key = getattr(settings, "GEMINI_API_KEY", None)
        if not api_key:
            raise ValueError("Gemini API key is not configured.")
        # Resume parsing prompt
        prompt = f"""
You are an expert resume parser.
Extract information from the candidate's resume.
RESUME:
{resume_text}
Return only valid JSON using this structure:
{{
    "full_name": "",
    "email": "",
    "phone": "",
    "location": "",
    "professional_summary": "",
    "skills": [],
    "experience": [],
    "education": [],
    "projects": [],
    "certifications": []
}}
RULES:
- Extract only information present in the resume.
- Do not invent missing information.
- Keep dates exactly as written.
- Use empty strings or empty arrays for missing information.
- Skills must be an array of strings.
- Experience, education and projects must be arrays of objects.
- Return JSON only.
"""
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "max_output_tokens": 2500
            }
        )
        if not response.text:
            raise ValueError("AI returned an empty response.")
        parsed_data = json.loads(response.text)
        if not isinstance(parsed_data, dict):
            raise ValueError("Invalid parsed resume format.")
        # Save parsed resume in MySQL
        ParsedResume.objects.update_or_create(
            candidate=application.candidate,
            defaults={
                "resume_hash": resume_hash,
                "parsed_data": parsed_data,
                "status": "completed",
                "parse_error": "",
                "parsed_at": timezone.now()
            }
        )
    except Exception as e:
        print("RESUME PARSING ERROR:", repr(e))
        ParsedResume.objects.update_or_create(
            candidate=application.candidate,
            defaults={
                "status": "failed",
                "parse_error": str(e)[:2000]
            }
        )
#This API allows candidates to apply for a job.
class ApplyJobAPIView(generics.CreateAPIView):
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated, IsCandidate]
    def perform_create(self, serializer):
        application = serializer.save(
            candidate=self.request.user
        )
        # Parse candidate resume
        parse_candidate_resume(application)
        # Create recruiter notification
        from notifications.models import Notification
        Notification.objects.create(
            recipint=application.job.recruiter,
            application=application,
            notification_type='application_received',
            title='New Job Application',
            message=(
                f"{application.candidate.username} applied for "
                f"{application.job.title}."
            )
        )
#This API allows candidates to see all jobs they have applied for.
class MyApplicationsAPIView(generics.ListAPIView):
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated, IsCandidate]
    def get_queryset(self):
        return JobApplication.objects.filter(
            candidate=self.request.user
        )
# This API allows recruiters to view applications submitted for their own job postings.
class RecruiterApplicationsAPIView(generics.ListAPIView):
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated, IsRecruiter]
    def get_queryset(self):
        return JobApplication.objects.filter(
            job__recruiter=self.request.user
        )
#This API allows recruiters to change an application's status to Accepted or Rejected.
class ApplicationStatusUpdateAPIView(generics.UpdateAPIView):
    queryset = JobApplication.objects.all()
    serializer_class = ApplicationStatusSerializer
    permission_classes = [IsAuthenticated, IsRecruiter]
    def get_queryset(self):
        return JobApplication.objects.filter(
            job__recruiter=self.request.user
        )
    def perform_update(self, serializer):
        old_status = self.get_object().status
        application = serializer.save()
        new_status = application.status
        # Don't create notification if status is unchanged
        if old_status == new_status:
            return
        from notifications.models import Notification
        notification_data = {
            'review': {
                'type': 'application_reviewed',
                'title': 'Your Application Reviewed',
                'message': (
                    f'Your application for {application.job.title} '
                    'has been reviewed by the recruiter.'
                )
            },
            'shortlisted': {
                'type': 'application_shortlisted',
                'title': 'Congratulations! You are Shortlisted',
                'message': (
                    f'Your application for {application.job.title} '
                    'has been shortlisted.'
                )
            },
            'rejected': {
                'type': 'application_rejected',
                'title': 'Your Application Has Been Rejected',
                'message': (
                    f'Unfortunately, your application for {application.job.title} '
                    'has been rejected by the recruiter.'
                )
            },
            'accepted': {
                'type': 'application_accepted',
                'title': 'Congratulations! Application Accepted',
                'message': (
                    f'Your application for {application.job.title} '
                    'has been accepted.'
                )
            }
        }
        notification = notification_data.get(new_status)
        if notification:
            Notification.objects.create(
                recipint=application.candidate,
                application=application,
                notification_type=notification['type'],
                title=notification['title'],
                message=notification['message']
            )
# Now candidates should be able to check whether their applications are Pending, Accepted, or Rejected.
class CandidateApplicationStatusAPIView(generics.ListAPIView):
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated, IsCandidate]
    def get_queryset(self):
        return JobApplication.objects.filter(
            candidate=self.request.user
        )
# Now we will build APIs for Admin to manage all job postings.
class AdminJobListAPIView(generics.ListAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated,IsAdmin]
# This API allows the Admin to delete any job posting.
class AdminDeleteJobAPIView(generics.DestroyAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes =[IsAuthenticated,IsAdmin]
#  This API allows Admin to view all job applications across the platform.
class AdminApplicationListAPIview(generics.ListAPIView):
    queryset = Job.objects.all()
    serializer_class = JobSerializer
    permission_classes = [IsAuthenticated,IsAdmin]
# Now candidates can search for jobs by title, location, or company.
class JobSerchAPIview(generics.ListAPIView):
    serializer_class = JobSerializer
    permission_classes = [AllowAny]
    def get_queryset(self):
        queryset = Job.objects.all()
        title = self.request.query_params.get('title')
        location = self.request.query_params.get('location')
        if title:
            queryset = queryset.filter(title__icontains=title)
        if location:
            queryset = queryset.filter(location__icontains= location)
        return queryset
# Add a Recruiter Jobs API
class RecruiterJobListAPIView(generics.ListAPIView):
    serializer_class = JobSerializer
    # permission_classes = [IsAuthenticated,IsRecruiter]
    permission_classes = [IsAuthenticated, IsRecruiter]
    def get_queryset(self):
        return Job.objects.filter(
            recruiter=self.request.user
        )
# Now candidates can filter jobs by salary and job type.
class JobFilterAPIView(generics.ListAPIView):
    serializer_class = JobSerializer
    permission_classes = [AllowAny]
    def get_queryset(self):
        queryset = Job.objects.all()
        salary = self.request.query_params.get('salary')
        job_type = self.request.query_params.get('job_type')
        if salary:
            queryset = queryset.filter(salary__gte=salary)
        if job_type:
            queryset = queryset.filter(job_type__iexact=job_type)
        return queryset
class JobListAPIView(generics.ListAPIView):
    serializer_class = JobSerializer
    permission_classes = [AllowAny]
    pagination_class = JobPagination
    def get_queryset(self):
        queryset = Job.objects.filter(is_active=True)
        # Search by job title or company
        title = self.request.query_params.get('title')
        if title:
            from django.db.models import Q
            queryset = queryset.filter(
                Q(title__icontains=title) |
                Q(company_name__icontains=title)
            )
        # Location filter
        location = self.request.query_params.get('location')
        if location:
            queryset = queryset.filter(
                location__icontains=location
            )
        # Category filter
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        # Job type filter
        job_type = self.request.query_params.get('job_type')
        if job_type:
            queryset = queryset.filter(job_type=job_type)
        # Sorting
        sort_by = self.request.query_params.get('sort', 'newest')
        if sort_by == 'newest':
            queryset = queryset.order_by('-created_at')
        elif sort_by == 'oldest':
            queryset = queryset.order_by('created_at')
        elif sort_by == 'salary_high':
            queryset = queryset.order_by('-salary')
        elif sort_by == 'salary_low':
            queryset = queryset.order_by('salary')
        else:
            queryset = queryset.order_by('-created_at')
        return queryset
# Update your existing JobSearchAPIView:
class JobSearchAPIView(generics.ListAPIView):
    serializer_class = JobSerializer
    permission_classes = [AllowAny]
    pagination_class = JobPagination
    def get_queryset(self):
        queryset = Job.objects.all()
        title = self.request.query_params.get('title')
        location = self.request.query_params.get('location')
        min_salary = self.request.query_params.get('min_salary')
        max_salary = self.request.query_params.get('max_salary')
        # job_type = self.request.query_params.get('job_tpye')
        job_type = self.request.query_params.get('job_type')
        if title:
            queryset = queryset.filter(title__icontains=title)
        if location:
            queryset = queryset.filter(location__icontains=location)
        if min_salary:
            # queryset = queryset.filter(min_salary__icontains=min_salary)
            queryset = queryset.filter(min_salary__icontains=min_salary)
        if max_salary:
            # queryset = queryset.filter(max_salary__icontains=max_salary)
            queryset = queryset.filter(max_salary__icontains=max_salary)
        if job_type:
            queryset = queryset.filter(job_type__icontains=job_type)
        return queryset
# Save Job and Unsave Job APIs.
class SaveJobAPIView(generics.CreateAPIView):
    serializer_class = SavedJobSerializer
    permission_classes = [IsAuthenticated, IsCandidate]
    def create(self, request, *args, **kwargs):
        job_id = request.data.get('job')
        if not job_id:
            return Response(
                {'detail': 'Job ID is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        job = Job.objects.filter(
            id=job_id,
            is_active=True
        ).first()
        if not job:
            return Response(
                {'detail': 'Job not found or inactive.'},
                status=status.HTTP_404_NOT_FOUND
            )
        saved_job, created = SavedJob.objects.get_or_create(
            candidate=request.user,
            job=job
        )
        if not created:
            return Response(
                {'detail': 'You have already saved this job.'},
                status=status.HTTP_200_OK
            )
        serializer = self.get_serializer(saved_job)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )
# Create the Unsave Job API
class UnsaveJobAPIView(generics.DestroyAPIView):
    serializer_class = SavedJobSerializer
    permission_classes = [IsAuthenticated,IsCandidate]
    def get_queryset(self):
        return SavedJob.objects.filter(candidate=self.request.user)
# My Saved Jobs API.
class MySavedJobAPIview(generics.ListAPIView):
    serializer_class = SavedJobSerializer
    permission_classes = [IsAuthenticated,IsCandidate]
    def get_queryset(self):
        return SavedJob.objects.filter(candidate=self.request.user).select_related('job')
    
class RecruiterCandidateRankingAPIView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated, IsRecruiter]
    def get(self, request, job_id):
        # Check job ownership
        if not Job.objects.filter(
            id=job_id,
            recruiter=request.user
        ).exists():
            return Response(
                {"error": "Job not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        applications = JobApplication.objects.filter(
            job_id=job_id,
            job__recruiter=request.user
        ).select_related('candidate', 'job')
        ranked_candidates = []
        for application in applications:
            parsed_resume = ParsedResume.objects.filter(
                candidate=application.candidate
            ).first()
            resume_data = (
                parsed_resume.parsed_data if parsed_resume else {}
            )
            candidate_skills = resume_data.get('skills', [])
            required_skills = application.job.required_skills or ""
            skill_match = calculate_skill_match(
                candidate_skills,
                required_skills
            )
            ranked_candidates.append({
                "application_id": application.id,
                "candidate_name": (
                    application.candidate.get_full_name()
                    or application.candidate.username
                ),
                "candidate_email": application.candidate.email,
                "job_title": application.job.title,
                "application_status": application.status,
                "match_score": skill_match["match_score"],
                "matched_skills": skill_match["matched_skills"],
                "missing_skills": skill_match["missing_skills"],
                "resume_status": (
                    parsed_resume.status if parsed_resume else "pending"
                )
            })
        # Highest matching score first
        ranked_candidates.sort(
            key=lambda candidate: candidate["match_score"],
            reverse=True
        )
        # Add ranking numbers
        for index, candidate in enumerate(ranked_candidates, start=1):
            candidate["rank"] = index
        return Response({
            "job_id": job_id,
            "total_candidates": len(ranked_candidates),
            "ranked_candidates": ranked_candidates
        })
def job_list_page(request):
    return render(request, 'jobs/job_list.html')
def job_detail_page(request, pk):
    return render(request, 'jobs/job_detail.html', {
        'job_id': pk
    })
def apply_job_page(request, pk):
    return render(request, 'jobs/apply_job.html', {
        'job_id': pk
    })
def edit_job_page(request,pk):
    return render(request,'accounts/edit_job.html',{'job_id':pk})

def calculate_skill_match(candidate_skills, required_skills):
    if isinstance(candidate_skills, str):
        candidate_skills = candidate_skills.split(',')
    if isinstance(required_skills, str):
        required_skills = required_skills.replace('\n', ',').split(',')
    candidate_set = {
        skill.strip().lower()
        for skill in candidate_skills
        if skill.strip()
    }
    required_set = {
        skill.strip().lower()
        for skill in required_skills
        if skill.strip()
    }
    matched = candidate_set.intersection(required_set)
    missing = required_set - candidate_set
    total = len(required_set)
    score = round((len(matched) / total) * 100) if total else 0
    return {
        "match_score": score,
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "total_required_skills": total
    }

class RecruiterParsedResumeAPIView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated, IsRecruiter]
    def get(self, request, application_id):
        try:
            application = JobApplication.objects.select_related(
                'candidate', 'job'
            ).get(
                id=application_id,
                job__recruiter=request.user
            )
        except JobApplication.DoesNotExist:
            return Response(
                {"error": "Application not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        parsed_resume = ParsedResume.objects.filter(
            candidate=application.candidate
        ).first()
        candidate = application.candidate
        # Parsed resume data
        resume_data = (
            parsed_resume.parsed_data if parsed_resume else {}
        )
        # Candidate skills
        candidate_skills = resume_data.get('skills', [])
        # Job required skills
        required_skills = application.job.required_skills or ""
        # Calculate matching score
        skill_match = calculate_skill_match(
            candidate_skills,
            required_skills
        )
        return Response({
            "application_id": application.id,
            "candidate": {
                "name": candidate.get_full_name() or candidate.username,
                "username": candidate.username,
                "email": candidate.email,
                "phone": getattr(candidate, "phone", "")
            },
            "job_title": application.job.title,
            "application_status": application.status,
            "original_resume": (
                request.build_absolute_uri(application.resume.url)
                if application.resume else None
            ),
            "resume_status": (
                parsed_resume.status if parsed_resume else "pending"
            ),
            "parse_error": (
                parsed_resume.parse_error if parsed_resume else ""
            ),
            "parsed_resume": resume_data,
            # NEW: Candidate Job Matching
            "skill_match": skill_match
        })