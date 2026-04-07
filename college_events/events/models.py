from django.db import models
from django.conf import settings
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=100)
    icon = models.CharField(max_length=50, default='🎯')
    color = models.CharField(max_length=20, default='blue')
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'


class Event(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('cancelled', 'Cancelled'),
    ]
    AUDIENCE_CHOICES = [
        ('all', 'All Students'),
        ('selected', 'Selected Branches/Years'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    organizer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='organized_events')
    organizer_name = models.CharField(max_length=200)
    date = models.DateField()
    time = models.TimeField()
    venue = models.CharField(max_length=300)
    poster = models.ImageField(upload_to='posters/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    is_important = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=False)
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default='all')
    target_branches = models.CharField(max_length=200, blank=True, help_text='Comma-separated branch codes')
    target_years = models.CharField(max_length=50, blank=True, help_text='Comma-separated years')
    registration_link = models.URLField(blank=True)
    max_participants = models.PositiveIntegerField(null=True, blank=True)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    rejection_reason = models.TextField(blank=True)

    def __str__(self):
        return self.title

    def is_upcoming(self):
        return self.date >= timezone.now().date()

    def is_today(self):
        return self.date == timezone.now().date()

    def get_interested_count(self):
        return self.registrations.filter(status='interested').count()

    def get_going_count(self):
        return self.registrations.filter(status='going').count()

    def get_target_branches_list(self):
        if self.target_branches:
            return [b.strip() for b in self.target_branches.split(',')]
        return []

    def get_target_years_list(self):
        if self.target_years:
            return [y.strip() for y in self.target_years.split(',')]
        return []

    class Meta:
        ordering = ['-created_at']


class Registration(models.Model):
    STATUS_CHOICES = [
        ('interested', 'Interested'),
        ('going', 'Going'),
    ]
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='registrations')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='registrations')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('event', 'student')

    def __str__(self):
        return f"{self.student.username} - {self.event.title} ({self.status})"


class Bookmark(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='bookmarks')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('event', 'student')


class Comment(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"{self.author.username} on {self.event.title}"


class EventRegistration(models.Model):
    """In-platform event registration (replaces external Google Form)."""
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name='event_registrations')
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    branch = models.CharField(max_length=20)
    year = models.CharField(max_length=5)
    roll_number = models.CharField(max_length=30, blank=True)
    message = models.TextField(blank=True, help_text='Any special message or query')
    registered_at = models.DateTimeField(auto_now_add=True)
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='event_registrations'
    )

    class Meta:
        unique_together = ('event', 'email')
        ordering = ['-registered_at']

    def __str__(self):
        return f"{self.name} → {self.event.title}"
