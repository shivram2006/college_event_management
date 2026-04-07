from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from django.http import JsonResponse, HttpResponse
from .models import Event, Category, Registration, Bookmark, Comment, EventRegistration
from .forms import EventForm, CommentForm, EventFilterForm, EventRegistrationForm
from accounts.models import User
from accounts.decorators import admin_required, organizer_required
from notifications.models import Notification
from notifications.utils import broadcast_event_notification
import qrcode, io, base64


def home_view(request):
    featured  = Event.objects.filter(status='approved', is_featured=True).order_by('-created_at')[:5]
    upcoming  = Event.objects.filter(status='approved', date__gte=timezone.now().date()).order_by('date')[:8]
    important = Event.objects.filter(status='approved', is_important=True).order_by('-created_at')[:4]
    categories = Category.objects.all()
    today_events = Event.objects.filter(status='approved', date=timezone.now().date())
    return render(request, 'events/home.html', {
        'featured': featured, 'upcoming': upcoming,
        'important': important, 'categories': categories,
        'today_events': today_events,
    })


def event_list_view(request):
    events     = Event.objects.filter(status='approved')
    categories = Category.objects.all()
    q           = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    date_from   = request.GET.get('date_from', '')
    date_to     = request.GET.get('date_to', '')
    sort        = request.GET.get('sort', 'newest')

    if q:
        events = events.filter(Q(title__icontains=q)|Q(description__icontains=q)|Q(venue__icontains=q))
    if category_id:
        events = events.filter(category_id=category_id)
    if date_from:
        events = events.filter(date__gte=date_from)
    if date_to:
        events = events.filter(date__lte=date_to)

    if sort == 'oldest':   events = events.order_by('created_at')
    elif sort == 'popular': events = events.order_by('-views')
    elif sort == 'date':    events = events.order_by('date')
    else:                   events = events.order_by('-created_at')

    if request.user.is_authenticated and request.user.role == 'student':
        visible = []
        for event in events:
            if event.audience == 'all':
                visible.append(event.id)
            else:
                branches = event.get_target_branches_list()
                years    = event.get_target_years_list()
                if (not branches or request.user.branch in branches) and \
                   (not years    or request.user.year   in years):
                    visible.append(event.id)
        events = events.filter(id__in=visible)

    return render(request, 'events/event_list.html', {
        'events': events, 'categories': categories, 'query': q,
    })


def event_detail_view(request, pk):
    # ── FIX 1: allow owner & admin to see non-approved events ──────────────
    event = get_object_or_404(Event, pk=pk)
    if event.status != 'approved':
        if not request.user.is_authenticated:
            messages.error(request, 'This event is not yet approved.')
            return redirect('home')
        if request.user != event.organizer and request.user.role != 'admin':
            messages.error(request, 'This event is not yet approved.')
            return redirect('home')

    Event.objects.filter(pk=pk).update(views=event.views + 1)
    event.refresh_from_db()

    comments          = event.comments.all()
    comment_form      = CommentForm()
    user_registration = None
    user_bookmarked   = False
    already_registered = False

    if request.user.is_authenticated:
        user_registration  = Registration.objects.filter(event=event, student=request.user).first()
        user_bookmarked    = Bookmark.objects.filter(event=event, student=request.user).exists()
        already_registered = EventRegistration.objects.filter(event=event, student=request.user).exists()

    # Handle comment POST
    if request.method == 'POST' and request.user.is_authenticated:
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            c = comment_form.save(commit=False)
            c.event  = event
            c.author = request.user
            c.save()
            messages.success(request, 'Comment posted!')
            return redirect('event_detail', pk=pk)

    # QR code
    qr = qrcode.QRCode(version=1, box_size=6, border=4)
    qr.add_data(f'http://localhost:8000/events/{pk}/')
    qr.make(fit=True)
    buf = io.BytesIO()
    qr.make_image(fill_color='black', back_color='white').save(buf, format='PNG')
    qr_code_b64 = base64.b64encode(buf.getvalue()).decode()

    # In-platform registration count
    reg_count = EventRegistration.objects.filter(event=event).count()

    return render(request, 'events/event_detail.html', {
        'event': event, 'comments': comments, 'comment_form': comment_form,
        'user_registration': user_registration, 'user_bookmarked': user_bookmarked,
        'qr_code': qr_code_b64, 'already_registered': already_registered,
        'reg_count': reg_count,
    })


