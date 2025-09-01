# students/admin.py
from django.contrib import admin
from django.http import HttpResponse
import csv
from django.utils.encoding import smart_str
from django.utils import timezone

from .models import StudentProfile, Course, Attendance

# Customize admin site appearance
admin.site.site_header = "Laraib's Institute Management Admin"
admin.site.site_title = "Laraib's Institute Management Admin Portal"

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('student', 'date', 'status', 'course_name', 'student_contact')
    list_filter = ('date', 'status', 'student__course__name')
    search_fields = ('student__user__username', 'student__user__first_name', 'student__user__last_name', 'student__contact')
    date_hierarchy = 'date'
    actions = ['export_as_csv']

    def course_name(self, obj):
        return obj.student.course.name if obj.student and obj.student.course else ''
    course_name.short_description = 'Course'

    def student_contact(self, obj):
        return obj.student.contact if obj.student else ''
    student_contact.short_description = 'Contact'

    def export_as_csv(self, request, queryset):
        """
        Export the given queryset to CSV. Admin can filter/query and then run this action.
        """
        ts = timezone.localtime().strftime("%Y%m%d-%H%M%S")
        filename = f"attendance_report_{ts}.csv"

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'

        writer = csv.writer(response)
        # header
        writer.writerow([
            'username', 'first_name', 'last_name', 'email',
            'student_id', 'course', 'date', 'status', 'contact', 'address'
        ])

        # write rows
        for att in queryset.select_related('student__user', 'student__course'):
            user = att.student.user
            course = att.student.course.name if att.student.course else ''
            writer.writerow([
                smart_str(user.username),
                smart_str(user.first_name),
                smart_str(user.last_name),
                smart_str(user.email),
                smart_str(user.username),
                smart_str(course),
                att.date.isoformat(),
                'Present' if att.status else 'Absent',
                smart_str(att.student.contact if att.student else ''),
                smart_str(att.student.address if att.student else ''),
            ])

        return response

    export_as_csv.short_description = "Export selected attendance as CSV"


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'contact', 'course', 'start_date')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'contact')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'duration_months', 'package')
    search_fields = ('name',)
