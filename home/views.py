from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import Http404, JsonResponse
from django.contrib.auth.decorators import login_required
from pathlib import Path
from .models import Course, Enrollment

TEMPLATE_DIR = Path(__file__).resolve().parent / 'templates'
STATIC_TEMPLATE_FILES = {path.name for path in TEMPLATE_DIR.glob('*.html')}

def _seed_courses():
    """
    Seeds initial course data matching your exact database fields.
    """
    if Course.objects.exists():
        return

    Course.objects.bulk_create([
        Course(
            title='Full Stack Web Development',
            students=15230,
            rating='4.9',
            price=0,
            category='Web, Beginner',
            learns='HTML & CSS\nJavaScript\nReact Basics\nDjango Basics',
            popular=True,
        ),
        Course(
            title='Python Bootcamp',
            students=12500,
            rating='4.8',
            price=4900,
            category='Python, Beginner',
            learns='Python Basics\nObject Oriented Programming\nFile Handling\nData Analysis',
            popular=True,
        ),
    ])

def home(request):
    _seed_courses()
    featured_courses = Course.objects.filter(popular=True).order_by('-students')[:8]
    return render(request, 'HoMe.html', {'featured_courses': featured_courses})

def course_list(request):
    _seed_courses()
    courses = Course.objects.all().order_by('-popular', '-students', 'title')
    popular_courses = courses.filter(popular=True)[:6]
    return render(request, 'index.html', {'courses': courses, 'popular_courses': popular_courses})

def course_detail(request, pk):
    if isinstance(pk, int) or str(pk).isdigit():
        course = get_object_or_404(Course, pk=int(pk))
    else:
        course = get_object_or_404(Course, title__iexact=str(pk).replace('-', ' '))
    return render(request, 'course_detail.html', {'course': course})

@login_required(login_url='/admin/login/')
def enroll_course(request, slug):
    if str(slug).isdigit():
        course = get_object_or_404(Course, pk=int(slug))
    else:
        course = get_object_or_404(Course, title__iexact=str(slug).replace('-', ' '))

    if request.method == 'POST':
        enrollment, created = Enrollment.objects.get_or_create(
            student=request.user,
            course=course
        )
        if created:
            course.students += 1
            course.save(update_fields=['students'])
            messages.success(request, f'You have successfully enrolled in {course.title}!')
        else:
            messages.info(request, f'You are already enrolled in this course.')
            
        return redirect('my_courses')
        
    return redirect('course_list')

@login_required(login_url='/admin/login/')
def my_courses(request):
    enrollments = Enrollment.objects.filter(student=request.user)
    return render(request, 'my_courses.html', {'enrollments': enrollments})

def page_detail(request, slug):
    template_name = f"{slug}.html"
    if template_name not in STATIC_TEMPLATE_FILES:
        return render(request, 'page_detail.html', {'slug': slug})
    return render(request, template_name)

def page_template(request, page_name):
    if page_name not in STATIC_TEMPLATE_FILES:
        raise Http404('Page not found')
    return render(request, page_name)


# --- API PLACEHOLDERS TO PREVENT URL ROUTE CRASHES ---
# Since Module, Quiz, and Assignment are handled via your template details or 
# custom fields now, these return clean JSON structures so your frontend doesn't break.

def get_modules(request):
    """Safely handles the /api/modules/ endpoint call"""
    return JsonResponse([], safe=False)

def get_quizzes(request):
    """Safely handles the /api/quizzes/ endpoint call"""
    return JsonResponse([], safe=False)

def get_assignments(request):
    """Safely handles the /api/assignments/ endpoint call"""
    return JsonResponse([], safe=False)