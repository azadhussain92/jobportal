from django.urls import path
from .views import RegisterAPIView,LoginAPIView,ProfileAPIView,AdminDashboardAPIView,RecruiterDashboardAPIView,CandidateDashboardAPIView,CandidateProfileAPIView,ChangePasswordAPIView
from .views import home,register_page,login_page,candidate_dashboard_page,recruiter_dashboard_page

urlpatterns = [
    # Frontend pages
    path('', home, name='home'),
    path('register/',register_page,name='register_page'),
    path('login/',login_page,name='login_page'),
    path('candidate-dashboard/', candidate_dashboard_page, name='candidate_dashboard_page'),
    path('recruiter-dashboard/',recruiter_dashboard_page, name='recruiter_dashboard_page'),

     # Backend APIs
    path('api/register/',RegisterAPIView.as_view(),name='register_api'),
    path('api/login/',LoginAPIView.as_view(),name='login_api'),
    path('profile/',ProfileAPIView.as_view(),name='profile_api'),
    path('api/admin-dashboard/',AdminDashboardAPIView.as_view()),
    path('api/recruiter-dashboard/',RecruiterDashboardAPIView.as_view()),
    path('api/candidate-dashboard/',CandidateDashboardAPIView.as_view()),
    path('candidate-profile/',CandidateProfileAPIView.as_view(),name='candidate_profile'),
    path('change-password/', ChangePasswordAPIView.as_view(), name='change_password'),
]
