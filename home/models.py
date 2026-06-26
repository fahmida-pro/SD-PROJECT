from django.db import models
from django.utils.text import slugify
from django.contrib.auth.hashers import make_password, check_password


class Instructor(models.Model):
    name = models.CharField(max_length=200, blank=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def set_password(self, raw_password):
        self.password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.password)

    def __str__(self):
        return self.name or self.email


class SitePage(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True)
    content = models.TextField(blank=True)
    template_name = models.CharField(
        max_length=200,
        blank=True,
        default='page_detail.html',
        help_text='Optional template name to render this page',
    )

    class Meta:
        ordering = ['title']
        verbose_name = 'Site Page'
        verbose_name_plural = 'Site Pages'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title


class Course(models.Model):
    # Added 'key' field here from your second definition
    key = models.CharField(max_length=50, unique=True, null=True, blank=True)
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    instructor = models.ForeignKey(
        Instructor,
        related_name='courses',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
    )
    short_description = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    price = models.CharField(max_length=50, default='Free')
    category = models.CharField(max_length=200, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    students_count = models.PositiveIntegerField(default=0)
    popular = models.BooleanField(default=False)
    image = models.CharField(max_length=255, blank=True)
    features = models.TextField(blank=True, help_text='Comma-separated course highlights')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-popular', '-students_count', 'title']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    def category_list(self):
        return [item.strip() for item in self.category.split(',') if item.strip()]

    def feature_list(self):
        return [item.strip() for item in self.features.split(',') if item.strip()]


class Enrollment(models.Model):
    course = models.ForeignKey(Course, related_name='enrollments', on_delete=models.CASCADE)
    student_name = models.CharField(max_length=200)
    student_email = models.EmailField()
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('course', 'student_email')
        ordering = ['-enrolled_at']

    def __str__(self):
        return f'{self.student_name} — {self.course.title}'


class BaseContent(models.Model):
    STATUS_CHOICES = [
        ('done', '✔ Completed'),
        ('pending', '⏳ In Progress'),
        ('locked', '🔒 Locked'),
    ]
    # Points to the merged Course model using the unique 'key' field
    course = models.ForeignKey(Course, on_delete=models.CASCADE, to_field='key')
    title = models.CharField(max_length=200)
    desc = models.TextField(verbose_name="Description")
    icon = models.CharField(max_length=10, help_text="Paste an emoji here (e.g. 🌐, 📝, 🗂️)")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='locked')

    class Meta:
        abstract = True

    def __str__(self):
        return f"{self.course.title} - {self.title}"


class Module(BaseContent):
    pass


class Quiz(BaseContent):
    pass


class Assignment(BaseContent):
    pass