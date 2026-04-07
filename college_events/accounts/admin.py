from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from .models import User, OrganizerRequest, EmailVerificationToken


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display  = ['username', 'get_full_name', 'role', 'branch', 'year', 'student_group', 'is_email_verified', 'is_active']
    list_filter   = ['role', 'branch', 'year', 'is_active', 'is_email_verified']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering      = ['-created_at']
    actions       = ['make_organizer', 'make_student', 'deactivate_users']

    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        (_('Personal info'), {'fields': ('first_name', 'last_name', 'email', 'phone', 'bio', 'profile_pic')}),
        (_('College info'), {'fields': ('role', 'branch', 'year', 'student_group')}),
        (_('Preferences'), {'fields': ('email_notifications', 'reminder_notifications')}),
        (_('Verification'), {'fields': ('is_email_verified',)}),
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'password1', 'password2',
                'first_name', 'last_name', 'email', 'phone',
                'role', 'branch', 'year', 'student_group',
                'is_email_verified', 'email_notifications', 'is_active', 'is_staff',
            ),
        }),
    )

    def make_organizer(self, request, queryset):
        queryset.update(role='organizer')
        self.message_user(request, f'{queryset.count()} user(s) set to Organizer.')
    make_organizer.short_description = 'Set selected users as Organizer'

    def make_student(self, request, queryset):
        queryset.update(role='student')
        self.message_user(request, f'{queryset.count()} user(s) set to Student.')
    make_student.short_description = 'Set selected users as Student'

    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f'{queryset.count()} user(s) deactivated.')
    deactivate_users.short_description = 'Deactivate selected users'


@admin.register(OrganizerRequest)
class OrganizerRequestAdmin(admin.ModelAdmin):
    list_display  = ['user', 'club_name', 'status', 'requested_at', 'reviewed_by']
    list_filter   = ['status']
    search_fields = ['user__username', 'club_name']
    readonly_fields = ['user', 'club_name', 'reason', 'requested_at']
    actions = ['approve_requests', 'reject_requests']

    def approve_requests(self, request, queryset):
        for req in queryset.filter(status='pending'):
            req.status      = 'approved'
            req.reviewed_at = timezone.now()
            req.reviewed_by = request.user
            req.save()
            req.user.role = 'organizer'
            req.user.save()
        self.message_user(request, 'Selected requests approved.')
    approve_requests.short_description = 'Approve selected organizer requests'

    def reject_requests(self, request, queryset):
        queryset.filter(status='pending').update(status='rejected', reviewed_at=timezone.now())
        self.message_user(request, 'Selected requests rejected.')
    reject_requests.short_description = 'Reject selected organizer requests'


@admin.register(EmailVerificationToken)
class EmailVerificationTokenAdmin(admin.ModelAdmin):
    list_display = ['user', 'token', 'created_at']
    readonly_fields = ['token', 'created_at']
