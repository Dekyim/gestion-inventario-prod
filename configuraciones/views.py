from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Configuracion
from .forms import ConfiguracionForm
from prestamos.views import actualizar_estados, enviar_correo_aviso

@login_required
def form_configuraciones(request):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    configuracion = Configuracion.objects.get(pk=1)
    if request.method == "GET":
        form = ConfiguracionForm(instance=configuracion)
        return render(request, "configuraciones/form_configuraciones.html", {'form': form})
    form = ConfiguracionForm(request.POST, instance=configuracion)
    if form.is_valid():
        form.save()
    return redirect('configuraciones')

@login_required
def actualizar_estados_view(request):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    actualizar_estados()
    return redirect('configuraciones')

@login_required
def enviar_correo_aviso_view(request):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    enviar_correo_aviso()
    return redirect('configuraciones')