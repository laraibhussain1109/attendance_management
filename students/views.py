from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from .models import StudentProfile, Course, Attendance
from .forms import StudentProfileForm
from django.utils import timezone


from django.shortcuts import render

def landing_page(request):
    return render(request, 'students/landing_page.html')

from django.shortcuts import render, get_object_or_404
from django.utils import timezone
from dateutil.relativedelta import relativedelta
from django.contrib.auth.decorators import login_required

from .models import StudentProfile, Attendance

@login_required
def dashboard(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    today = timezone.now().date()

    attended_today = Attendance.objects.filter(student=student, date=today, status=True).exists()

    course = student.course
    percent_complete = 0
    course_end_date = None
    remaining_days = None

    if course and student.start_date:
        course_end_date = student.start_date + relativedelta(months=course.duration_months)

        total_days = (course_end_date - student.start_date).days
        if total_days <= 0:
            total_days = 1

        elapsed_days = (today - student.start_date).days
        if elapsed_days < 0:
            elapsed_days = 0
        if elapsed_days > total_days:
            elapsed_days = total_days

        remaining_days = (course_end_date - today).days
        if remaining_days < 0:
            remaining_days = 0

        percent_complete = int(round((elapsed_days / total_days) * 100))

    # Prepare display strings for template (avoid template logic)
    if remaining_days is None:
        remaining_days_display = '—'
    else:
        remaining_days_display = f"{remaining_days} days"

    if course_end_date:
        try:
            course_end_date_display = course_end_date.strftime("%b %-d, %Y")
        except ValueError:
            course_end_date_display = course_end_date.strftime("%b %d, %Y").replace(" 0", " ")
    else:
        course_end_date_display = '—'

    context = {
        'student': student,
        'attended_today': attended_today,
        'remaining_days': remaining_days,
        'remaining_days_display': remaining_days_display,
        'percent_complete': percent_complete,
        'total_days': total_days if course and student.start_date else None,
        'course': course,
        'course_end_date': course_end_date,
        'course_end_date_display': course_end_date_display,
    }
    return render(request, 'students/dashboard.html', context)


# Attendance view
@login_required
def mark_attendance(request):
    student = StudentProfile.objects.get(user=request.user)
    today = timezone.now().date()
    
    # Check if attendance has already been marked for today
    attendance = Attendance.objects.filter(student=student, date=today).first()
    
    if request.method == 'POST' and not attendance:
        Attendance.objects.create(student=student, date=today, status=True)
        return redirect('students:dashboard')
    
    # Pass attendance status to the template
    return render(request, 'students/mark_attendance.html', {'attendance': attendance})

# Profile view for updating profile info
@login_required
def update_profile(request):
    student = StudentProfile.objects.get(user=request.user)
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            return redirect('students:dashboard')
    else:
        form = StudentProfileForm(instance=student)
    return render(request, 'students/update_profile.html', {'form': form})
