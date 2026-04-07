from .models import Notification
from accounts.models import User
from django.core.mail import send_mail
from django.conf import settings


def broadcast_event_notification(event):
    """Send in-app notification to all eligible students when an event is approved."""
    students = User.objects.filter(role='student')
    notifications = []
    email_recipients = []

    for student in students:
        # Check if student is in the target audience
        if event.audience == 'selected':
            branches = event.get_target_branches_list()
            years = event.get_target_years_list()
            if branches and student.branch not in branches:
                continue
            if years and student.year not in years:
                continue

        notifications.append(Notification(
            recipient=student,
            notification_type='new_event',
            title=f'New Event: {event.title}',
            message=f'{event.title} on {event.date.strftime("%d %b %Y")} at {event.venue}. Don\'t miss it!',
            link=f'/events/{event.pk}/'
        ))
        if student.email_notifications and student.email:
            email_recipients.append(student.email)

    Notification.objects.bulk_create(notifications)

    # Send email notifications
    if email_recipients:
        try:
            send_mail(
                subject=f'[CollegeEvents] New Event: {event.title}',
                message=f'A new event has been posted!\n\n{event.title}\nDate: {event.date}\nVenue: {event.venue}\n\nVisit the platform to learn more.',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=email_recipients,
                fail_silently=True,
            )
        except Exception:
            pass


def send_email_notification(recipient, subject, message):
    if recipient.email and recipient.email_notifications:
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[recipient.email],
                fail_silently=True,
            )
        except Exception:
            pass
