from django.db import models
import os


# attendance_app/models.py

class Student(models.Model):
    name = models.CharField(max_length=100)
    # The image will be uploaded to MEDIA_ROOT/student_images/
    photo = models.ImageField(upload_to='student_images/')
    # We will store the encoding as a comma-separated string of numbers
    encoding = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Attendance(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.name} - {self.date}"