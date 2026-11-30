from django.db import models
from django.conf import settings
from jobs.models import JobApplication

# Create your models here.
class Interview(models.Model):
    INTERVIEW_TYPE = [
        ('online','Online'),
        ('offline','Offline'),
    ]

    STATUS_TYPES = [
         ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    application = models.ForeignKey(JobApplication,on_delete=models.CASCADE,related_name='interviews')
    recruiter = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='scheduled_interviews')
    interview_date = models.DateField()
    interview_time = models.TimeField()
    interview_type = models.CharField(max_length=20,choices=INTERVIEW_TYPE)
    metting_link = models.URLField(blank=True,null=True)
    location = models.CharField(max_length=255,blank=True,null=True)
    status = models.CharField(max_length=20,choices=STATUS_TYPES,default='scheduled')
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.application.candidate.username}-interview"
