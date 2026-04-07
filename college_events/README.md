# 🎓 EduPulse — College Event Broadcasting Platform

A full-stack Django web application that acts as a **centralized hub** for all college events. Organizers post once — students across all branches and years are instantly notified. No more manual WhatsApp blasts.

---

## 🚀 Features at a Glance

| Feature | Details |
|---|---|
| **Role-based Auth** | Admin / Organizer / Student with different dashboards |
| **Smart Broadcasting** | Events auto-notify all eligible students on approval |
| **Student Feed** | Personalized event feed based on branch & year |
| **Interested / Going** | AJAX-powered registration buttons |
| **Bookmarks** | Save events for later |
| **Comments** | Discussion section per event |
| **Admin Dashboard** | Approve/reject events, view all users & analytics |
| **Organizer Dashboard** | Track views, interested & going counts per event |
| **QR Code Check-in** | Auto-generated QR for every event |
| **Email Notifications** | SMTP-ready (console backend for dev) |
| **In-app Notifications** | Real-time bell icon with unread count |
| **Search & Filter** | By name, category, date range, popularity |
| **WhatsApp Share** | One-click WhatsApp share button |
| **Featured Carousel** | Homepage carousel for featured events |
| **Important Notices** | Highlight urgent events across campus |

---

## 🛠 Tech Stack

- **Backend:** Django 4.x (Core — no DRF)
- **Frontend:** HTML5, CSS3, Vanilla JS, Google Fonts, FontAwesome
- **Database:** SQLite (dev) — swap to PostgreSQL for production
- **Email:** Django SMTP (console backend in dev)
- **QR Code:** `qrcode[pil]` library
- **Images:** Pillow

---

## 📁 Project Structure

```
college_events/
├── college_events/          # Project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── accounts/                # User auth & profiles
│   ├── models.py            # Custom User model (role, branch, year)
│   ├── views.py
│   ├── forms.py
│   ├── urls.py
│   └── admin.py
├── events/                  # Core event logic
│   ├── models.py            # Event, Category, Registration, Bookmark, Comment
│   ├── views.py             # All dashboards + AJAX endpoints
│   ├── forms.py
│   ├── urls.py
│   └── admin.py
├── notifications/           # In-app + email notifications
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── utils.py             # broadcast_event_notification()
│   └── context_processors.py
├── templates/
│   ├── base.html            # Dark-themed master layout
│   ├── accounts/            # login, register, profile
│   ├── events/              # home, list, detail, form, dashboards
│   └── notifications/       # notification list
├── static/                  # CSS, JS, images
├── media/                   # Uploaded posters & profile pics
├── seed_data.py             # Sample data script
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Clone / Extract the project

```bash
cd college_events
```

### 2. Create a virtual environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply migrations

```bash
python manage.py migrate
```

### 5. Load sample data

```bash
python seed_data.py
```

This creates:
- 8 event categories
- 6 users (admin, 2 organizers, 3 students)
- 9 sample events (8 approved, 1 pending)
- In-app notifications

### 6. Run the development server

```bash
python manage.py runserver
```

Visit: **http://127.0.0.1:8000**

---

## 🔑 Demo Login Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin1` | `password123` |
| Organizer | `org_tech` | `password123` |
| Organizer | `org_cult` | `password123` |
| Student (CSE Y2) | `student_a` | `password123` |
| Student (ECE Y3) | `student_b` | `password123` |
| Student (ME Y1) | `student_c` | `password123` |

---

## 📧 Email Configuration (SMTP)

In development, emails are printed to the console. To enable real email:

Edit `college_events/settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@gmail.com'
EMAIL_HOST_PASSWORD = 'your-app-password'  # Gmail App Password
```

> **Note:** Use a Gmail App Password (not your main password). Enable 2FA first, then generate an App Password at myaccount.google.com/apppasswords.

---

## 🎯 How Broadcasting Works

1. Organizer creates an event (status = `pending`)
2. Admin reviews and clicks **Approve**
3. The platform automatically:
   - Sets status to `approved`
   - Creates in-app notifications for all eligible students
   - Sends email to students who have `email_notifications = True`
   - Filters by branch/year if audience is set to `selected`
4. Students see the event in their personalized feed instantly

---

## 👥 User Roles & Permissions

### 🔴 Admin
- Approve or reject submitted events
- Create events (auto-approved, immediately live)
- View all users and analytics
- Access Django `/admin/` panel

### 🟡 Organizer
- Submit events for approval
- Edit/delete own events
- View engagement analytics (views, interested, going)

### 🟢 Student
- Browse all events (filtered by branch/year)
- Mark Interested / Going
- Bookmark events
- Comment on events
- Receive notifications

---

## 🧩 Key URLs

| URL | Description |
|-----|-------------|
| `/` | Homepage with featured & upcoming events |
| `/events/` | Browse & search all events |
| `/events/<id>/` | Event detail with QR code |
| `/events/create/` | Create new event |
| `/accounts/login/` | Login |
| `/accounts/register/` | Register |
| `/accounts/profile/` | Edit profile |
| `/dashboard/admin/` | Admin dashboard |
| `/dashboard/organizer/` | Organizer dashboard |
| `/dashboard/student/` | Student feed & bookmarks |
| `/notifications/` | Notification inbox |
| `/admin/` | Django admin panel |

---

## 📦 requirements.txt

```
Django>=4.2
Pillow>=10.0
qrcode[pil]>=7.4
```

---

## 🔮 Future Enhancements

- [ ] WhatsApp API integration (Twilio / Meta Cloud API)
- [ ] Event RSVP with Google Calendar export
- [ ] Push notifications (Firebase)
- [ ] Event analytics charts (Chart.js)
- [ ] Department-wise event calendar view
- [ ] Mobile app (React Native / Flutter)
- [ ] PostgreSQL for production
- [ ] Docker deployment setup

---

## 🙏 Built with

- [Django](https://djangoproject.com) — The web framework for perfectionists
- [Syne](https://fonts.google.com/specimen/Syne) & [DM Sans](https://fonts.google.com/specimen/DM+Sans) — Google Fonts
- [Font Awesome](https://fontawesome.com) — Icons
- [qrcode](https://pypi.org/project/qrcode/) — QR code generation

---

*EduPulse — One platform, zero missed events.*
