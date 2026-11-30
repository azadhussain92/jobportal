from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('recruiter', 'Recruiter'),
        ('candidate', 'Candidate'),
    ]

    phone = models.CharField(max_length=15,blank=True)
    role = models.CharField(max_length=20,choices=ROLE_CHOICES,default='candidate')
    profile_image = models.ImageField(upload_to='profiles/',null=True,blank=True)


    def __str__(self):
        return self.username