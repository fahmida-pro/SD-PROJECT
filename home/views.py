from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import Http404, JsonResponse
from django.contrib.auth.models import User
from pathlib import Path
from .models import SitePage, Course, Enrollment, Module, Quiz, Assignment

TEMPLATE_DIR = Path(__file__).resolve().parent / 'templates'
STATIC_TEMPLATE_FILES = {path.name for path in TEMPLATE_DIR.glob('*.html')}


def _seed_courses():
    """
    Seeds initial course data linked directly to the main admin superuser account.
    This guarantees your platform has initial content to show students.
    """
    if Course.objects.exists():
        return

    # Look for the master superuser account to assign as the instructor
    default_admin = User.objects.filter(is_superuser=True).first()
    if not default_admin:
        # Fallback automated generation if superuser hasn't been run yet
        default_admin = User.objects.create_superuser(
            username='admin', 
            email='admin@skillorbit.com', 
            password='adminpassword'
        )

    Course.objects.bulk_create([
        Course(
            title='Full Stack Web Development',
            slug='full-stack-web-development',
            key='FSWD-101',
            instructor=default_admin,
            short_description='Build modern web apps with HTML, CSS, JavaScript and Django.',
            description='Learn how to create responsive applications, REST APIs, and full stack web experiences.',
            price='Free',
            category='Web, Beginner',
            rating=4.9,
            students_count=15230,
            popular=True,
            image='🌐',
            features='HTML & CSS,JavaScript,React Basics,Node & Express',
        ),
        Course(
            title='Python Bootcamp',
            slug='python-bootcamp',
            key='PY-201',
            instructor=default_admin,
            short_description='Master Python from fundamentals to real projects.',
            description='A practical Python course with exercises, object oriented programming, and project builds.',
            price='BDT4900',
            category='Python, Beginner',
            rating=4.8,
            students_count=12500,
            popular=True,
            image='🐍',
            features='Python Basics,OOP,Projects,Data Handling',
        ),
        Course(
            title='AI & Machine Learning',
            slug='ai-machine-learning',
            key='AI-301',
            instructor=default_admin,
            short_description='Learn neural networks, TensorFlow and real AI workflows.',
            description='Build intelligent systems and deploy machine learning models with real datasets.',
            price='BDT3900',
            category='AI, Advanced',
            rating=4.9,
            students_count=10200,
            popular=True,
            image='🤖',
            features='Neural Networks,TensorFlow,Model Deployment,Projects',
        ),
    ])


def home(request):
    _seed_courses()
    featured_courses = Course.objects.filter(popular=True).order_by('-students_count')[:8]
    return render(request, 'HoMe.html', {'featured_courses': featured_courses})


def course_list(request):
    _seed_courses()
    courses = Course.objects.all().order_by('-popular', '-students_count', 'title')
    popular_courses = courses.filter(popular=True)[:6]
    
    student_email = request.session.get('student_email')
    has_purchased = False
    if student_email:
        has_purchased = Enrollment.objects.filter(student_email=student_email).exists()
        
    return render(
        request, 
        'index.html', 
        {
            'courses': courses, 
            'popular_courses': popular_courses, 
            'has_purchased': has_purchased
        }
    )


def course_detail(request, slug):
    course = get_object_or_404(Course, slug=slug)
    enrolled_email = request.session.get('student_email')
    enrolled = False
    if enrolled_email:
        enrolled = Enrollment.objects.filter(course=course, student_email=enrolled_email).exists()
    return render(request, 'course_detail.html', {'course': course, 'enrolled': enrolled})


def enroll_course(request, slug):
    course = get_object_or_404(Course, slug=slug)
    if request.method == 'POST':
        student_name = request.POST.get('name', '').strip()
        student_email = request.POST.get('email', '').strip()
        if not student_name or not student_email:
            messages.error(request, 'Please enter your name and email to enroll.')
            return redirect('course_detail', slug=course.slug)

        enrollment, created = Enrollment.objects.get_or_create(
            course=course,
            student_email=student_email,
            defaults={'student_name': student_name},
        )
        if created:
            course.students_count += 1
            course.save()
            messages.success(request, f'You are now enrolled in {course.title}!')
        else:
            if enrollment.student_name != student_name:
                enrollment.student_name = student_name
                enrollment.save(update_fields=['student_name'])
            messages.info(request, f'You are already enrolled in {course.title}.')

        request.session['student_email'] = student_email
        request.session['student_name'] = student_name
        return redirect('my_courses')

    return redirect('course_detail', slug=course.slug)


def my_courses(request):
    student_email = request.session.get('student_email')
    student_name = request.session.get('student_name')
    enrollments = Enrollment.objects.filter(student_email=student_email) if student_email else []
    return render(
        request,
        'my_courses.html',
        {
            'enrollments': enrollments,
            'student_email': student_email,
            'student_name': student_name,
        },
    )


def page_detail(request, slug):
    page = get_object_or_404(SitePage, slug=slug)
    return render(request, 'page_detail.html', {'page': page})


def page_template(request, page_name):
    if page_name not in STATIC_TEMPLATE_FILES:
        raise Http404('Page not found')
    return render(request, page_name)


# --- AUTOMATED API DATA PIPELINES FOR STUDENT FRONTEND RENDERING ---
# These functions pull whatever Modules, Quizzes, and Assignments the Admin
# created in the backend panel and securely stream them to your student interface.

def get_modules(request):
    course_key = request.GET.get('course')
    modules = Module.objects.filter(course__key=course_key).values('title', 'desc', 'icon', 'status')
    return JsonResponse(list(modules), safe=False)


def get_quizzes(request):
    course_key = request.GET.get('course')
    quizzes = Quiz.objects.filter(course__key=course_key).values('title', 'desc', 'icon', 'status')
    return JsonResponse(list(quizzes), safe=False)


def get_assignments(request):
    course_key = request.GET.get('course')
    assignments = Assignment.objects.filter(course__key=course_key).values('title', 'desc', 'icon', 'status')
    return JsonResponse(list(assignments), safe=False)