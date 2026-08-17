from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from accounts.models import EmailOTP
from core.services import get_live_dev_articles, get_live_github_repos

class AccountRegistrationLoginTests(TestCase):
    """
    Unit Tests for Account Registration, Email OTP Verification & Login Lifecycle
    """

    def setUp(self):
        self.client = Client()

    def test_signup_triggers_otp_and_inactive_user(self):
        """Test registration creates inactive user pending OTP email verification."""
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'first_name': 'New',
            'last_name': 'User',
            'email': 'newuser@eduhub.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
            'role': 'student'
        })
        self.assertRedirects(response, reverse('verify_otp'))
        user = User.objects.get(username='newuser')
        self.assertFalse(user.is_active)  # Pending OTP verification
        self.assertTrue(EmailOTP.objects.filter(user=user, purpose='register').exists())

    def test_otp_verification_activates_user_and_logs_in(self):
        """Test submitting correct 6-digit OTP activates user and logs in."""
        user = User.objects.create_user(username='pendinguser', email='pending@eduhub.com', password='password123')
        user.is_active = False
        user.save()

        otp = EmailOTP.generate_otp(user, purpose='register')

        session = self.client.session
        session['pending_otp_user_id'] = user.id
        session['pending_otp_purpose'] = 'register'
        session.save()

        response = self.client.post(reverse('verify_otp'), {
            'otp_code': otp.otp_code
        })
        self.assertRedirects(response, reverse('profile'))
        user.refresh_from_db()
        self.assertTrue(user.is_active)

    def test_login_unregistered_email_shows_error(self):
        """Test trying to log in with an unregistered email shows error prompting signup."""
        response = self.client.post(reverse('login'), {
            'username': 'nonexistent@eduhub.com',
            'password': 'password123'
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No account found')

    def test_live_rest_api_services(self):
        """Test live REST API integration functions."""
        articles = get_live_dev_articles(tag='python', limit=2)
        repos = get_live_github_repos(topic='django', limit=2)
        self.assertIsInstance(articles, list)
        self.assertIsInstance(repos, list)
