from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Room, Expense


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class RoomForm(forms.ModelForm):
    class Meta:
        model = Room
        fields = [
            'title', 'city', 'address',
            'description', 'monthly_rent',
            'capacity', 'available'
        ]


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['title', 'expense_type', 'amount', 'month']
        widgets = {
            'month': forms.DateInput(attrs={'type': 'date'})
        }

from django import forms
from .models import HouseholdTask


class HouseholdTaskForm(forms.ModelForm):

    class Meta:
        model = HouseholdTask

        fields = [
            'title',
            'description',
            'assigned_to',
            'due_date',
            'priority'
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'placeholder': 'Enter task name'
            }),

            'description': forms.Textarea(attrs={
                'placeholder': 'Enter task details',
                'rows': 3
            }),

            'due_date': forms.DateTimeInput(attrs={
                'type': 'datetime-local'
            }),
        }
        from django import forms


class MultipleImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('widget', MultipleImageInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        files = data if isinstance(data, (list, tuple)) else [data]

        if not data:
            raise forms.ValidationError(
                "Upload at least one room photo."
            )

        if len(files) > 3:
            raise forms.ValidationError(
                "Maximum 3 photos allowed."
            )

        images = []

        for file in files:
            image = super().clean(file, initial)

            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError(
                    "Each photo must be below 5 MB."
                )

            images.append(image)

        return images


class RoomPhotoForm(forms.Form):
    photos = MultipleImageField(
        required=True,
        label="Room Photos (1 to 3)",
        widget=MultipleImageInput(
            attrs={'accept': 'image/*'}
        )
    )