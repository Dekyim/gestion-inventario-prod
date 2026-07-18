from django import forms
from .models import Recurso, Kit, KitDetalle
from usuarios.forms import ModelFormBase

class RecursoForm(ModelFormBase):
    class Meta:
        model = Recurso
        fields = ('nombre','stock', 'stock_minimo', 'ubicacion', 'cantidad_maxima_prestamo')

class KitForm(ModelFormBase):
    class Meta:
        model = Kit
        fields = ('nombre', 'descripcion')

class KitDetalleForm(ModelFormBase):
    recurso = forms.ModelChoiceField(queryset=Recurso.objects.filter(activo=True))
    class Meta:
        model = KitDetalle
        fields = ('recurso', 'cantidad')