# ── FIX 2: In-platform registration form ───────────────────────────────────
def event_register_view(request, pk):
    event = get_object_or_404(Event, pk=pk, status='approved')

    # Pre-fill from logged-in user
    initial = {}
    if request.user.is_authenticated:
        initial = {
            'name':   request.user.get_full_name() or request.user.username,
            'email':  request.user.email,
            'phone':  request.user.phone,
            'branch': request.user.branch,
            'year':   request.user.year,
        }

    # Check duplicate
    if request.user.is_authenticated and \
       EventRegistration.objects.filter(event=event, student=request.user).exists():
        messages.info(request, 'You have already registered for this event!')
        return redirect('event_detail', pk=pk)

    if request.method == 'POST':
        form = EventRegistrationForm(request.POST)
        if form.is_valid():
            # Check email duplicate (non-logged-in path)
            if EventRegistration.objects.filter(event=event, email=form.cleaned_data['email']).exists():
                messages.error(request, 'This email is already registered for this event.')
            else:
                reg = form.save(commit=False)
                reg.event = event
                if request.user.is_authenticated:
                    reg.student = request.user
                reg.save()
                # Mark as "going" in Registration model too
                if request.user.is_authenticated:
                    Registration.objects.update_or_create(
                        event=event, student=request.user,
                        defaults={'status': 'going'}
                    )
                messages.success(request, f'🎉 You\'re registered for "{event.title}"! See you there.')
                return redirect('event_detail', pk=pk)
    else:
        form = EventRegistrationForm(initial=initial)

    from accounts.models import User as UserModel
    reg_count = EventRegistration.objects.filter(event=event).count()
    return render(request, 'events/event_register.html', {
        'event': event, 'form': form,
        'branch_choices': UserModel.BRANCH_CHOICES,
        'reg_count': reg_count,
    })


@login_required
def view_registrations(request, pk):
    """Organizer/Admin view to see who registered."""
    event = get_object_or_404(Event, pk=pk)
    if event.organizer != request.user and request.user.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('home')
    registrations = EventRegistration.objects.filter(event=event).order_by('-registered_at')
    return render(request, 'events/registrations_list.html', {
        'event': event, 'registrations': registrations,
    })


@login_required
def toggle_registration(request, pk):
    event  = get_object_or_404(Event, pk=pk, status='approved')
    status = request.POST.get('status', 'interested')
    reg, created = Registration.objects.get_or_create(
        event=event, student=request.user, defaults={'status': status}
    )
    if not created:
        if reg.status == status:
            reg.delete()
            return JsonResponse({'action': 'removed', 'status': status,
                                 'interested': event.get_interested_count(),
                                 'going': event.get_going_count()})
        reg.status = status
        reg.save()
    return JsonResponse({'action': 'added', 'status': status,
                         'interested': event.get_interested_count(),
                         'going': event.get_going_count()})


@login_required
def toggle_bookmark(request, pk):
    event = get_object_or_404(Event, pk=pk)
    bm, created = Bookmark.objects.get_or_create(event=event, student=request.user)
    if not created:
        bm.delete()
        return JsonResponse({'bookmarked': False})
    return JsonResponse({'bookmarked': True})


@organizer_required
def create_event_view(request):
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES)
        if form.is_valid():
            event = form.save(commit=False)
            event.organizer = request.user
            if request.user.role == 'admin':
                event.status = 'approved'
                event.save()
                broadcast_event_notification(event)
                messages.success(request, 'Event created and is now live!')
            else:
                event.save()
                messages.success(request, '✅ Event submitted! Awaiting admin approval.')
            return redirect('event_detail', pk=event.pk)
    else:
        form = EventForm()
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Create'})


