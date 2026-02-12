from django import forms

class SearchForm(forms.Form):
    q = forms.CharField(max_length=200, required=False)
from django import forms
from .models import Order


class OrderForm(forms.ModelForm):

    class Meta:
        model = Order
        fields = [
            "name",
            "email",
            "country_code",
            "mobile",
            "address_line2",
            "city",
            "state",
            "postal_code",
            "country",
            "notes",
        ]

        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Full Name"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email Address"}),

            "mobile": forms.TextInput(attrs={"placeholder": "Mobile number"}),

           
            "address_line2": forms.TextInput(attrs={"placeholder": "Apartment, Landmark (optional)"}),
            "city": forms.TextInput(attrs={"placeholder": "City"}),
            "state": forms.TextInput(attrs={"placeholder": "State"}),
            "postal_code": forms.TextInput(attrs={"placeholder": "ZIP / PIN Code"}),
            "country": forms.TextInput(attrs={"placeholder": "Country"}),

            "notes": forms.Textarea(attrs={"placeholder": "Any delivery notes (optional)", "rows": 3}),
        }
