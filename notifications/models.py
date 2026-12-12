from django.db import models
from django.conf import settings

# Create your models here.
class Notification(models.Model):
    NOTIFICATION_TYPE = [
    ('interview_scheduled', 'Interview Scheduled'),
    ('interview_updated', 'Interview Updated'),
    ('interview_cancelled', 'Interview Cancelled'),
    ('interview_completed', 'Interview Completed'),
    ('application_received', 'New Application'),
    ('application_reviewed', 'Application Reviewed'),
    ('application_shortlisted', 'Application Shortlisted'),
    ('application_rejected', 'Application Rejected'),
    ('application_accepted', 'Application Accepted'),
]

    recipint = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='notifications')
    interview = models.ForeignKey('interviews.Interview',on_delete=models.SET_NULL,null=True,blank=True,related_name='notifications')
    notification_type = models.CharField(max_length=30,choices=NOTIFICATION_TYPE)
    title = models.CharField(max_length=255)
    message = models.TextField()
    application = models.ForeignKey('jobs.JobApplication', on_delete=models.SET_NULL,null=True,blank=True,related_name='notifications')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title