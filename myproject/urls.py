from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),
]

# --- SKILLORBIT BACKEND BRANDING SETTINGS ---
admin.site.site_header = "SkillOrbit Portal Administration"
admin.site.site_title = "SkillOrbit Admin Portal"
admin.site.index_title = "Welcome to SkillOrbit Management Backend"