from django.contrib import admin
from .models import Category, Course, Lesson, Enrollment, Assignment, Submission

class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 1
    fields = ('order', 'title', 'duration_mins', 'video_url', 'content')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon_name')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'category', 'instructor', 'level', 'price', 'created_at')
    list_filter = ('category', 'level', 'created_at')
    search_fields = ('title', 'description', 'instructor__username')
    prepopulated_fields = {'slug': ('title',)}
    inlines = [LessonInline]
    actions = ['mark_as_free']

    @admin.action(description="Mark selected courses as Free ($0.00)")
    def mark_as_free(self, request, queryset):
        queryset.update(price=0.00)
        self.message_user(request, "Selected courses updated to Free.")

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'order', 'duration_mins')
    list_filter = ('course',)
    search_fields = ('title', 'content')

@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'enrolled_at', 'progress_percent', 'is_completed')
    list_filter = ('is_completed', 'enrolled_at', 'course')
    search_fields = ('student__username', 'course__title')
    actions = ['mark_completed']

    @admin.action(description="Mark selected enrollments as 100% Completed")
    def mark_completed(self, request, queryset):
        queryset.update(is_completed=True, progress_percent=100)
        self.message_user(request, "Enrollments marked as completed.")

@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('title', 'course', 'max_points', 'due_date')
    list_filter = ('course', 'due_date')
    search_fields = ('title', 'description')

@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('student', 'assignment', 'submitted_at', 'grade')
    list_filter = ('assignment__course', 'submitted_at')
    search_fields = ('student__username', 'assignment__title', 'content')
