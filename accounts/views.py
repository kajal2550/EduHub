from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from .models import UserProfile, EmailOTP
from .forms import UserRegistrationForm, UserProfileForm, OTPVerificationForm, ForgotPasswordForm, ResetPasswordForm
from courses.models import Enrollment, Course

def send_otp_via_email(user, otp_code, purpose='login'):
    """Sends OTP code to user's email address via Django send_mail."""
    subject = f"EduHub Verification Code: {otp_code}"
    message = f"""Hello {user.first_name or user.username},

Your One-Time Password (OTP) for EduHub {purpose.title()} is:

   >>>  {otp_code}  <<<

Enter this 6-digit code on the website to verify your account.
This OTP is valid for 5 minutes.

Best regards,
The EduHub Security Team
"""
    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=False,
    )

def register_view(request):
    """
    Step 1: Account Registration / Signup View
    New users register their account details & verify email via OTP.
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False  # Inactive until OTP email verification
            user.save()

            role = form.cleaned_data.get('role', 'student')
            profile = user.profile
            profile.role = role
            profile.save()

            group_name = 'Instructors' if role == 'instructor' else 'Students'
            group, _ = Group.objects.get_or_create(name=group_name)
            user.groups.add(group)

            # Generate OTP & Dispatch Email
            otp_instance = EmailOTP.generate_otp(user, purpose='register')
            try:
                send_otp_via_email(user, otp_instance.otp_code, purpose='Registration')
            except Exception:
                pass

            request.session['pending_otp_user_id'] = user.id
            request.session['pending_otp_purpose'] = 'register'
            request.session['pending_otp_email'] = user.email

            messages.info(request, f"Registration initiated! A 6-digit OTP code has been sent to {user.email}.")
            return redirect('verify_otp')
        else:
            messages.error(request, "Please correct the registration errors below.")
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    """
    Step 2: Login View for Existing Registered Accounts
    Verifies credentials & dispatches 2-Factor Email OTP code.
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        username_or_email = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        # Check if user exists by username or email
        existing_user = User.objects.filter(username=username_or_email).first() or \
                        User.objects.filter(email=username_or_email).first()

        if not existing_user:
            messages.error(request, "No account found with this username/email. Please Sign Up first!")
            return render(request, 'accounts/login.html', {
                'form': AuthenticationForm(),
                'show_signup_prompt': True
            })

        # Authenticate credentials
        user = authenticate(request, username=existing_user.username, password=password)
        if user is not None:
            # Generate OTP & Dispatch Email
            otp_instance = EmailOTP.generate_otp(user, purpose='login')
            try:
                send_otp_via_email(user, otp_instance.otp_code, purpose='Login')
            except Exception:
                pass

            request.session['pending_otp_user_id'] = user.id
            request.session['pending_otp_purpose'] = 'login'
            request.session['pending_otp_email'] = user.email
            request.session['next_url'] = request.GET.get('next', 'profile')

            messages.info(request, f"Credentials accepted! Enter the 6-digit OTP sent to {user.email}.")
            return redirect('verify_otp')
        else:
            messages.error(request, "Incorrect password. Please try again.")
    else:
        form = AuthenticationForm()

    return render(request, 'accounts/login.html', {'form': form})

