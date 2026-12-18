from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm

User = get_user_model()


class RegisterForm(UserCreationForm):
    """Form registrasi berbasis UserCreationForm bawaan Django.

    Password divalidasi oleh AUTH_PASSWORD_VALIDATORS dan di-hash oleh Django
    saat form.save() dipanggil. Tidak ada penyimpanan password buatan sendiri.
    """

    email = forms.EmailField(required=False, label="Email (opsional)")

    class Meta:
        model = User
        fields = ("username", "email")

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("Username sudah dipakai.")
        return username
