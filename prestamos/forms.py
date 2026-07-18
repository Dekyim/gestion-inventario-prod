from django import forms
from datetime import date
from .models import Prestamo, DevolucionDetalle
from inventario.models import Recurso, Kit
from usuarios.forms import ModelFormBase, FormBase

class PrestamoForm(ModelFormBase):
    fecha_devolucion_prevista = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))
    class Meta:
        model = Prestamo
        fields = ('estudiante','fecha_devolucion_prevista')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['fecha_devolucion_prevista'].widget.attrs['min'] = date.today().isoformat()

    def clean_fecha_devolucion_prevista(self):
        fecha = self.cleaned_data['fecha_devolucion_prevista']
        if fecha < date.today():
            raise forms.ValidationError("La fecha no puede ser anterior a hoy")
        return fecha

class PrestamoDetalleForm(FormBase):
    tipo_form = [('recurso', 'Recurso'), ('kit', 'Kit')]
    tipo = forms.ChoiceField(choices=tipo_form)
    recurso = forms.ModelChoiceField(queryset=Recurso.objects.filter(activo=True, stock__gt=0), required= False)
    kit = forms.ModelChoiceField(queryset=Kit.objects.filter(activo=True), required=False)
    cantidad = forms.IntegerField(min_value=1, required=False)

class DevolucionDetalleForm(ModelFormBase):
    class Meta:
        model = DevolucionDetalle
        fields = ('recurso','observaciones','cantidad_devuelta')
    
    def __init__(self, *args, **kwargs):
        initial = kwargs.get('initial', {})
        super().__init__(*args, **kwargs)
        self.fields["recurso"].disabled = True
        if 'cantidad_devuelta' in initial:
            self.fields['cantidad_devuelta'].widget.attrs['max'] = initial['cantidad_devuelta']
    
    def clean_cantidad_devuelta(self):
        cantidad = self.cleaned_data['cantidad_devuelta']
        maximo = self.initial.get('cantidad_devuelta')
        if cantidad > maximo:
            raise forms.ValidationError(f"No se puede devolver más de {maximo}")
        return cantidad
    
class PrestamoEstudianteForm(ModelFormBase):
    class Meta:
        model = Prestamo
        fields = ()

class PrestamoDetalleEstudianteForm(FormBase):
    recurso = forms.ModelChoiceField(queryset=Recurso.objects.filter(activo=True, stock__gt=0), required= False)
    cantidad = forms.IntegerField(min_value=1, required=False)
    def clean(self):
        cleaned_data = super().clean()
        recurso = cleaned_data.get('recurso')
        cantidad = cleaned_data.get('cantidad')
        if recurso and cantidad:
            if recurso.cantidad_maxima_prestamo and cantidad > recurso.cantidad_maxima_prestamo:
                raise forms.ValidationError(f"La cantidad máxima para este recurso es {recurso.cantidad_maxima_prestamo}")
            if cantidad > recurso.stock:
                raise forms.ValidationError(f"No hay suficiente stock ({recurso.stock} disponibles)")
        return cleaned_data

class ExtensionPrestamoForm(ModelFormBase):
    fecha_devolucion_prevista = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'))

    class Meta:
        model= Prestamo
        fields = {'fecha_devolucion_prevista'}