def verify_otp_view(request):
    """
    OTP Verification Processing View for Registration & Login
    """
    user_id = request.session.get('pending_otp_user_id')
    purpose = request.session.get('pending_otp_purpose', 'login')
    email = request.session.get('pending_otp_email', '')

    if not user_id:
        messages.warning(request, "No pending verification session found. Please login or register.")
        return redirect('login')

    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            submitted_otp = form.cleaned_data.get('otp_code')
            latest_otp = EmailOTP.objects.filter(user=user, is_verified=False).order_by('-created_at').first()

            if latest_otp and latest_otp.otp_code == submitted_otp and latest_otp.is_valid():
                latest_otp.is_verified = True
                latest_otp.save()

                # Activate user account
                if not user.is_active:
                    user.is_active = True
                    user.save()

                if purpose == 'forgot_password':
                    request.session['password_reset_allowed_user_id'] = user.id
                    for key in ['pending_otp_user_id', 'pending_otp_purpose', 'pending_otp_email', 'next_url']:
                        if key in request.session:
                            del request.session[key]
                    messages.success(request, "OTP Verified! You can now reset your password.")
                    return redirect('reset_password')

                # Log user in
                login(request, user)

                next_url = request.session.get('next_url', 'profile')
                for key in ['pending_otp_user_id', 'pending_otp_purpose', 'pending_otp_email', 'next_url']:
                    if key in request.session:
                        del request.session[key]

                messages.success(request, f"Account Verified Successfully! Welcome to EduHub, {user.first_name or user.username}.")
                return redirect(next_url)
            else:
                messages.error(request, "Invalid or expired OTP code. Please check your email or resend code.")
    else:
        form = OTPVerificationForm()

    context = {
        'form': form,
        'email': email or user.email,
        'purpose': purpose,
        'display_otp': request.session.get('latest_generated_otp', ''),
    }
    return render(request, 'accounts/verify_otp.html', context)


def resend_otp_view(request):
    """Resends fresh OTP to user's email."""
    user_id = request.session.get('pending_otp_user_id')
    if not user_id:
        return redirect('login')

    user = get_object_or_404(User, id=user_id)
    purpose = request.session.get('pending_otp_purpose', 'login')

    otp_instance = EmailOTP.generate_otp(user, purpose=purpose)
    try:
        send_otp_via_email(user, otp_instance.otp_code, purpose=purpose)
    except Exception:
        pass

    messages.success(request, f"A new 6-digit OTP code has been dispatched to {user.email}.")
    return redirect('verify_otp')

@login_required
def logout_view(request):
    """Logout Handler View"""
    logout(request)
    messages.info(request, "You have logged out of EduHub.")
    return redirect('home')

@login_required
def profile_view(request):
    """User Profile View"""
    user = request.user
    profile = user.profile

    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            user.first_name = form.cleaned_data.get('first_name', user.first_name)
            user.last_name = form.cleaned_data.get('last_name', user.last_name)
            user.email = form.cleaned_data.get('email', user.email)
            user.save()
            messages.success(request, "Profile details updated successfully!")
            return redirect('profile')
        else:
            print("Form Errors:", form.errors)
    else:
        form = UserProfileForm(instance=profile)

    enrollments = Enrollment.objects.filter(student=user).select_related('course') if profile.role == 'student' else []
    created_courses = Course.objects.filter(instructor=user) if profile.role == 'instructor' else []

    context = {
        'profile': profile,
        'form': form,
        'enrollments': enrollments,
        'created_courses': created_courses,
    }
    return render(request, 'accounts/profile.html', context)


def forgot_password_view(request):
    """
    Password Reset OTP Generation View
    """
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            user = User.objects.filter(email=email).first()
            if user:
                otp_instance = EmailOTP.generate_otp(user, purpose='forgot_password')
                try:
                    send_otp_via_email(user, otp_instance.otp_code, purpose='Password Reset')
                except Exception:
                    pass
                
                request.session['pending_otp_user_id'] = user.id
                request.session['pending_otp_purpose'] = 'forgot_password'
                request.session['pending_otp_email'] = user.email
                
                messages.info(request, f"Password reset verification code sent to {email}.")
                return redirect('verify_otp')
    else:
        form = ForgotPasswordForm()

    return render(request, 'accounts/forgot_password.html', {'form': form})


def reset_password_view(request):
    """
    Actual Password Reset Submission View (after OTP verified)
    """
    if request.user.is_authenticated:
        return redirect('home')

    user_id = request.session.get('password_reset_allowed_user_id')
    if not user_id:
        messages.error(request, "Session expired or unauthorized password reset request. Please request OTP again.")
        return redirect('forgot_password')

    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        form = ResetPasswordForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data.get('password')
            user.set_password(password)
            user.save()
            
            # Clear authorization from session
            if 'password_reset_allowed_user_id' in request.session:
                del request.session['password_reset_allowed_user_id']
                
            messages.success(request, "Password has been reset successfully! You can now log in.")
            return redirect('login')
    else:
        form = ResetPasswordForm()

    return render(request, 'accounts/reset_password.html', {'form': form, 'user': user})
