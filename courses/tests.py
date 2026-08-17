from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from courses.models import Category, Course, Lesson, Enrollment

class CourseUnitTests(TestCase):
    """
    Unit Tests for Courses App (Unit III Testing in Django)
    """

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='testuser', password='password123')
        self.user.profile.role = 'instructor'
        self.user.profile.save()

        self.category = Category.objects.create(name='Computer Science', slug='cs')
        self.course = Course.objects.create(
            title='Django 101',
            slug='django-101',
            description='Intro to Django framework',
            category=self.category,
            instructor=self.user,
            price=19.99
        )
        self.lesson = Lesson.objects.create(
            course=self.course,
            title='First Lesson',
            order=1,
            content='Lesson content goes here'
        )

    def test_course_str_representation(self):
        """Test model string representation."""
        self.assertEqual(str(self.course), 'Django 101')
        self.assertEqual(str(self.category), 'Computer Science')

    def test_course_list_view_status(self):
        """Test catalogue view HTTP 200 response (Unit II & III)."""
        response = self.client.get(reverse('course_list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Django 101')

    def test_course_detail_view_status(self):
        """Test course detail view HTTP 200 response."""
        response = self.client.get(reverse('course_detail', kwargs={'slug': 'django-101'}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'First Lesson')

    def test_session_recent_courses(self):
        """Test session tracking of visited courses (Unit VI Sessions)."""
        response = self.client.get(reverse('course_detail', kwargs={'slug': 'django-101'}))
        self.assertEqual(response.status_code, 200)
        self.assertIn('recent_courses', self.client.session)
        self.assertIn(self.course.id, self.client.session['recent_courses'])

    def test_enrollment_creation(self):
        """Test user enrollment in a course."""
        self.client.login(username='testuser', password='password123')
        response = self.client.get(reverse('enroll_course', kwargs={'course_id': self.course.id}))
        self.assertRedirects(response, reverse('course_detail', kwargs={'slug': 'django-101'}))
        self.assertTrue(Enrollment.objects.filter(student=self.user, course=self.course).exists())
