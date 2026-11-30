from django.shortcuts import render
from rest_framework import generics
from rest_framework.permissions import AllowAny,IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import RegisterSerializer,CustomTokenSerializer,UserProfileSerializer

from.permissions import IsAdmin,IsCandidate,IsRecruiter
from rest_framework.response import Response
from django.views.decorators.csrf import ensure_csrf_cookie
from jobs.serializers import JobSerializer
from .serializers import ChangePasswordSerializer
from rest_framework import status
# Create your views here.

# Registration API
class RegisterAPIView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class LoginAPIView(TokenObtainPairView):
    serializer_class = CustomTokenSerializer

class ProfileAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user

class AdminDashboardAPIView(generics.GenericAPIView):
    permission_classes = [IsAdmin]

    def get(self,request):
        return Response({
            "message ": "Welcome to admin."
        })

class RecruiterDashboardAPIView(generics.GenericAPIView):
    permission_classes = [IsRecruiter]

    def get(self, request):

        return Response({
            "message": "Welcome to Recruiter.",
            "username": request.user.username,
            "role": request.user.role,
            "total_jobs": 0,
            "total_applications": 0,
            "active_jobs": 0
        })

class CandidateDashboardAPIView(generics.GenericAPIView):
    permission_classes = [IsCandidate]

    def get(self,request):
        return Response({
            "message ": "Welcome to Candidate. "
        })

def home(request):
    return render(request, 'accounts/home.html')

def register_page(request):
    return render(request,'accounts/register.html')

def login_page(request):
    return render(request,'accounts/login.html')

@ensure_csrf_cookie
def candidate_dashboard_page(request):
    return render(request,'accounts/candidate_dashboard.html')

def recruiter_dashboard_page(request):
    job_form = JobSerializer(context={"request": request})
    return render(request, "accounts/recruiter_dashboard.html", {
        "job_form": job_form,
    })

class CandidateProfileAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = serializer_class = UserProfileSerializer
    permission_classes = [IsAuthenticated, IsCandidate]

    def get_object(self):
        return self.request.user

# Create Change Password API View
class ChangePasswordAPIView(generics.GenericAPIView):

    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        request.user.set_password(
            serializer.validated_data['new_password']
        )
        request.user.save()

        return Response(
            {"message": "Password changed successfully."},
            status=status.HTTP_200_OK
        )