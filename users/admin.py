from django.contrib import admin
from .models import User, Student, Notification, Badge, StudentBadge

@admin.register(User)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'role', 'is_active')
    list_filter = ('role',)
    search_fields = ('nom',)
    ordering = ('nom',)

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('id', 'niveau', 'pointsTotal')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'message', 'lu', 'date')

@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'conditionPoints')

@admin.register(StudentBadge)
class StudentBadgeAdmin(admin.ModelAdmin):
    list_display = ('id', 'student', 'badge', 'dateObtention')