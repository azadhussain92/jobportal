from django.contrib.auth.models import User
from django.db import models 
from django.conf import settings

# Create your models here.
class Job(models.Model):
    recruiter = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='posted_jobs')
    title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=150)
    job_type = models.CharField(max_length=50,choices=[
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('internship', 'Internship'),
        ('contract', 'Contract')
    ])
    salary = models.CharField(max_length=100, blank=True)
    vacancies = models.PositiveIntegerField(default=1)
    required_skills = models.TextField(blank=True)
    category = models.CharField(max_length=30,choices=[
        ('software', 'Software Development'),
        ('data', 'Data & Analytics'),
        ('design', 'Design'),
        ('hr', 'Human Resources'),
    ],blank=True,default=''
    )
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    def __str__(self):
        return self.title

# Candidate Job Application API
class JobApplication(models.Model):
    job = models.ForeignKey(Job,on_delete=models.CASCADE,related_name='applications')
    candidate = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='applications')
    applied_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20,default='pending')
    resume = models.FileField(upload_to='resumes/',blank=True,null=True)

    class Meta:
        unique_together = ('job','candidate')

    def __str__(self):
        return f"{self.candidate} - {self.job.title}"

# This feature allows candidates to save jobs and view them later.
class SavedJob(models.Model):
    candidate = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='saved_jobs')
    job = models.ForeignKey(Job,on_delete=models.CASCADE,related_name='saved_jobs')
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('candidate','job')

    def __str__(self):
        return f"{self.candidate.username} - {self.job.title}"


# Add a Resume Parser model
class ParsedResume(models.Model):

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    candidate = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='parsed_resume'
    )

    resume_hash = models.CharField(max_length=64, blank=True)

    parsed_data = models.JSONField(default=dict, blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    parse_error = models.TextField(blank=True)

    parsed_at = models.DateTimeField(null=True, blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Parsed Resume - {self.candidate.username}"
