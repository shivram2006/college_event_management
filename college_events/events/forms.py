from django import forms
from .models import Event, Comment


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = [
            'title', 'description', 'category', 'organizer_name',
            'date', 'time', 'venue', 'poster', 'is_important', 'is_featured',
            'audience', 'target_branches', 'target_years', 'max_participants'
        ]
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'time': forms.TimeInput(attrs={'type': 'time'}),
            'description': forms.Textarea(attrs={'rows': 5}),
            'target_branches': forms.TextInput(attrs={'placeholder': 'CSE, ECE, ME (comma separated)'}),
            'target_years': forms.TextInput(attrs={'placeholder': '1, 2, 3 (comma separated)'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write a comment...'})
        }


class EventFilterForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Search events...'}))
    category = forms.CharField(required=False)
    date_from = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    date_to = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    sort = forms.ChoiceField(
        required=False,
        choices=[('newest', 'Newest'), ('oldest', 'Oldest'), ('popular', 'Most Popular'), ('date', 'Event Date')]
    )


class EventRegistrationForm(forms.ModelForm):
    class Meta:
        from .models import EventRegistration
        model = EventRegistration
        fields = ['name', 'email', 'phone', 'branch', 'year', 'roll_number', 'message']
        widgets = {
            'name':        forms.TextInput(attrs={'placeholder': 'Your full name'}),
            'email':       forms.EmailInput(attrs={'placeholder': 'your@email.com'}),
            'phone':       forms.TextInput(attrs={'placeholder': '9876543210'}),
            'branch':      forms.TextInput(attrs={'placeholder': 'e.g. CSE, ECE'}),
            'year':        forms.TextInput(attrs={'placeholder': 'e.g. 2'}),
            'roll_number': forms.TextInput(attrs={'placeholder': 'Optional'}),
            'message':     forms.Textarea(attrs={'rows': 3, 'placeholder': 'Any questions or notes?'}),
        }
