from django.contrib import admin

# attendance_app/admin.py

from .models import Student, Attendance\

class AttendanceAdmin(admin.ModelAdmin):
    # This tells Django to show the name from the linked student
    list_display = ('student', 'date', 'timestamp') 
    list_filter = ('date', 'student')

admin.site.register(Student)
admin.site.register(Attendance)
