from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from django.utils import timezone
from datetime import timedelta
from courses.models import Category, Course, Lesson, Enrollment, Assignment, Submission

class Command(BaseCommand):
    help = "Seed EduHub database with rich, realistic learning courses and materials."

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING("Seeding EduHub Platform Data..."))

        # 1. Setup Groups
        student_group, _ = Group.objects.get_or_create(name='Students')
        instructor_group, _ = Group.objects.get_or_create(name='Instructors')

        # 2. Superuser / Admin
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@eduhub.com',
                'first_name': 'EduHub',
                'last_name': 'Admin',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            admin_user.profile.role = 'instructor'
            admin_user.profile.bio = 'Chief Academic Director & Lead Instructor'
            admin_user.profile.save()

        # 3. Instructors
        alex, created = User.objects.get_or_create(
            username='instructor_alex',
            defaults={
                'email': 'alex@eduhub.com',
                'first_name': 'Alex',
                'last_name': 'Ranjan',
                'is_staff': True,
            }
        )
        if created:
            alex.set_password('alex1234')
            alex.save()
            alex.groups.add(instructor_group)
            alex.profile.role = 'instructor'
            alex.profile.bio = 'Senior Full-Stack Engineer & Django Specialist with 10+ years industry experience.'
            alex.profile.save()

        sarah, created = User.objects.get_or_create(
            username='instructor_sarah',
            defaults={
                'email': 'sarah@eduhub.com',
                'first_name': 'Sarah',
                'last_name': 'Chen',
                'is_staff': True,
            }
        )
        if created:
            sarah.set_password('sarah1234')
            sarah.save()
            sarah.groups.add(instructor_group)
            sarah.profile.role = 'instructor'
            sarah.profile.bio = 'Data Scientist & Backend Architect. Author of Python Data Systems.'
            sarah.profile.save()

        # 4. Demo Students
        john, created = User.objects.get_or_create(
            username='student_john',
            defaults={
                'email': 'john@eduhub.com',
                'first_name': 'John',
                'last_name': 'Doe',
            }
        )
        if created:
            john.set_password('john1234')
            john.save()
            john.groups.add(student_group)
            john.profile.role = 'student'
            john.profile.bio = 'Aspiring Software Developer passionate about Python web applications.'
            john.profile.save()

        # 5. Skill Categories
        cat_py, _ = Category.objects.get_or_create(
            name='Python & Web Backends',
            defaults={'slug': 'python-backend', 'icon_name': 'code', 'description': 'Master Python web frameworks, Django REST APIs, authentication & backend architecture.'}
        )
        cat_fe, _ = Category.objects.get_or_create(
            name='Frontend & UI/UX Design',
            defaults={'slug': 'frontend-design', 'icon_name': 'laptop-code', 'description': 'Build responsive, elegant user interfaces using HTML5, modern CSS3 & JavaScript.'}
        )
        cat_db, _ = Category.objects.get_or_create(
            name='Database Systems & SQL',
            defaults={'slug': 'databases-sql', 'icon_name': 'database', 'description': 'Design SQL databases, execute ORM queries, indexing & data modeling.'}
        )
        cat_ds, _ = Category.objects.get_or_create(
            name='Data Science & AI',
            defaults={'slug': 'data-science-ai', 'icon_name': 'brain', 'description': 'Explore Python data analysis, machine learning algorithms & automated pipelines.'}
        )

        # 6. Real Courses
        c1, _ = Course.objects.get_or_create(
            title='Complete Django 6 Web Development Masterclass',
            defaults={
                'slug': 'complete-django-web-masterclass',
                'category': cat_py,
                'instructor': alex,
                'level': 'intermediate',
                'price': 49.99,
                'thumbnail_url': 'https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?auto=format&fit=crop&w=800&q=80',
                'description': 'Master production-grade Web Applications with Python & Django. Learn project structure, MVT architecture, ORM queries, CSRF forms, user authentication, sessions, and glassmorphic UI design.'
            }
        )

        c2, _ = Course.objects.get_or_create(
            title='Python Programming: From Basics to Advanced OOP',
            defaults={
                'slug': 'python-programming-basics-to-oop',
                'category': cat_py,
                'instructor': sarah,
                'level': 'beginner',
                'price': 0.00,
                'thumbnail_url': 'https://images.unsplash.com/photo-1515879218367-8466d910aaa4?auto=format&fit=crop&w=800&q=80',
                'description': 'A comprehensive beginner-friendly introduction to Python 3 syntax, data structures, object-oriented programming (OOP), file operations, and package management.'
            }
        )

        c3, _ = Course.objects.get_or_create(
            title='Modern Responsive Web Design & Glassmorphism',
            defaults={
                'slug': 'modern-responsive-web-design-glassmorphism',
                'category': cat_fe,
                'instructor': alex,
                'level': 'beginner',
                'price': 29.99,
                'thumbnail_url': 'https://images.unsplash.com/photo-1507238691740-187a5b1d37b8?auto=format&fit=crop&w=800&q=80',
                'description': 'Craft visually stunning web interfaces with modern CSS custom properties, flexbox grids, dark/light theme switching, and smooth micro-animations.'
            }
        )

        c4, _ = Course.objects.get_or_create(
            title='Database Architecture & Django ORM Deep Dive',
            defaults={
                'slug': 'database-architecture-django-orm-deep-dive',
                'category': cat_db,
                'instructor': sarah,
                'level': 'advanced',
                'price': 39.99,
                'thumbnail_url': 'https://images.unsplash.com/photo-1544383835-bda2bc66a55d?auto=format&fit=crop&w=800&q=80',
                'description': 'Learn relational database modeling, foreign keys, Django migrations, custom queryset managers, indexing, and SQL optimization.'
            }
        )

        # 7. Lessons for Course 1 (Django Masterclass)
        c1_lessons = [
            ("Introduction to Django Architecture & Environment Setup", 1, 20, """Welcome to the Django Masterclass! In this lesson, we cover:
1. Setting up Python virtual environments (`python -m venv venv`).
2. Installing Django and verifying package dependencies.
3. Understanding the MVT (Model-View-Template) architectural pattern.
4. Using `django-admin startproject` and `python manage.py startapp` to organize your project."""),
            ("URL Routing, Function Views & Response Handling", 2, 25, """In this lesson, we explore Django view logic:
- Creating function-based views (FBVs) in `views.py`.
- Mapping URLs with dynamic path converters `<int:id>` and `<slug:slug>`.
- Returning `HttpResponse`, `render()` templates, and handling HTTP GET/POST methods.
- Writing custom 404, 500, and 403 error handler views."""),
            ("Mastering Django Template Language (DTL) & Inheritance", 3, 30, """Learn how to create dynamic HTML pages using DTL:
- Setting up master template inheritance with `base.html` and `{% block content %}`.
- Working with DTL variables, conditionals (`{% if %}`), and loops (`{% for %}`).
- Writing custom template tags and filters for custom badges and formatted dates."""),
            ("Building CSRF-Protected Forms & Data Validation", 4, 35, """Master user input handling in Django:
- Creating Django `Forms` and `ModelForms`.
- Securing forms with Cross-Site Request Forgery (`{% csrf_token %}`).
- Implementing field validation rules (`clean_email()`, `clean_price()`).
- Utilizing the POST-Redirect-GET (PRG) pattern to prevent duplicate submissions."""),
            ("Database Models, Foreign Keys & Migration Systems", 5, 40, """Design relational database tables using Django ORM:
- Defining models with `CharField`, `DateTimeField`, `ForeignKey`, and `OneToOneField`.
- Running `makemigrations` and `migrate` commands to manage database schema updates.
- Exploring model data using `python manage.py shell`.
- Customizing the Django Admin interface with `ModelAdmin` classes, inline views, and search filters."""),
            ("Cookies, Sessions & View Authentication Security", 6, 30, """Secure your web application and manage persistent user state:
- Handling HTTP cookies (`response.set_cookie()`) for user preferences like Dark Mode.
- Storing session data (`request.session['recent_courses']`) across requests.
- Integrating user registration, login, and logout auth flows.
- Protecting sensitive views using `@login_required` decorators and role permissions.""")
        ]

        for title, order, dur, content in c1_lessons:
            Lesson.objects.get_or_create(
                course=c1,
                order=order,
                defaults={
                    'title': title,
                    'duration_mins': dur,
                    'content': content,
                    'video_url': 'https://www.youtube.com/embed/F5mRW0jo-U4'
                }
            )

        # 8. Lessons for Course 2 (Python Basics)
        c2_lessons = [
            ("Python Setup, Variables & Control Flow", 1, 15, "Getting started with Python 3, variable declarations, loops, and conditional statements."),
            ("Functions, Lambdas & Modular Code", 2, 20, "Writing reusable functions, argument passing, return values, and module imports."),
            ("Object-Oriented Programming (OOP) in Python", 3, 25, "Defining classes, constructors `__init__`, inheritance, encapsulation, and magic methods.")
        ]

        for title, order, dur, content in c2_lessons:
            Lesson.objects.get_or_create(
                course=c2,
                order=order,
                defaults={
                    'title': title,
                    'duration_mins': dur,
                    'content': content,
                }
            )

        # 9. Enrollments
        Enrollment.objects.get_or_create(
            student=john,
            course=c1,
            defaults={'progress_percent': 70, 'is_completed': False}
        )
        Enrollment.objects.get_or_create(
            student=john,
            course=c2,
            defaults={'progress_percent': 100, 'is_completed': True}
        )

        # 10. Assignments & Submissions
        assign1, _ = Assignment.objects.get_or_create(
            course=c1,
            title='Assignment 1: Build a CSRF-Protected Contact Form',
            defaults={
                'description': 'Construct a Django ModelForm for feedback submission. Include CSRF protection token, email validation, and a POST-Redirect-GET flow.',
                'max_points': 100,
                'due_date': timezone.now() + timedelta(days=7)
            }
        )

        Submission.objects.get_or_create(
            assignment=assign1,
            student=john,
            defaults={
                'content': '''# Student Code Submission:
from django import forms
from .models import Contact

class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'email', 'message']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if not email.endswith('@eduhub.com'):
            raise forms.ValidationError("Please use an EduHub email.")
        return email
''',
                'grade': 98,
                'feedback': 'Outstanding submission! Perfect implementation of ModelForm validation and CSRF flow.'
            }
        )

        self.stdout.write(self.style.SUCCESS("EduHub database re-seeded successfully!"))
