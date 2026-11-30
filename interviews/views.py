
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Interview
from .serializers import InterviewSerializer

from accounts.permissions import IsRecruiter, IsCandidate
from notifications.models import Notification


# 1. Recruiter schedules an interview
class CreateInterviewAPIView(generics.CreateAPIView):

    serializer_class = InterviewSerializer
    permission_classes = [IsAuthenticated, IsRecruiter]

    def perform_create(self, serializer):

        application = serializer.validated_data['application']

        # Check job ownership
        if application.job.recruiter != self.request.user:
            raise PermissionDenied(
                "You cannot schedule an interview for this application."
            )

        interview = serializer.save(
            recruiter=self.request.user
        )

        # Create notification for candidate
        Notification.objects.create(
            recipint=application.candidate,
            interview=interview,
            notification_type='interview_scheduled',
            title='Interview Scheduled',
            message=(
                f"Your interview for {application.job.title} "
                f"has been scheduled on {interview.interview_date} "
                f"at {interview.interview_time}."
            )
        )


# 2. Recruiter views their scheduled interviews
class RecruiterInterviewListAPIView(generics.ListAPIView):

    serializer_class = InterviewSerializer
    permission_classes = [IsAuthenticated, IsRecruiter]

    def get_queryset(self):

        return Interview.objects.filter(
            recruiter=self.request.user
        ).select_related(
            'application__candidate',
            'application__job'
        ).order_by('-interview_date', '-interview_time')


# 3. Candidate views their scheduled interviews
class CandidateInterviewListAPIView(generics.ListAPIView):

    serializer_class = InterviewSerializer
    permission_classes = [IsAuthenticated, IsCandidate]

    def get_queryset(self):

        return Interview.objects.filter(
            application__candidate=self.request.user
        ).select_related(
            'application__candidate',
            'application__job',
            'recruiter'
        ).order_by('-interview_date', '-interview_time')


# 4. Recruiter updates interview details and status
class UpdateInterviewAPIView(generics.UpdateAPIView):

    serializer_class = InterviewSerializer
    permission_classes = [IsAuthenticated, IsRecruiter]

    http_method_names = ['put', 'patch', 'head', 'options']

    def get_queryset(self):

        return Interview.objects.filter(
            recruiter=self.request.user
        ).select_related(
            'application__candidate',
            'application__job'
        )

    def perform_update(self, serializer):

        interview = self.get_object()

        old_date = interview.interview_date
        old_time = interview.interview_time
        old_type = interview.interview_type
        old_status = interview.status
        old_link = interview.metting_link
        old_location = interview.location

        updated_interview = serializer.save()

        details_changed = (
        old_date != updated_interview.interview_date or
        old_time != updated_interview.interview_time or
        old_type != updated_interview.interview_type or
        old_link != updated_interview.metting_link or
        old_location != updated_interview.location
        )

        candidate = updated_interview.application.candidate
        job_title = updated_interview.application.job.title

        # Interview cancelled
        if (
            updated_interview.status == 'cancelled'
            and old_status != 'cancelled'
        ):

            Notification.objects.create(
                recipint=candidate,
                interview=updated_interview,
                notification_type='interview_cancelled',
                title='Interview Cancelled',
                message=(
                    f"Your interview for {job_title} "
                    f"has been cancelled."
                )
            )

        # Interview completed
        elif (
            updated_interview.status == 'completed'
            and old_status != 'completed'
        ):

            Notification.objects.create(
                recipint=candidate,
                interview=updated_interview,
                notification_type='interview_completed',
                title='Interview Completed',
                message=(
                    f"Your interview for {job_title} "
                    f"has been completed."
                )
            )

        # Interview details or status updated
        elif details_changed or old_status != updated_interview.status:

            Notification.objects.create(
                recipint=candidate,
                interview=updated_interview,
                notification_type='interview_updated',
                title='Interview Updated',
                message=(
                    f"Your interview for {job_title} "
                    f"has been updated. Please check the new details."
                )
            )