from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('live-feed/', views.live_feed_view, name='live_feed'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('toggle-theme/', views.toggle_theme, name='toggle_theme'),
]
