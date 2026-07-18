from django import forms
from .models import Usuario
import re

class ModelFormBase(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

class FormBase(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

class UsuarioForm(ModelFormBase):
    email = forms.EmailField(required=True)
    class Meta:
        model = Usuario
        fields = ('email', 'cedula', 'rol')

    def __init__(self, *args, **kwargs):
        rol_actual =kwargs.pop('rol_actual', None)
        super().__init__(*args, **kwargs)
        if rol_actual == 'ADMIN':
            self.fields['rol'].choices = [c for c in Usuario.Rol.choices if c[0] != 'ADMIN']
        elif rol_actual == 'ENCARGADO':
            self.fields['rol'].choices = [c for c in Usuario.Rol.choices if c[0] in ('ESTUDIANTE', 'FUNCIONARIO')]
        if self.instance and self.instance.pk:
            self.fields['cedula'].disabled = True

class PerfilForm(ModelFormBase):
    class Meta:
        model = Usuario
        fields = ('first_name', 'last_name')

class RegistroForm(ModelFormBase):
    email = forms.EmailField(required=True)
    password1 = forms.CharField(label="Contraseña", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirmar contraseña", widget=forms.PasswordInput)

    class Meta:
        model = Usuario
        fields = ('email', 'cedula', 'rol')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['rol'].choices = [c for c in Usuario.Rol.choices if c[0] in ('ESTUDIANTE', 'FUNCIONARIO')]

    def clean_email(self):
            email = self.cleaned_data.get('email')
            nombre_usuario = email.split("@")[0]
            partes = nombre_usuario.split(".")
            if not re.search(r"utec\.edu\.uy$", email) or len(partes) < 2 or not partes[0] or not partes[1]:
                raise forms.ValidationError("El correo debe ser institucional y tener el formato nombre.apellido")
            return email

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Las contraseñas no coinciden.")
        return password2

    def clean_cedula(self):
        cedula = self.cleaned_data.get('cedula')
        if Usuario.objects.filter(cedula=cedula).exists():
            raise forms.ValidationError("Ya existe una cuenta con esa cédula.")
        return cedula
    
class EditarUsuarioForm(ModelFormBase):
    class Meta:
        model = Usuario
        fields = ('first_name', 'last_name', 'rol')

    def __init__(self, *args, **kwargs):
        rol_actual = kwargs.pop('rol_actual', None)
        super().__init__(*args, **kwargs)
        if rol_actual == 'ADMIN':
            self.fields['rol'].choices = [c for c in Usuario.Rol.choices if c[0] != 'ADMIN']
        elif rol_actual == 'ENCARGADO':
            self.fields['rol'].choices = [c for c in Usuario.Rol.choices if c[0] in ('ESTUDIANTE', 'FUNCIONARIO')]


