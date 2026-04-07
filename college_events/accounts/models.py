import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator
from django.utils import timezone
from datetime import timedelta


class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin',     'Admin'),
        ('organizer', 'Organizer'),
        ('student',   'Student'),
    ]
    BRANCH_CHOICES = [
        ('CSE',   'Computer Science (CSE)'),
        ('ECE',   'Electronics & Comm. (ECE)'),
        ('ME',    'Mechanical (ME)'),
        ('CE',    'Civil (CE)'),
        ('EE',    'Electrical (EE)'),
        ('IT',    'Information Technology (IT)'),
        ('BCA',   'BCA'),
        ('MCA',   'MCA'),
        ('MBA',   'MBA'),
        ('OTHER', 'Other'),
    ]
    YEAR_CHOICES = [
        ('1', '1st Year'),
        ('2', '2nd Year'),
        ('3', '3rd Year'),
        ('4', '4th Year'),
        ('5', '5th Year'),
    ]
    GROUP_CHOICES = [
        ('A',  'Group A'),
        ('B',  'Group B'),
        ('C',  'Group C'),
        ('D',  'Group D'),
        ('E',  'Group E'),
        ('NA', 'Not Applicable'),
    ]

    role          = models.CharField(max_length=20, choices=ROLE_CHOICES, default='student')
    branch        = models.CharField(max_length=20, choices=BRANCH_CHOICES, blank=True)
    year          = models.CharField(max_length=5,  choices=YEAR_CHOICES,  blank=True)
    student_group = models.CharField(max_length=5,  choices=GROUP_CHOICES, blank=True, verbose_name='Student Group/Section')
    phone         = models.CharField(
        max_length=15, blank=True,
        validators=[RegexValidator(r'^\d{10,15}$', 'Enter a valid 10–15 digit phone number.')]
    )
    profile_pic         = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio                 = models.TextField(blank=True)
    email_notifications = models.BooleanField(default=True)
    reminder_notifications = models.BooleanField(default=True, verbose_name='Event Reminders via Email')
    is_email_verified   = models.BooleanField(default=False)
    created_at          = models.DateTimeField(auto_now_add=True)

    def is_admin_role(self):  return self.role == 'admin'
    def is_organizer(self):   return self.role == 'organizer'
    def is_student(self):     return self.role == 'student'

    def __str__(self):
        name = self.get_full_name() or self.username
        return f"{name} ({self.role})"

    class Meta:
        verbose_name = 'User'
        verbose_name_plural = 'Users'


class EmailVerificationToken(models.Model):
    user       = models.OneToOneField(User, on_delete=models.CASCADE, related_name='email_token')
    token      = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(hours=24)

    def __str__(self):
        return f"Token for {self.user.username}"


class OrganizerRequest(models.Model):
    """
    When someone registers as Organizer, they go through an approval flow.
    Admin reviews and either approves (grants organizer role) or rejects.
    """
    STATUS_CHOICES = [
        ('pending',  'Pending Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    user         = models.OneToOneField(User, on_delete=models.CASCADE, related_name='organizer_request')
    club_name    = models.CharField(max_length=200, help_text='Club, department or team you represent')
    reason       = models.TextField(help_text='Why do you want organizer access?')
    status       = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_note   = models.TextField(blank=True, help_text='Admin note (visible to applicant on rejection)')
    requested_at = models.DateTimeField(auto_now_add=True)
    reviewed_at  = models.DateTimeField(null=True, blank=True)
    reviewed_by  = models.ForeignKey(
        User, null=True, blank=True,
        on_delete=models.SET_NULL, related_name='reviewed_requests'
    )

    def __str__(self):
        return f"{self.user.username} → organizer [{self.status}]"

    class Meta:
        ordering = ['-requested_at']
        verbose_name = 'Organizer Request'
        verbose_name_plural = 'Organizer Requests'
