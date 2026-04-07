from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import User, OrganizerRequest
from .forms import RegisterForm, LoginForm, ProfileUpdateForm


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            pending = getattr(user, '_pending_organizer', False)

            if pending:
                # Don't auto-login organizer requests — they need approval first
                messages.success(
                    request,
                    f'✅ Account created, {user.first_name or user.username}! '
                    'Your organizer request has been sent to the admin for review. '
                    'You can login as a student in the meantime.'
                )
                return redirect('login')
            else:
                login(request, user)
                messages.success(request, f'Welcome to EduPulse, {user.first_name or user.username}! 🎉')
                return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            raw = form.cleaned_data['username']
            password = form.cleaned_data['password']

            # Try username first, then email
            user = authenticate(request, username=raw, password=password)
            if user is None:
                try:
                    u = User.objects.get(email__iexact=raw)
                    user = authenticate(request, username=u.username, password=password)
                except User.DoesNotExist:
                    pass

            if user is not None:
                if not user.is_active:
                    messages.error(request, 'Your account is deactivated. Contact admin.')
                else:
                    login(request, user)
                    next_url = request.GET.get('next', 'home')
                    messages.success(request, f'Welcome back, {user.first_name or user.username}! 👋')
                    return redirect(next_url)
            else:
                messages.error(request, '❌ Incorrect username/email or password. Please try again.')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'Logged out successfully.')
    return redirect('login')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    # Show organizer request status if pending
    org_request = None
    try:
        org_request = request.user.organizer_request
    except OrganizerRequest.DoesNotExist:
        pass

    return render(request, 'accounts/profile.html', {
        'form': form,
        'org_request': org_request,
    })


@login_required
def dashboard_view(request):
    if request.user.role == 'admin':
        return redirect('admin_dashboard')
    elif request.user.role == 'organizer':
        return redirect('organizer_dashboard')
    else:
        return redirect('student_dashboard')


# ── Admin: manage organizer requests ─────────────────────────────────────────
@login_required
def approve_organizer(request, pk):
    if request.user.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('home')

    org_req = get_object_or_404(OrganizerRequest, pk=pk)
    org_req.status      = 'approved'
    org_req.reviewed_at = timezone.now()
    org_req.reviewed_by = request.user
    org_req.save()

    # Grant organizer role
    org_req.user.role = 'organizer'
    org_req.user.save()

    # In-app notification
    from notifications.models import Notification
    Notification.objects.create(
        recipient=org_req.user,
        notification_type='system',
        title='🎉 Organizer Access Approved!',
        message=f'Your request to become an organizer for "{org_req.club_name}" has been approved. You can now post events!',
        link='/dashboard/organizer/',
    )

    messages.success(request, f'✅ {org_req.user.username} is now an Organizer.')
    return redirect('admin_dashboard')


@login_required
def reject_organizer(request, pk):
    if request.user.role != 'admin':
        messages.error(request, 'Permission denied.')
        return redirect('home')

    org_req  = get_object_or_404(OrganizerRequest, pk=pk)
    note     = request.POST.get('note', '')
    org_req.status      = 'rejected'
    org_req.admin_note  = note
    org_req.reviewed_at = timezone.now()
    org_req.reviewed_by = request.user
    org_req.save()

    from notifications.models import Notification
    Notification.objects.create(
        recipient=org_req.user,
        notification_type='system',
        title='Organizer Request Update',
        message=f'Your organizer request was not approved at this time. {("Reason: " + note) if note else ""}',
        link='/accounts/profile/',
    )

    messages.warning(request, f'Organizer request from {org_req.user.username} rejected.')
    return redirect('admin_dashboard')
