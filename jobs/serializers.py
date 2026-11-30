
from rest_framework import serializers
from .models import Job, SavedJob, JobApplication


class JobSerializer(serializers.ModelSerializer):

    class Meta:
        model = Job
        fields = '__all__'
        read_only_fields = ['recruiter', 'created_at']


class JobApplicationSerializer(serializers.ModelSerializer):

    candidate_username = serializers.CharField(
        source='candidate.username',
        read_only=True
    )

    job_title = serializers.CharField(
        source='job.title',
        read_only=True
    )

    class Meta:
        model = JobApplication
        fields = [
            'id', 'job', 'job_title', 'candidate',
            'candidate_username', 'resume', 'applied_at', 'status'
        ]

        read_only_fields = [
            'id', 'candidate', 'candidate_username',
            'job_title', 'applied_at', 'status'
        ]

    def validate(self, attrs):
        user = self.context['request'].user
        job = attrs.get('job')

        already_applied = JobApplication.objects.filter(
            job=job,
            candidate=user
        ).exists()

        if already_applied:
            raise serializers.ValidationError({
                "detail": "You have already applied for this job."
            })

        return attrs

    def validate_resume(self, value):
        if value:
            if not value.name.lower().endswith('.pdf'):
                raise serializers.ValidationError(
                    "Only PDF files are allowed."
                )

            if value.size > 2 * 1024 * 1024:
                raise serializers.ValidationError(
                    "Resume size must be under 2 MB."
                )

        return value


class ApplicationStatusSerializer(serializers.ModelSerializer):

    class Meta:
        model = JobApplication
        fields = ['id', 'status']
        read_only_fields = ['id']


class SavedJobSerializer(serializers.ModelSerializer):

    class Meta:
        model = SavedJob
        fields = ['id', 'job', 'saved_at']
        read_only_fields = ['id', 'saved_at']