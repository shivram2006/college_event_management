from django.db import models
from django.conf import settings


class Notification(models.Model):
    TYPE_CHOICES = [
        ('event_approved', 'Event Approved'),
        ('event_rejected', 'Event Rejected'),
        ('new_event', 'New Event Posted'),
        ('event_reminder', 'Event Reminder'),
        ('comment', 'New Comment'),
        ('system', 'System Message'),
    ]
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    notification_type = models.CharField(max_length=30, choices=TYPE_CHOICES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    link = models.CharField(max_length=300, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.recipient.username} - {self.title}"


class EventReminderLog(models.Model):
    """Tracks which reminders have already been sent to avoid duplicates."""
    REMINDER_TYPES = [
        ('24h', '24 Hours Before'),
        ('1h',  '1 Hour Before'),
    ]
    event         = models.ForeignKey('events.Event', on_delete=models.CASCADE, related_name='reminder_logs')
    recipient     = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reminder_type = models.CharField(max_length=5, choices=REMINDER_TYPES)
    sent_at       = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('event', 'recipient', 'reminder_type')

    def __str__(self):
        return f"{self.reminder_type} reminder → {self.recipient.username} for {self.event.title}"
