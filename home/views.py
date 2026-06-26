from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import Http404, JsonResponse
from pathlib import Path
from .models import SitePage, Course, Enrollment, Instructor, Module, Quiz, Assignment

TEMPLATE_DIR = Path(__file__).resolve().parent / 'templates'
STATIC_TEMPLATE_FILES = {path.name for path in TEMPLATE_DIR.glob('*.html')}


def _seed_instructors():
    if Instructor.objects.exists():
        return

    instructor = Instructor(
        name='SkillOrbit Instructor',
        email='instructor@skillorbit.com',
        is_active=True,
    )
    instructor.set_password('1234')
    instructor.save()


def _seed_courses():
    if Course.objects.exists():
        return

    _seed_instructors()
    default_instructor = Instructor.objects.first()

    Course.objects.bulk_create([
        Course(
            title='Full Stack Web Development',
            slug='full-stack-web-development',
            instructor=default_instructor,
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
            instructor=default_instructor,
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
            instructor=default_instructor,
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
        Course(
            title='Cybersecurity Essentials',
            slug='cybersecurity-essentials',
            instructor=default_instructor,
            short_description='Protect systems with security fundamentals and ethical hacking.',
            description='Covering network security, cybersecurity tools, and hands-on labs for beginners.',
            price='BDT5000',
            category='Security, Beginner',
            rating=4.8,
            students_count=8120,
            popular=False,
            image='🔒',
            features='Network Security,Ethical Hacking,Labs,Security Practices',
        ),
        Course(
            title='Cloud Computing Essentials',
            slug='cloud-computing-essentials',
            instructor=default_instructor,
            short_description='Deploy scalable apps in AWS and cloud environments.',
            description='Understand cloud services, deployment models, and platform architecture.',
            price='BDT5900',
            category='Cloud, Intermediate',
            rating=4.7,
            students_count=7800,
            popular=True,
            image='☁️',
            features='AWS Basics,Cloud Deployment,Serverless,Hands-on Labs',
        ),
        Course(
            title='Data Science & Analytics',
            slug='data-science-analytics',
            instructor=default_instructor,
            short_description='Analyze data and build reports with Python and visualization.',
            description='Learn data cleaning, visualization, statistics, and machine learning workflows.',
            price='BDT5900',
            category='Data, Intermediate',
            rating=4.7,
            students_count=9320,
            popular=False,
            image='📈',
            features='Pandas,NumPy,Visualization,ML Concepts',
        ),
    ])


def _get_logged_in_instructor(request):
    instructor_id = request.session.get('instructor_id')
    if not instructor_id:
        return None
    return Instructor.objects.filter(pk=instructor_id, is_active=True).first()


def instructor_login(request):
    _seed_instructors()
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '').strip()

        instructor = Instructor.objects.filter(email__iexact=email, is_active=True).first()
        if instructor and instructor.check_password(password):
            request.session['instructor_id'] = instructor.id
            messages.success(request, 'Login successful. Welcome back!')
            return redirect('instructor_dashboard')

        messages.error(request, 'Invalid email or password.')

    return render(request, 'Instructor_Login.html')


def instructor_logout(request):
    request.session.pop('instructor_id', None)
    messages.info(request, 'You have been logged out.')
    return redirect('instructor_login')


def instructor_dashboard(request):
    instructor = _get_logged_in_instructor(request)
    if not instructor:
        messages.warning(request, 'Please sign in as an instructor to continue.')
        return redirect('instructor_login')

    courses = Course.objects.filter(instructor=instructor).order_by('-students_count', 'title')
    total_courses = courses.count()
    total_students = Enrollment.objects.filter(course__in=courses).count()
    top_courses = courses.order_by('-students_count')[:5]

    return render(
        request,
        'instructor_dashboard.html',
        {
            'instructor': instructor,
            'courses': courses,
            'total_courses': total_courses,
            'total_students': total_students,
            'top_courses': top_courses,
        },
    )


def home(request):
    _seed_courses()
    featured_courses = Course.objects.filter(popular=True).order_by('-students_count')[:8]
    return render(request, 'HoMe.html', {'featured_courses': featured_courses})


def course_list(request):
    _seed_courses()
    courses = Course.objects.all().order_by('-popular', '-students_count', 'title')
    popular_courses = courses.filter(popular=True)[:6]
    
    # Check if a student session email is present
    student_email = request.session.get('student_email')
    
    # Verify enrollment to set your context flag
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


# --- API ENDPOINTS FOR MODULES, QUIZZES, & ASSIGNMENTS ---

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