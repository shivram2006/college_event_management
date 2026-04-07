from django.urls import path
from . import views

urlpatterns = [
    path('',                               views.home_view,            name='home'),
    path('events/',                        views.event_list_view,      name='event_list'),
    path('events/<int:pk>/',               views.event_detail_view,    name='event_detail'),
    path('events/create/',                 views.create_event_view,    name='create_event'),
    path('events/<int:pk>/edit/',          views.edit_event_view,      name='edit_event'),
    path('events/<int:pk>/delete/',        views.delete_event_view,    name='delete_event'),
    path('events/<int:pk>/join/',          views.event_register_view,  name='event_register'),
    path('events/<int:pk>/registrations/', views.view_registrations,   name='view_registrations'),
    path('events/<int:pk>/interest/',      views.toggle_registration,  name='toggle_registration'),
    path('events/<int:pk>/bookmark/',      views.toggle_bookmark,      name='toggle_bookmark'),
    path('events/<int:pk>/approve/',       views.approve_event,        name='approve_event'),
    path('events/<int:pk>/reject/',        views.reject_event,         name='reject_event'),
    path('dashboard/admin/',               views.admin_dashboard,      name='admin_dashboard'),
    path('dashboard/organizer/',           views.organizer_dashboard,  name='organizer_dashboard'),
    path('dashboard/student/',             views.student_dashboard,    name='student_dashboard'),
    path('admin/user/<int:user_id>/role/', views.change_user_role,     name='change_user_role'),
]
