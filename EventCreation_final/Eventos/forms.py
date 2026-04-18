from django import forms
from django.core.exceptions import ValidationError
from .models import Usuarios


class LoginForm(forms.Form):
    email = forms.EmailField(
        label='Correo',
        widget=forms.EmailInput(attrs={
            'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400',
            'placeholder': 'correo@ejemplo.com',
        })
    )
    password = forms.CharField(
        label='Contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400',
            'placeholder': 'Contraseña',
        })
    )

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')

        if email and password:
            try:
                usuario = Usuarios.objects.get(email=email)
            except Usuarios.DoesNotExist:
                raise ValidationError('Correo o contraseña incorrectos.')

            from django.contrib.auth.hashers import check_password
            if not check_password(password, usuario.password):
                raise ValidationError('Correo o contraseña incorrectos.')

            if usuario.estado.lower() != 'activo':
                raise ValidationError('Tu cuenta está inactiva. Contacta al administrador.')

            self.usuario = usuario
        return cleaned_data


class RegistroForm(forms.ModelForm):
    password1 = forms.CharField(
        label='Contraseña',
        min_length=8,
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400',
            'placeholder': 'Mínimo 8 caracteres',
        })
    )
    password2 = forms.CharField(
        label='Confirmar contraseña',
        widget=forms.PasswordInput(attrs={
            'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400',
            'placeholder': 'Repite la contraseña',
        })
    )

    class Meta:
        model = Usuarios
        fields = ['nombre', 'apellido', 'email']
        widgets = {
            'nombre':   forms.TextInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400', 'placeholder': 'Nombre'}),
            'apellido': forms.TextInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400', 'placeholder': 'Apellido'}),
            'email':    forms.EmailInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400', 'placeholder': 'correo@ejemplo.com'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Usuarios.objects.filter(email=email).exists():
            raise ValidationError('Este correo ya está registrado.')
        return email

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('password1') != cleaned_data.get('password2'):
            raise ValidationError('Las contraseñas no coinciden.')
        return cleaned_data

    def save(self, commit=True):
        from django.contrib.auth.hashers import make_password
        usuario = super().save(commit=False)
        usuario.password = make_password(self.cleaned_data['password1'])
        usuario.rol = 'usuario'
        usuario.estado = 'activo'
        if commit:
            usuario.save()
        return usuario


class EditarPerfilForm(forms.ModelForm):
    class Meta:
        model = Usuarios
        fields = ['nombre', 'apellido', 'email']
        widgets = {
            'nombre':   forms.TextInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'}),
            'apellido': forms.TextInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'}),
            'email':    forms.EmailInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'}),
        }

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Usuarios.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError('Este correo ya está en uso.')
        return email


class CambiarPasswordForm(forms.Form):
    password_actual = forms.CharField(
        label='Contraseña actual',
        widget=forms.PasswordInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'})
    )
    password_nueva = forms.CharField(
        label='Nueva contraseña',
        min_length=8,
        widget=forms.PasswordInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'})
    )
    password_confirmacion = forms.CharField(
        label='Confirmar nueva contraseña',
        widget=forms.PasswordInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'})
    )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('password_nueva') != cleaned_data.get('password_confirmacion'):
            raise ValidationError('Las contraseñas nuevas no coinciden.')
        return cleaned_data


class GestionUsuarioForm(forms.ModelForm):
    ROL_CHOICES = [('admin', 'Admin'), ('usuario', 'Usuario')]
    ESTADO_CHOICES = [('activo', 'Activo'), ('inactivo', 'Inactivo')]

    rol = forms.ChoiceField(
        choices=ROL_CHOICES,
        widget=forms.Select(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'})
    )
    estado = forms.ChoiceField(
        choices=ESTADO_CHOICES,
        widget=forms.Select(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'})
    )

    class Meta:
        model = Usuarios
        fields = ['nombre', 'apellido', 'email', 'rol', 'estado']
        widgets = {
            'nombre':   forms.TextInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'}),
            'apellido': forms.TextInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'}),
            'email':    forms.EmailInput(attrs={'class': 'w-full px-4 py-3 bg-gray-800 border border-gray-700 rounded-md text-white focus:outline-none focus:ring-2 focus:ring-yellow-400'}),
        }
