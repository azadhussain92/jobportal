from django.contrib import admin
from .models import Job,JobApplication,SavedJob
# Register your models here.
admin.site.register(Job)
admin.site.register(JobApplication)
admin.site.register(SavedJob)