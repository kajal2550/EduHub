from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter
def level_badge(level):
    """Unit III Custom DTL Filter: renders level pill badge."""
    badges = {
        'beginner': '<span class="badge badge-success"><i class="fas fa-seedling"></i> Beginner</span>',
        'intermediate': '<span class="badge badge-warning"><i class="fas fa-layer-group"></i> Intermediate</span>',
        'advanced': '<span class="badge badge-danger"><i class="fas fa-rocket"></i> Advanced</span>',
    }
    return mark_safe(badges.get(level.lower(), f'<span class="badge badge-secondary">{level}</span>'))

@register.filter
def format_minutes(mins):
    """Unit III Custom DTL Filter: converts minutes to formatted string."""
    if not mins:
        return "0 mins"
    hours = mins // 60
    remaining = mins % 60
    if hours > 0:
        return f"{hours}h {remaining}m"
    return f"{mins} mins"

@register.filter
def grade_badge(grade):
    """Unit III Custom DTL Filter: formats grade with color coding."""
    if grade is None:
        return mark_safe('<span class="badge badge-secondary">Pending</span>')
    if grade >= 80:
        return mark_safe(f'<span class="badge badge-success">{grade}% - Excellent</span>')
    elif grade >= 60:
        return mark_safe(f'<span class="badge badge-info">{grade}% - Good</span>')
    else:
        return mark_safe(f'<span class="badge badge-warning">{grade}% - Needs Work</span>')
