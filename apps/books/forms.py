
from django import forms
from apps.books.models import Author, Book, BookCopy


class BookForm(forms.ModelForm):

    author_ref = forms.ModelChoiceField(
        queryset=Author.objects.all(),
        required=True,
        widget=forms.Select(attrs={
            "class": "form-select",
        }),
    )

    class Meta:
        model = Book
        fields = [
            "isbn",
            "title",
            "author_ref",
            "publisher",
            "category",
            "publication_year",
            "edition",
            "language",
            "description",
            "is_active",
        ]

        widgets = {
            "isbn": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter ISBN",
            }),
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter book title",
            }),
            "author_ref": forms.Select(attrs={
                "class": "form-select",
            }),
            "publisher": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "category": forms.Select(attrs={
                "class": "form-select",
            }),
            "publication_year": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "Example: 2024",
            }),
            "edition": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "language": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
            }),
            "is_active": forms.CheckboxInput(attrs={
                "class": "form-check-input",
            }),
        }

    def clean_isbn(self):
        isbn = self.cleaned_data.get("isbn")

        if isbn:
            isbn = isbn.strip()
            existing_books = Book.objects.filter(isbn=isbn)

            if self.instance.pk:
                existing_books = existing_books.exclude(
                    pk=self.instance.pk
                )

            if existing_books.exists():
                raise forms.ValidationError(
                    "A book with this ISBN already exists."
                )

        return isbn or None


class BookCopyForm(forms.ModelForm):

    class Meta:
        model = BookCopy
        fields = [
            "branch",
            "accession_number",
            "barcode",
            "status",
            "shelf_location",
            "acquired_at",
        ]

        widgets = {
            "branch": forms.Select(attrs={
                "class": "form-select",
            }),
            "accession_number": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "barcode": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "status": forms.Select(attrs={
                "class": "form-select",
            }),
            "shelf_location": forms.TextInput(attrs={
                "class": "form-control",
            }),
            "acquired_at": forms.DateInput(attrs={
                "class": "form-control",
                "type": "date",
            }),
        }
