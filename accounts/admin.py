from django.contrib import admin
from .models import UserProfile

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'joined_date')
    list_filter = ('role', 'joined_date')
    search_fields = ('user__username', 'user__email', 'user__first_name', 'user__last_name')
