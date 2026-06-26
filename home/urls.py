from django.urls import path
from . import views

urlpatterns = [
    # Core Platform Pages
    path('', views.home, name='home'),
    path('HoMe.html', views.home, name='home_alias'),
    path('Home.html', views.home, name='home_upper'),
    path('index.html', views.course_list, name='course_list'),
    path('courses.html', views.course_list, name='courses_alias'),
    path('course/<slug:slug>/', views.course_detail, name='course_detail'),
    path('enroll/<slug:slug>/', views.enroll_course, name='enroll_course'),
    path('my-courses/', views.my_courses, name='my_courses'),
    
    # CMS & Dynamic Pages
    path('page/<slug:slug>/', views.page_detail, name='page_detail'),
    path('<str:page_name>/', views.page_template, name='page_template'),
    
    # API Content Streams (Used by your frontend to load course elements)
    path('api/modules/', views.get_modules, name='get_modules'),
    path('api/quizzes/', views.get_quizzes, name='get_quizzes'),
    path('api/assignments/', views.get_assignments, name='get_assignments'),
]