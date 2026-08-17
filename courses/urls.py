from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.course_list, name='course_list'),
    path('create/', views.course_create, name='course_create'),
    path('instructor/dashboard/', views.instructor_dashboard, name='instructor_dashboard'),
    path('enroll/<int:course_id>/', views.enroll_course, name='enroll_course'),
    path('assignments/<int:assignment_id>/', views.assignment_detail, name='assignment_detail'),
    path('<int:course_id>/lessons/add/', views.lesson_create, name='lesson_create'),
    # URL Mapping with Slugs (Unit II)
    path('<slug:slug>/', views.course_detail, name='course_detail'),
    path('<slug:course_slug>/lesson/<int:lesson_id>/', views.lesson_detail, name='lesson_detail'),
]
