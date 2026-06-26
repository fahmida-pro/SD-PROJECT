from django.db import models
from django.contrib.auth.models import User
import uuid


# UUID generator
def generate_uuid():
    return str(uuid.uuid4())


# -------------------
# COURSE
# -------------------
class Course(models.Model):
    title = models.CharField(max_length=200)
    students = models.IntegerField(default=0)
    rating = models.CharField(max_length=10)
    price = models.IntegerField()
    category = models.CharField(max_length=100)
    learns = models.TextField()
    popular = models.BooleanField(default=False)

    def get_category_list(self):
        return [x.strip() for x in self.category.split(",") if x.strip()]

    def get_learns_list(self):
        return [x.strip() for x in self.learns.splitlines() if x.strip()]

    def __str__(self):
        return self.title


# -------------------
# PAYMENT
# -------------------
class Payment(models.Model):

    STATUS = (
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("failed", "Failed"),
    )

    METHODS = (
        ("card", "Card"),
        ("bkash", "Bkash"),
        ("nagad", "Nagad"),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name="payments"
    )

    amount = models.IntegerField()

    method = models.CharField(
        max_length=20,
        choices=METHODS
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS,
        default="pending"
    )

    trxid = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.course.title}"


# -------------------
# ENROLLMENT
# -------------------
class Enrollment(models.Model):

    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="enrollments"
    )

    course = models.ForeignKey(Course, on_delete=models.CASCADE)

    date = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course")

    def __str__(self):
        return f"{self.student.username} - {self.course.title}"


# -------------------
# PROFILE
# -------------------
class UserProfile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    unique_code = models.CharField(
        max_length=50,
        default=generate_uuid,
        unique=True,
        editable=False
    )

    def __str__(self):
        return self.user.username