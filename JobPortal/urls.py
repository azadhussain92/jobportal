"""
URL configuration for JobPortal project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from rest_framework_simplejwt.views import TokenRefreshView
from django.conf import settings
from django.conf.urls.static import static
from jobs.views import (job_list_page,job_detail_page,edit_job_page,apply_job_page)
from drf_spectacular.views import (SpectacularAPIView,SpectacularSwaggerView)


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('accounts.urls')),
    # path('api/accounts/',include('accounts.urls')),
    # path('jobs/',include('jobs.urls')),
    path('api/jobs/', include('jobs.urls')),
    # path('companies/',include('companies.urls')),
    # path('applications/',include('applications.urls')),
    path('api/interviews/',include('interviews.urls')),
    path('api/notifications/',include('notifications.urls')),
    path("api/resume/", include("resume_enhancer.urls")),


    path('api/token/refresh/',TokenRefreshView.as_view()),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/',SpectacularSwaggerView.as_view(url_name='schema'),name='swagger-ui'),
    path('jobs/', job_list_page, name='job_list_page'),
    path('job-detail/<int:pk>/', job_detail_page, name='job_detail_page'),
    path('apply-job/<int:pk>/', apply_job_page, name='apply_job_page'),
    # Edit Job Page
    path('edit-job/<int:pk>/', edit_job_page, name='edit_job_page'),
    

]


if settings.DEBUG:urlpatterns += static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)