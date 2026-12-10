from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework  import status
from rest_framework.permissions import AllowAny
from .permissions import IsJobOwner
from .models import Job,SavedJob
from .serializers import JobSerializer,JobApplicationSerializer,JobApplication,SavedJobSerializer,ApplicationStatusSerializer
from accounts.permissions import IsRecruiter,IsCandidate,IsAdmin
from .pagination import JobPagination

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

#This API allows candidates to apply for a job.
class ApplyJobAPIView(generics.CreateAPIView):
    serializer_class = JobApplicationSerializer
    permission_classes = [IsAuthenticated, IsCandidate]

    def perform_create(self, serializer):
        application = serializer.save(candidate=self.request.user)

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