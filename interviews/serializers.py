
from rest_framework import serializers
from .models import Interview
from jobs.models import JobApplication


class InterviewSerializer(serializers.ModelSerializer):

    candidate_username = serializers.CharField(
        source='application.candidate.username',
        read_only=True
    )
    company_name = serializers.CharField(
    source='application.job.company_name',
    read_only=True
    )

    job_title = serializers.CharField(
        source='application.job.title',
        read_only=True
    )

    meeting_link = serializers.URLField(
        source='metting_link',
        required=False,
        allow_null=True,
        allow_blank=True
    )

    application = serializers.PrimaryKeyRelatedField(
        queryset=JobApplication.objects.all()
    )

    class Meta:
        model = Interview
        fields = [
            'id',
            'application',
            'candidate_username',
            'job_title',
            'company_name',
            'recruiter',
            'interview_date',
            'interview_time',
            'interview_type',
            'meeting_link',
            'location',
            'status',
            'note',
            'created_at',
        ]

        read_only_fields = [
            'id',
            'recruiter',
            'created_at',
            'candidate_username',
            'job_title',
        ]

    def validate(self, attrs):

        application = attrs.get(
            'application',
            self.instance.application if self.instance else None
        )

        if self.instance and 'application' in attrs:
            if application != self.instance.application:
                raise serializers.ValidationError({
                    'application': 'You cannot change the application.'
                })

        if not self.instance:
            if application.status not in ['shortlisted', 'accepted']:
                raise serializers.ValidationError({
                    'application': 'Only shortlisted or accepted candidates can be scheduled for an interview.'
                })

        interview_type = attrs.get(
            'interview_type',
            self.instance.interview_type if self.instance else None
        )

        meeting_link = attrs.get(
            'metting_link',
            self.instance.metting_link if self.instance else None
        )

        location = attrs.get(
            'location',
            self.instance.location if self.instance else None
        )

        if interview_type == 'online' and not meeting_link:
            raise serializers.ValidationError({
                'meeting_link': 'Meeting link is required for online interviews.'
            })

        if interview_type == 'offline' and not location:
            raise serializers.ValidationError({
                'location': 'Location is required for offline interviews.'
            })

        return attrs
