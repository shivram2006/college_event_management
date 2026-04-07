"""
Seed script — run with:  python manage.py shell < seed_data.py
"""
import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'college_events.settings')
django.setup()

from django.utils import timezone
from datetime import date, time, timedelta
from accounts.models import User
from events.models import Category, Event
from notifications.models import Notification

# ── Categories ──────────────────────────────────────────────────────────────
cats = [
    ('Technical', '💻', 'blue'),
    ('Cultural', '🎭', 'purple'),
    ('Sports', '⚽', 'green'),
    ('Workshop', '🔧', 'orange'),
    ('Seminar', '🎤', 'red'),
    ('Hackathon', '🚀', 'cyan'),
    ('Arts', '🎨', 'pink'),
    ('Career', '💼', 'yellow'),
]
category_objs = {}
for name, icon, color in cats:
    c, _ = Category.objects.get_or_create(name=name, defaults={'icon': icon, 'color': color})
    category_objs[name] = c
print(f"Categories: {Category.objects.count()}")

# ── Users ────────────────────────────────────────────────────────────────────
def make_user(username, first, last, role, branch='CSE', year='2', email=''):
    u, created = User.objects.get_or_create(username=username, defaults={
        'first_name': first, 'last_name': last, 'role': role,
        'branch': branch, 'year': year, 'email': email or f'{username}@college.edu',
        'email_notifications': True,
    })
    if created:
        u.set_password('password123')
        u.save()
    return u

admin_user  = make_user('admin1',   'Admin',   'User',   'admin',     email='admin@college.edu')
org1        = make_user('org_tech',  'Rahul',   'Sharma', 'organizer', 'CSE', '3')
org2        = make_user('org_cult',  'Priya',   'Verma',  'organizer', 'ECE', '2')
student1    = make_user('student_a', 'Arjun',   'Singh',  'student',   'CSE', '2')
student2    = make_user('student_b', 'Neha',    'Gupta',  'student',   'ECE', '3')
student3    = make_user('student_c', 'Vikram',  'Patel',  'student',   'ME',  '1')
print(f"Users: {User.objects.count()}")

