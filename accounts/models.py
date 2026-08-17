import random
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

class UserProfile(models.Model):
    ROLE_CHOICES = (
        ('student', 'Student'),
        ('instructor', 'Instructor'),
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    phone_number = models.CharField(max_length=15, blank=True, default='', help_text="Mobile Phone Number e.g. +919876543210")
    bio = models.TextField(blank=True, default='')
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    
    # Personal Details
    dob = models.DateField(blank=True, null=True, help_text="Date of Birth")
    father_name = models.CharField(max_length=100, blank=True, default='', help_text="Father's Name")
    mother_name = models.CharField(max_length=100, blank=True, default='', help_text="Mother's Name")
    address = models.TextField(blank=True, default='', help_text="Permanent Address")
    
    # Schooling Qualifications
    school_name = models.CharField(max_length=200, blank=True, default='', help_text="School Name (10th/12th)")
    marks_10 = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text="10th Marks (%)")
    marks_12 = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text="12th Marks (%)")
    
    # Graduation / Higher Ed Details
    college_name = models.CharField(max_length=200, blank=True, default='', help_text="College/University Name")
    domain_of_graduation = models.CharField(max_length=100, blank=True, default='', help_text="Domain of Graduation e.g. B.Tech, BCA")
    department = models.CharField(max_length=100, blank=True, default='', help_text="Department e.g. CSE, IT")
    specialization = models.CharField(max_length=100, blank=True, default='', help_text="Specialization e.g. Web Dev, AI")
    current_class = models.CharField(max_length=100, blank=True, default='', help_text="Current Class / Semester e.g. 3rd Year, 6th Sem")
    
    joined_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

class EmailOTP(models.Model):
    PURPOSE_CHOICES = (
        ('login', 'Login Verification'),
        ('register', 'Account Registration'),
        ('forgot_password', 'Password Reset Verification'),
    )
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='otp_codes')
    otp_code = models.CharField(max_length=6)
    purpose = models.CharField(max_length=20, choices=PURPOSE_CHOICES, default='login')
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    @classmethod
    def generate_otp(cls, user, purpose='login'):
        """Generates a random 6-digit OTP for the specified user."""
        cls.objects.filter(user=user, purpose=purpose, is_verified=False).update(is_verified=True)
        code = f"{random.randint(100000, 999999)}"
        otp_instance = cls.objects.create(user=user, otp_code=code, purpose=purpose)
        return otp_instance

    def is_valid(self):
        """OTP is valid if created within 5 minutes and not yet verified."""
        now = timezone.now()
        is_fresh = (now - self.created_at) < timedelta(minutes=5)
        return is_fresh and not self.is_verified

    def __str__(self):
        return f"OTP {self.otp_code} for {self.user.username} ({self.purpose})"
