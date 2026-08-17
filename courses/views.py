from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from .models import Course, Category, Lesson, Enrollment, Assignment, Submission
from .forms import CourseForm, LessonForm, AssignmentSubmissionForm, GradeSubmissionForm

def course_list(request):
    """
    Course Catalogue View with dynamic search and filtering (Unit II, III)
    """
    courses = Course.objects.select_related('instructor', 'category').annotate(
        student_count=Count('enrollments')
    )
    categories = Category.objects.all()

    # Search query
    query = request.GET.get('q', '').strip()
    if query:
        courses = courses.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) | 
            Q(category__name__icontains=query)
        )

    # Category filter
    category_slug = request.GET.get('category', '')
    if category_slug:
        courses = courses.filter(category__slug=category_slug)

    # Level filter
    level = request.GET.get('level', '')
    if level:
        courses = courses.filter(level=level)

    context = {
        'courses': courses,
        'categories': categories,
        'selected_category': category_slug,
        'selected_level': level,
        'search_query': query,
    }
    return render(request, 'courses/course_list.html', context)

def course_detail(request, slug):
    """
    Course Detail View (Unit II URL Params, Unit VI Session History)
    """
    course = get_object_or_404(Course.objects.select_related('instructor', 'category'), slug=slug)
    lessons = course.lessons.all()
    assignments = course.assignments.all()

    # Unit VI: Store recently viewed course IDs in Session
    recent_courses = request.session.get('recent_courses', [])
    if course.id in recent_courses:
        recent_courses.remove(course.id)
    recent_courses.insert(0, course.id)
    request.session['recent_courses'] = recent_courses[:4]
    request.session.modified = True

    # Check if student is enrolled
    is_enrolled = False
    enrollment = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(student=request.user, course=course).first()
        is_enrolled = enrollment is not None

    context = {
        'course': course,
        'lessons': lessons,
        'assignments': assignments,
        'is_enrolled': is_enrolled,
        'enrollment': enrollment,
    }
    return render(request, 'courses/course_detail.html', context)

@login_required
def enroll_course(request, course_id):
    """
    Enrollment Handler View (Unit VI @login_required)
    """
    course = get_object_or_404(Course, id=course_id)
    enrollment, created = Enrollment.objects.get_or_create(
        student=request.user,
        course=course
    )
    if created:
        messages.success(request, f"Successfully enrolled in '{course.title}'!")
    else:
        messages.info(request, f"You are already enrolled in '{course.title}'.")
    return redirect('course_detail', slug=course.slug)

@login_required
def course_create(request):
    """
    Course Creation View for Instructors (Unit IV Forms, Unit VI Auth)
    """
    if request.user.profile.role != 'instructor' and not request.user.is_staff:
        messages.error(request, "Only instructors can create new courses.")
        return redirect('course_list')

    if request.method == 'POST':
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            messages.success(request, f"Course '{course.title}' created successfully!")
            return redirect('course_detail', slug=course.slug)
    else:
        form = CourseForm()

    return render(request, 'courses/course_form.html', {'form': form, 'title': 'Create New Course'})

@login_required
def lesson_detail(request, course_slug, lesson_id):
    """
    Lesson Detail View (Unit II URL Mapping)
    """
    course = get_object_or_404(Course, slug=course_slug)
    lesson = get_object_or_404(Lesson, id=lesson_id, course=course)
    lessons = course.lessons.all()

    # Verify enrollment or instructor status
    if not request.user.is_staff and course.instructor != request.user:
        if not Enrollment.objects.filter(student=request.user, course=course).exists():
            messages.warning(request, "Please enroll in this course to view lesson content.")
            return redirect('course_detail', slug=course.slug)

    context = {
        'course': course,
        'lesson': lesson,
        'lessons': lessons,
    }
    return render(request, 'courses/lesson_detail.html', context)

@login_required
def lesson_create(request, course_id):
    """
    Lesson Add View for Course Instructor (Unit IV Forms)
    """
    course = get_object_or_404(Course, id=course_id)
    if course.instructor != request.user and not request.user.is_staff:
        messages.error(request, "You are not authorized to add lessons to this course.")
        return redirect('course_detail', slug=course.slug)

    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            lesson = form.save(commit=False)
            lesson.course = course
            lesson.save()
            messages.success(request, f"Lesson '{lesson.title}' added to {course.title}!")
            return redirect('course_detail', slug=course.slug)
    else:
        # Prepopulate next lesson order
        next_order = course.lessons.count() + 1
        form = LessonForm(initial={'order': next_order})

    return render(request, 'courses/lesson_form.html', {'form': form, 'course': course})

@login_required
def assignment_detail(request, assignment_id):
    """
    Assignment Detail & Submission View (Unit IV Forms, CSRF, PRG)
    """
    assignment = get_object_or_404(Assignment.objects.select_related('course'), id=assignment_id)
    course = assignment.course
    submission = Submission.objects.filter(assignment=assignment, student=request.user).first()

    if request.method == 'POST':
        form = AssignmentSubmissionForm(request.POST, instance=submission)
        if form.is_valid():
            sub = form.save(commit=False)
            sub.assignment = assignment
            sub.student = request.user
            sub.save()
            messages.success(request, "Assignment submitted successfully!")
            return redirect('assignment_detail', assignment_id=assignment.id)
    else:
        form = AssignmentSubmissionForm(instance=submission)

    context = {
        'assignment': assignment,
        'course': course,
        'submission': submission,
        'form': form,
    }
    return render(request, 'courses/assignment_detail.html', context)

@login_required
def instructor_dashboard(request):
    """
    Instructor Submissions & Grading Dashboard (Unit V ORM & Admin management)
    """
    if request.user.profile.role != 'instructor' and not request.user.is_staff:
        messages.error(request, "Instructor dashboard access restricted.")
        return redirect('home')

    instructor_courses = Course.objects.filter(instructor=request.user)
    submissions = Submission.objects.filter(
        assignment__course__instructor=request.user
    ).select_related('student', 'assignment', 'assignment__course').order_by('-submitted_at')

    if request.method == 'POST':
        submission_id = request.POST.get('submission_id')
        sub_to_grade = get_object_or_404(Submission, id=submission_id, assignment__course__instructor=request.user)
        form = GradeSubmissionForm(request.POST, instance=sub_to_grade)
        if form.is_valid():
            form.save()
            messages.success(request, f"Graded submission for {sub_to_grade.student.username}.")
            return redirect('instructor_dashboard')

    context = {
        'courses': instructor_courses,
        'submissions': submissions,
    }
    return render(request, 'courses/instructor_dashboard.html', context)
