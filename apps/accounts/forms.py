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
        # Case-insensitive duplicate check
        queryset = User.objects.filter(username__iexact=username)
        if self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise forms.ValidationError("Nama pengguna sudah dipakai.")
        return username