from django import forms
from .models import Course, Lesson, Submission, Assignment

class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['title', 'category', 'level', 'price', 'description', 'thumbnail_url']
        widgets = {
            'title': forms.TextInput(attrs={'placeholder': 'e.g. Django Masterclass 2026'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Course overview and outcomes...'}),
            'thumbnail_url': forms.TextInput(attrs={'placeholder': 'https://images.unsplash.com/...'})
        }

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price < 0:
            raise forms.ValidationError("Price cannot be negative.")
        return price

class LessonForm(forms.ModelForm):
    class Meta:
        model = Lesson
        fields = ['title', 'order', 'duration_mins', 'video_url', 'content']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Detailed lesson content...'}),
        }

class AssignmentSubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['content']
        labels = {
            'content': 'Your Submission Code / Explanation'
        }
        widgets = {
            'content': forms.Textarea(attrs={'rows': 6, 'placeholder': 'Paste your solution code or explanation here...'})
        }

    def clean_content(self):
        content = self.cleaned_data.get('content', '').strip()
        if len(content) < 10:
            raise forms.ValidationError("Submission content must be at least 10 characters long.")
        return content

class GradeSubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['grade', 'feedback']
        widgets = {
            'feedback': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Instructor feedback...'}),
        }

    def clean_grade(self):
        grade = self.cleaned_data.get('grade')
        if grade is not None and (grade < 0 or grade > 100):
            raise forms.ValidationError("Grade must be between 0 and 100.")
        return grade