@login_required
def edit_event_view(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if event.organizer != request.user and request.user.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('home')
    if request.method == 'POST':
        form = EventForm(request.POST, request.FILES, instance=event)
        if form.is_valid():
            form.save()
            messages.success(request, 'Event updated!')
            return redirect('event_detail', pk=pk)
    else:
        form = EventForm(instance=event)
    return render(request, 'events/event_form.html', {'form': form, 'action': 'Edit', 'event': event})


@login_required
def delete_event_view(request, pk):
    event = get_object_or_404(Event, pk=pk)
    if event.organizer != request.user and request.user.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('home')
    if request.method == 'POST':
        event.delete()
        messages.success(request, 'Event deleted.')
        return redirect('home')
    return render(request, 'events/event_confirm_delete.html', {'event': event})


# ── ADMIN DASHBOARD ─────────────────────────────────────────────────────────
@admin_required
def admin_dashboard(request):
    pending    = Event.objects.filter(status='pending').order_by('-created_at')
    all_events = Event.objects.all()
    all_users  = User.objects.all()
    from accounts.models import OrganizerRequest
    org_requests = OrganizerRequest.objects.filter(status='pending').order_by('-requested_at')
    stats = {
        'total_events':       all_events.count(),
        'pending_events':     pending.count(),
        'approved_events':    all_events.filter(status='approved').count(),
        'total_users':        all_users.count(),
        'students':           all_users.filter(role='student').count(),
        'organizers':         all_users.filter(role='organizer').count(),
        'total_registrations': EventRegistration.objects.count(),
        'pending_org_requests': org_requests.count(),
    }
    return render(request, 'events/admin_dashboard.html', {
        'pending': pending, 'all_events': all_events[:15],
        'all_users': all_users[:15], 'stats': stats,
        'org_requests': org_requests,
    })


@admin_required
def approve_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    event.status = 'approved'
    event.save()
    Notification.objects.create(
        recipient=event.organizer, notification_type='event_approved',
        title=f'Event Approved: {event.title}',
        message=f'Your event "{event.title}" is now live!',
        link=f'/events/{event.pk}/'
    )
    broadcast_event_notification(event)
    messages.success(request, f'"{event.title}" approved and broadcast to students!')
    return redirect('admin_dashboard')


@admin_required
def reject_event(request, pk):
    event = get_object_or_404(Event, pk=pk)
    reason = request.POST.get('reason', 'No reason provided.')
    event.status = 'rejected'
    event.rejection_reason = reason
    event.save()
    Notification.objects.create(
        recipient=event.organizer, notification_type='event_rejected',
        title=f'Event Rejected: {event.title}',
        message=f'Your event "{event.title}" was rejected. Reason: {reason}',
        link=f'/events/{event.pk}/'
    )
    messages.warning(request, f'"{event.title}" rejected.')
    return redirect('admin_dashboard')


# ── ORGANIZER DASHBOARD ──────────────────────────────────────────────────────
@organizer_required
def organizer_dashboard(request):
    my_events = Event.objects.filter(organizer=request.user).order_by('-created_at')
    stats = {
        'total':           my_events.count(),
        'approved':        my_events.filter(status='approved').count(),
        'pending':         my_events.filter(status='pending').count(),
        'total_views':     sum(e.views for e in my_events),
        'total_interested': sum(e.get_interested_count() for e in my_events),
        'total_going':     sum(e.get_going_count() for e in my_events),
        'total_registrations': EventRegistration.objects.filter(event__organizer=request.user).count(),
    }
    return render(request, 'events/organizer_dashboard.html', {
        'my_events': my_events, 'stats': stats,
    })


# ── STUDENT DASHBOARD ────────────────────────────────────────────────────────
@login_required
def student_dashboard(request):
    user = request.user
    all_approved = Event.objects.filter(status='approved')
    visible = []
    for event in all_approved:
        if event.audience == 'all':
            visible.append(event.id)
        else:
            branches = event.get_target_branches_list()
            years    = event.get_target_years_list()
            if (not branches or user.branch in branches) and \
               (not years    or user.year   in years):
                visible.append(event.id)
    feed          = Event.objects.filter(id__in=visible).order_by('-created_at')[:20]
    bookmarks     = Bookmark.objects.filter(student=user).select_related('event')
    registrations = Registration.objects.filter(student=user).select_related('event')
    categories    = Category.objects.all()
    return render(request, 'events/student_dashboard.html', {
        'feed': feed, 'bookmarks': bookmarks,
        'registrations': registrations, 'categories': categories,
    })


# ── Admin: change user role directly ─────────────────────────────────────────
@admin_required
def change_user_role(request, user_id):
    """Admin can upgrade/downgrade any user's role — except removing other admins."""
    target = get_object_or_404(User, pk=user_id)
    new_role = request.POST.get('role')

    VALID_ROLES = ['student', 'organizer', 'admin']
    if new_role not in VALID_ROLES:
        messages.error(request, 'Invalid role.')
        return redirect('admin_dashboard')

    # Safety: don't let admin demote themselves via this route
    if target == request.user and new_role != 'admin':
        messages.error(request, 'You cannot change your own role here.')
        return redirect('admin_dashboard')

    old_role = target.role
    target.role = new_role
    target.save()

    from notifications.models import Notification
    Notification.objects.create(
        recipient=target,
        notification_type='system',
        title='Your role has been updated',
        message=f'Your account role has been changed from {old_role} to {new_role} by an admin.',
        link='/accounts/profile/',
    )
    messages.success(request, f'✅ {target.username}\'s role changed from {old_role} → {new_role}.')
    return redirect('admin_dashboard')
