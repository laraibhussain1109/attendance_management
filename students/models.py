from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Model for Courses
class Course(models.Model):
    name = models.CharField(max_length=100)
    details = models.TextField()
    package = models.DecimalField(max_digits=10, decimal_places=2)
    duration_months = models.IntegerField()

    def __str__(self):
        return self.name

# Model for Students
# students/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from dateutil.relativedelta import relativedelta

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    contact = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    course = models.ForeignKey('Course', on_delete=models.SET_NULL, null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)

    def remaining_time(self):
        if not self.course or not self.start_date:
            return None
        today = timezone.now().date()
        course_end = self.start_date + relativedelta(months=self.course.duration_months)
        days_left = (course_end - today).days
        return max(days_left, 0)

    def __str__(self):
        return self.user.username


# Model for Attendance
# students/models.py
from django.db import models
from django.utils import timezone

class Attendance(models.Model):
    student = models.ForeignKey('StudentProfile', on_delete=models.CASCADE)
    # allow admin to set date; default to today for convenience
    date = models.DateField(default=timezone.now)
    status = models.BooleanField(default=True)  # True = present, False = absent / custom

    class Meta:
        unique_together = ('student', 'date')  # optional: prevent duplicate records

    def __str__(self):
        return f'{self.student.user.username} - {self.date} - {"Present" if self.status else "Absent"}'
