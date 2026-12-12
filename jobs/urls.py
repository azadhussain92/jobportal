from django.urls import path
from .views import PostJobAPIView,JobListAPIView,JobDetailAPIview,JobUpdateAPIView,JobDeleteAPIView,ApplyJobAPIView,MyApplicationsAPIView,RecruiterApplicationsAPIView,ApplicationStatusUpdateAPIView,CandidateApplicationStatusAPIView,AdminJobListAPIView,AdminDeleteJobAPIView,AdminApplicationListAPIview,JobSerchAPIview,RecruiterJobListAPIView
from .views import JobFilterAPIView,SaveJobAPIView,UnsaveJobAPIView,MySavedJobAPIview,RecruiterParsedResumeAPIView,RecruiterCandidateRankingAPIView


urlpatterns = [
    path('post/',PostJobAPIView.as_view(),name='post_job'),
    path('list/',JobListAPIView.as_view(),name='job_list'),
    path('detail/<int:pk>/',JobDetailAPIview.as_view(),name='job_detail'),
    path('update/<int:pk>/',JobUpdateAPIView.as_view(),name='job_update'),
    path('delete/<int:pk>/',JobDeleteAPIView.as_view(),name='job_delete'),
    path('apply/', ApplyJobAPIView.as_view(), name='apply_job'),
    path('my-applications/', MyApplicationsAPIView.as_view(), name='my_applications'),
    path('recruiter-applications/',RecruiterApplicationsAPIView.as_view(),name='recruiter_applications'),
    path('application-status/<int:pk>/',ApplicationStatusUpdateAPIView.as_view(),name='application_status'),
    path('application-status/',CandidateApplicationStatusAPIView.as_view(),name='candidate_application_status'),
    path('admin-jobs/',AdminJobListAPIView.as_view(),name='admin_jobs'),
    path('admin-jobs/delete/<int:pk>/',AdminDeleteJobAPIView.as_view(),name='admin_jobs_delete'),
    path('admin-applications/',AdminApplicationListAPIview.as_view(),name='admin_applications'),
    path('search/',JobSerchAPIview.as_view(),name='job_search'),
    path('recruiter-jobs/',RecruiterJobListAPIView.as_view(),name='recruiter_jobs'),
    path('filter/',JobFilterAPIView.as_view(),name='job_filter'),
    path('save-job/',SaveJobAPIView.as_view(),name='save_job'),
    path('unsave-job/<int:pk>/',UnsaveJobAPIView.as_view(),name='unsave_job'),
    path('my-saved-jobs/',MySavedJobAPIview.as_view(),name='my_saved_jobs'),
    # path('jobs/', job_list_page, name='job_list_page'),

    path(
        'recruiter/parsed-resume/<int:application_id>/',
        RecruiterParsedResumeAPIView.as_view(),
        name='recruiter-parsed-resume'
    ),
    path('recruiter/<int:job_id>/candidate-ranking/',RecruiterCandidateRankingAPIView.as_view(),name='candidate-ranking'),

]