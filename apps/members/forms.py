
from django import forms

from apps.members.models import Member


class MemberForm(forms.ModelForm):

    class Meta:
        model = Member
        fields = [
            "member_code",
            "full_name",
            "email",
            "phone",
            "gender",
            "date_of_birth",
            "address",
            "city",
            "state",
            "postal_code",
            "registration_branch",
            "status",
        ]

        widgets = {
            "member_code": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter member code",
            }),
            "full_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter full name",
            }),
            "email": forms.EmailInput(attrs={
                "class": "form-control",
            }),
            "phone": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "gender": forms.Select(attrs={
                "class": "form-select",
            }),
            "date_of_birth": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
            "address": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 3,
            }),
            "city": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "state": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "postal_code": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "registration_branch": forms.Select(attrs={
                "class": "form-select",
            }),
            "status": forms.Select(attrs={
                "class": "form-select",
            }),
        }

    def clean_member_code(self):
        member_code = self.cleaned_data["member_code"].strip()

        existing = Member.objects.filter(
            member_code__iexact=member_code
        )

        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)

        if existing.exists():
            raise forms.ValidationError(
                "This member code already exists."
            )

        return member_code
