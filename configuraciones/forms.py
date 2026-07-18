from django import forms
from .models import Configuracion
from usuarios.forms import ModelFormBase

class ConfiguracionForm(ModelFormBase):
    fecha_devolucion_prevista = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    class Meta:
        model = Configuracion
        fields = ('fecha_devolucion_prevista', 'dias_aviso')

