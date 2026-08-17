from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib import messages
from django.db.models import Count
from .models import ContactMessage
from .services import get_live_dev_articles, get_live_github_repos
from courses.models import Course, Category

def global_context_processor(request):
    """Context processor available across all templates."""
    theme = request.COOKIES.get('eduhub_theme', 'dark')
    recent_course_ids = request.session.get('recent_courses', [])
    recent_courses = []
    if recent_course_ids:
        recent_courses = list(Course.objects.filter(id__in=recent_course_ids)[:4])
    
    return {
        'current_theme': theme,
        'recent_viewed_courses': recent_courses,
        'course_count': Course.objects.count(),
        'category_count': Category.objects.count(),
    }

def home(request):
    """
    EduHub Homepage View with Featured Courses & Live REST API Highlights.
    """
    featured_courses = Course.objects.select_related('instructor', 'category').annotate(
        student_count=Count('enrollments')
    ).order_by('-created_at')[:6]

    categories = Category.objects.annotate(course_count=Count('courses'))

    # Fetch live articles from REST API (Dev.to)
    live_articles = get_live_dev_articles(tag='django', limit=3)
    live_repos = get_live_github_repos(topic='django', limit=3)

    session_visits = request.session.get('page_visits', 0) + 1
    request.session['page_visits'] = session_visits

    context = {
        'featured_courses': featured_courses,
        'categories': categories,
        'live_articles': live_articles,
        'live_repos': live_repos,
        'session_visits': session_visits,
    }
    return render(request, 'core/home.html', context)

def live_feed_view(request):
    """
    Real-Time Developer Feed fetching live data from Dev.to & GitHub REST APIs.
    """
    selected_tag = request.GET.get('tag', 'python')
    articles = get_live_dev_articles(tag=selected_tag, limit=9)
    repos = get_live_github_repos(topic=selected_tag, limit=6)

    context = {
        'articles': articles,
        'repos': repos,
        'selected_tag': selected_tag,
    }
    return render(request, 'core/live_feed.html', context)

def about_view(request):
    """About EduHub Platform View."""
    return render(request, 'core/about.html')

def contact_view(request):
    """Contact & Support View."""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()

        if name and email and subject and message:
            ContactMessage.objects.create(
                name=name, email=email, subject=subject, message=message
            )
            messages.success(request, "Thank you! Your message has been received.")
            return redirect('contact')
        else:
            messages.error(request, "Please fill in all required fields.")

    return render(request, 'core/contact.html')

def toggle_theme(request):
    """Toggle theme cookie (Dark/Light)."""
    current_theme = request.COOKIES.get('eduhub_theme', 'dark')
    new_theme = 'light' if current_theme == 'dark' else 'dark'
    
    redirect_url = request.META.get('HTTP_REFERER', '/')
    response = redirect(redirect_url)
    response.set_cookie('eduhub_theme', new_theme, max_age=30*86400)
    return response

# Custom Error Handlers
def custom_404_view(request, exception=None):
    return render(request, '404.html', status=404)

def custom_500_view(request):
    return render(request, '500.html', status=500)

def custom_403_view(request, exception=None):
    return render(request, '403.html', status=403)