# ── Events ───────────────────────────────────────────────────────────────────
today = date.today()
events_data = [
    dict(title='TechFest 2024 — Annual Technical Festival', description='Join us for the biggest technical festival of the year! Competitions, workshops, guest talks from top companies, and amazing prizes worth ₹2 Lakh. Categories include Coding, Robotics, AI/ML, and Web Dev.\n\nHighlights:\n• Code-a-Thon (24hr)\n• Bot Wars (Robotics)\n• AI Challenge\n• Guest Lectures by Industry Experts', category=category_objs['Technical'], organizer=org1, organizer_name='CSE Department', date=today+timedelta(days=5), time=time(9,0), venue='Main Auditorium', is_featured=True, is_important=True, status='approved', audience='all'),
    dict(title='Hackathon 6.0 — Build for Bharat', description='36-hour hackathon focused on building solutions for Indian social challenges. Problem statements from 5 domains: Agriculture, Health, Education, Finance, Smart Cities.\n\nPrize Pool: ₹50,000\nTeam Size: 2-4 members\nRegistration deadline: 3 days before event', category=category_objs['Hackathon'], organizer=org1, organizer_name='Innovation Club', date=today+timedelta(days=10), time=time(8,0), venue='Computer Science Block, Lab 3-5', is_featured=True, is_important=False, status='approved', audience='selected', target_branches='CSE,IT,ECE', target_years='2,3,4'),
    dict(title='Cultural Night — Rang de Basanti', description='Annual cultural extravaganza with performances from students across all departments. Dance, drama, singing, standup comedy, and fashion show.\n\nOpen for all students. Entry free with college ID.\nCome and showcase your talent!', category=category_objs['Cultural'], organizer=org2, organizer_name='Cultural Committee', date=today+timedelta(days=7), time=time(18,0), venue='Open Air Amphitheatre', is_featured=True, is_important=False, status='approved', audience='all'),
    dict(title='Python & AI Workshop', description='Hands-on workshop covering Python for Data Science and introduction to AI/ML concepts. Bring your own laptop.\n\nTopics: NumPy, Pandas, Matplotlib, Scikit-learn\nDuration: Full Day (6 hours)\nCertificate provided', category=category_objs['Workshop'], organizer=org1, organizer_name='Tech Club', date=today+timedelta(days=3), time=time(10,0), venue='Seminar Hall B', is_featured=False, is_important=True, status='approved', audience='selected', target_branches='CSE,IT', target_years='1,2,3'),
    dict(title='Inter-College Cricket Tournament', description='Annual cricket tournament between 8 colleges of Jaipur. Come and cheer for our college team!\n\nFormat: T20\nTeams: 8 colleges\nPrize: Rolling Trophy + ₹10,000', category=category_objs['Sports'], organizer=org2, organizer_name='Sports Committee', date=today+timedelta(days=14), time=time(8,30), venue='College Cricket Ground', is_featured=False, is_important=False, status='approved', audience='all'),
    dict(title='Campus Placement Drive — Infosys', description='Infosys is visiting campus for placement drive. Eligible branches: CSE, IT, ECE.\n\nEligibility: 60%+ throughout, no active backlogs.\nRounds: Online Test → Technical → HR\n\nRegistration mandatory through placement portal.', category=category_objs['Career'], organizer=admin_user, organizer_name='Placement Cell', date=today+timedelta(days=20), time=time(9,0), venue='Exam Hall 1 & 2', is_featured=False, is_important=True, status='approved', audience='selected', target_branches='CSE,IT,ECE', target_years='4'),
    dict(title='Art Exhibition — Campus Canvas', description='Annual art exhibition showcasing works by students from Arts and Architecture departments. Paintings, sculptures, digital art, and photography.\n\nEntry free. Voting open for Best Artwork prize.', category=category_objs['Arts'], organizer=org2, organizer_name='Fine Arts Club', date=today+timedelta(days=8), time=time(11,0), venue='College Gallery, Block C', is_featured=False, is_important=False, status='approved', audience='all'),
    dict(title='Research Seminar — Future of Quantum Computing', description='Distinguished guest lecture by Dr. Anand Kumar from IIT Delhi on quantum computing and its applications in cryptography, drug discovery, and optimization.\n\nQ&A session after lecture.\nCertificate of Attendance provided.', category=category_objs['Seminar'], organizer=org1, organizer_name='Research Cell', date=today+timedelta(days=12), time=time(14,0), venue='Main Auditorium', is_featured=False, is_important=False, status='approved', audience='all'),
    dict(title='Robotics Workshop — Build your first Bot', description='Beginner-friendly robotics workshop. You will build a line-following robot from scratch!\n\nAll materials provided (kit cost: ₹500)\nRegistration required — limited 30 seats', category=category_objs['Workshop'], organizer=org1, organizer_name='Robotics Club', date=today+timedelta(days=6), time=time(9,30), venue='Electronics Lab, ECE Block', is_featured=False, is_important=False, status='pending', audience='selected', target_branches='ECE,EE,ME'),
]

for data in events_data:
    data.setdefault('description', '')
    data.setdefault('audience', 'all')
    data.setdefault('target_branches', '')
    data.setdefault('target_years', '')
    Event.objects.get_or_create(title=data['title'], defaults=data)

print(f"Events: {Event.objects.count()} ({Event.objects.filter(status='approved').count()} approved)")

# Notifications for students
approved = Event.objects.filter(status='approved')[:5]
for student in [student1, student2, student3]:
    for event in approved:
        Notification.objects.get_or_create(
            recipient=student, notification_type='new_event', title=f'New Event: {event.title}',
            defaults={'message': f'{event.title} on {event.date} at {event.venue}', 'link': f'/events/{event.pk}/'}
        )

print(f"Notifications: {Notification.objects.count()}")
print("\n✅ Seed data created successfully!")
print("\n🔑 Login credentials:")
print("   Admin:     admin1 / password123")
print("   Organizer: org_tech / password123  |  org_cult / password123")
print("   Students:  student_a / password123  |  student_b / password123  |  student_c / password123")
