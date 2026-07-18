from django.shortcuts import render, redirect
from django.forms import formset_factory
from collections import defaultdict
from django.db.models import Q, Sum, Count, F
from django_datatables_view.base_datatable_view import BaseDatatableView
from django.http import HttpResponseForbidden
from datetime import datetime, date
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
import csv, io
import time
from django.contrib import messages
from .models import Prestamo, PrestamoDetalle, Devolucion, DevolucionDetalle
from .forms import PrestamoForm, PrestamoDetalleForm, DevolucionDetalleForm,PrestamoDetalleEstudianteForm, ExtensionPrestamoForm
from configuraciones.models import Configuracion
from usuarios.models import Usuario
from usuarios.emails import correo_prestamo_aceptado, correo_prestamo_rechazado, correo_recordatorio_vencimiento, correo_prestamo_en_mora
from inventario.models import Recurso




@login_required
def lista_prestamos(request):
    borrar_prestamos_vacios()
    if request.user.rol not in ('ENCARGADO', 'ADMIN'):
        return HttpResponseForbidden("No tenés permiso de acceso.")
    return render(request, "prestamos/lista_prestamos.html")

class PrestamoDataTable(LoginRequiredMixin, BaseDatatableView):
    model = Prestamo
    columns = ['estudiante', 'estudiante__cedula', 'encargado', 'estado', 'fecha_retiro', 'fecha_devolucion_prevista', 'fecha_devolucion', 'acciones']
    order_columns = ['estudiante', 'estudiante__cedula', 'encargado', 'estado', 'fecha_retiro', 'fecha_devolucion_prevista', '', '']

    def get(self, request, *args, **kwargs):
        if not request.user.tiene_permiso:
            return HttpResponseForbidden("No tenés permiso de acceso.")
        return super().get(request, *args, **kwargs)
    
    def render_column(self, row, column):
        if column == 'estado':
            estado_display = row.get_estado_display()
            colores = {
                'PENDIENTE': 'warning',
                'EN_ESPERA': 'info',
                'EN_CURSO': 'primary',
                'DEVUELTO': 'success',
                'EN_MORA': 'danger',
                'RECHAZADO': 'secondary',
                'EXPIRADO': 'dark',
                'DEVOLUCION_INICIADA': 'warning',
                'DEVUELTO_IRREGULARIDAD': 'danger'
            }
            color = colores.get(row.estado, 'secondary')
            return f'<span class="badge bg-{color}">{estado_display}</span>'
        if column == 'estudiante__cedula':
            return row.estudiante.cedula
        if column == 'fecha_devolucion':
            devolucion = row.devolucion_set.first()
            return str(devolucion.fecha) if devolucion else None
        if column == 'acciones':
            ver = f'<a href="/prestamos/{row.id}/detalles/" class="text-secondary px-0"><i class="fa-solid fa-eye"></i></a>'
            devolucion = ''
            cambiar_estado = ''
            en_mora = ''
            extension = ''
            quitar_irregularidad = ''
            if row.estado == Prestamo.Estado.EN_CURSO:
                devolucion = f'<a href="/prestamos/{row.id}/devolucion/" class="text-secondary px-0"><i class="fa-solid fa-rotate-left"></i></a>'
            if row.estado == Prestamo.Estado.EN_ESPERA:
                cambiar_estado = f'<a href="/prestamos/{row.id}/prestamo_en_curso/" class="text-secondary px-0"><i class="fa-solid fa-check"></i></a>'
            if row.estado == Prestamo.Estado.EN_MORA:
                en_mora = f'<button class="p-0 border-0 bg-transparent text-secondary px-0 btn-mora" data-id="{row.id}" data-bs-toggle="modal" data-bs-target="#modalCorreo"><i class="fa-solid fa-envelope"></i></button>'
            if row.estado in (Prestamo.Estado.EN_CURSO, Prestamo.Estado.EN_MORA):
                extension = f'<button class="p-0 border-0 bg-transparent text-secondary px-0 btn-extension" data-id="{row.id}" data-fecha="{row.fecha_devolucion_prevista}" data-bs-toggle="modal" data-bs-target="#modalExtension"><i class="fa-solid fa-calendar-days"></i></button>'
            if row.estado == Prestamo.Estado.DEVUELTO_IRREGULARIDAD:
                quitar_irregularidad = f'<a href="/prestamos/{row.id}/cambiar_devuelto_correctamente/" class="text-secondary px-0"><i class="fa-solid fa-check"></i></a>'
            return ver + devolucion + cambiar_estado + en_mora + extension + quitar_irregularidad
        return super().render_column(row, column)
    ##
    def filter_queryset(self, qs):
        search = self.request.GET.get('search[value]', None)
        if search:
            qs = qs.filter(
                Q(estudiante__username__icontains=search) |
                Q(estudiante__cedula__icontains=search)
            )
        return qs
    
    def get_initial_queryset(self):
        cedula = self.request.GET.get('cedula')
        if cedula:
            return Prestamo.objects.filter(estudiante__cedula=cedula, estado__in=[Prestamo.Estado.EN_MORA, Prestamo.Estado.DEVUELTO_IRREGULARIDAD])
        return Prestamo.objects.all()



@login_required
def form_prestamos(request,id=0):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    if request.method == "GET":
        if id == 0:
            configuracion = Configuracion.objects.get(pk=1)
            form = PrestamoForm(initial={'fecha_devolucion_prevista': configuracion.fecha_devolucion_prevista})
        else:
            prestamo = Prestamo.objects.get(pk=id)
            form = PrestamoForm(instance=prestamo)
        return render(request, "prestamos/form_prestamos.html", {'form': form})
    else:
        if id == 0:
            form = PrestamoForm(request.POST)
        else:
            prestamo = Prestamo.objects.get(pk=id)
            form = PrestamoForm(request.POST, instance=prestamo)
        if form.is_valid():
            prestamo = form.save(commit=False)
            prestamo.encargado = request.user
            prestamo.save()
            return redirect('nuevo_prestamo_detalle', id=prestamo.id)
        return render(request, "prestamos/form_prestamos.html", {'form': form})

@login_required
def lista_prestamo_detalles(request,id):
    prestamo = Prestamo.objects.get(pk=id)
    
    if request.user.rol not in ('ENCARGADO', 'ADMIN') and prestamo.estudiante != request.user:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    
    devolucion = prestamo.devolucion_set.first()
    
    devoluciones_por_recurso = {}
    if devolucion:
        for detalle in devolucion.devoluciondetalle_set.all():
            devoluciones_por_recurso[detalle.recurso_id] = detalle
    
    detalles = []
    for prestamo_detalle in PrestamoDetalle.objects.filter(prestamo=id):
        devolucion_detalle = devoluciones_por_recurso.get(prestamo_detalle.recurso_id)
        if devolucion_detalle:
            cantidad_devuelta = devolucion_detalle.cantidad_devuelta
            observaciones = devolucion_detalle.observaciones
        else:
            cantidad_devuelta = None
            observaciones = ''
        detalles.append({
            'recurso': prestamo_detalle.recurso,
            'kit': prestamo_detalle.kit,
            'cantidad': prestamo_detalle.cantidad,
            'cantidad_devuelta': cantidad_devuelta,
            'observaciones': observaciones
        })

    return render(request, "prestamos/lista_prestamo_detalles.html", {'prestamo': prestamo, 'detalles': detalles})

PrestamoDetalleFormSet = formset_factory(PrestamoDetalleForm, extra=1)

@login_required
def form_prestamo_detalle(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    if request.method == "GET":
        formset = PrestamoDetalleFormSet()
        return render(request, "prestamos/form_prestamo_detalles.html", {'formset': formset, 'prestamo': prestamo})
    else:
        formset = PrestamoDetalleFormSet(request.POST)
        if formset.is_valid():
            stock_necesario = defaultdict(int)
            for form in formset:
                if form.cleaned_data:
                    tipo = form.cleaned_data['tipo']
                    if tipo == 'recurso':
                        recurso = form.cleaned_data.get('recurso')
                        cantidad = form.cleaned_data.get('cantidad')
                        if recurso and cantidad:
                            stock_necesario[recurso]+= cantidad
                    else:
                        for kit_detalle in form.cleaned_data['kit'].kitdetalle_set.all():
                            stock_necesario[kit_detalle.recurso] += kit_detalle.cantidad
            for recurso, cantidad in stock_necesario.items():
                if recurso.stock - cantidad < 0:
                    formset.forms[0].add_error(None, f"No hay stock suficiente de {recurso}")
                    return render(request, "prestamos/form_prestamo_detalles.html", {'formset': formset, 'prestamo': prestamo})
            for form in formset:
                if form.cleaned_data:
                    tipo = form.cleaned_data['tipo']
                    if tipo == 'recurso':
                        recurso = form.cleaned_data.get('recurso')
                        cantidad = form.cleaned_data.get('cantidad')
                        if recurso and cantidad:
                            existe = PrestamoDetalle.objects.filter(prestamo=prestamo, recurso=recurso).first()
                            if existe:
                                existe.cantidad += cantidad
                                existe.save()
                            else:
                                PrestamoDetalle(prestamo=prestamo, recurso=recurso, cantidad=cantidad).save()     
                        
                    else:
                        for kit_detalle in form.cleaned_data['kit'].kitdetalle_set.all():
                            if not kit_detalle.recurso.activo:
                                continue
                            existe = PrestamoDetalle.objects.filter(prestamo=prestamo, recurso=kit_detalle.recurso).first()
                            if existe:
                                existe.cantidad += kit_detalle.cantidad
                                existe.save()
                            else:
                                PrestamoDetalle(prestamo=prestamo, recurso=kit_detalle.recurso, cantidad=kit_detalle.cantidad, kit=form.cleaned_data['kit']).save()
            for recurso, cantidad in stock_necesario.items():
                recurso.stock -= cantidad
                recurso.save()                
            if not prestamo.prestamodetalle_set.exists():
                prestamo.delete()
                return redirect('lista_prestamos')
            return redirect('lista_prestamo_detalles', id=prestamo.id)
        return render(request, "prestamos/form_prestamo_detalles.html", {'formset': formset, 'prestamo': prestamo})     

DevolucionDetalleFormSet = formset_factory(DevolucionDetalleForm, extra=0)

@login_required
def form_devolucion(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    detalles = prestamo.prestamodetalle_set.all()

    if request.method == "GET":
        inicial = [{'recurso': devolucion_detalle.recurso, 'cantidad_devuelta':devolucion_detalle.cantidad} for devolucion_detalle in detalles]
        formset = DevolucionDetalleFormSet(initial=inicial)
        return render(request, "prestamos/form_devolucion.html", {'formset': formset, 'prestamo': prestamo})
    else:
        formset = DevolucionDetalleFormSet(request.POST, initial=[{'recurso':devolucion_detalle.recurso, 'cantidad_devuelta':devolucion_detalle.cantidad} for devolucion_detalle in detalles])
        if formset.is_valid():
            devolucion = Devolucion(prestamo=prestamo)
            devolucion.save()
            for form in formset:
                recurso = form.cleaned_data['recurso']
                cantidad_devuelta = form.cleaned_data['cantidad_devuelta']
                observaciones = form.cleaned_data['observaciones']
                DevolucionDetalle(devolucion=devolucion, recurso=recurso, cantidad_devuelta=cantidad_devuelta, observaciones=observaciones).save()
                recurso.stock += cantidad_devuelta
                recurso.save()
            prestamo.estado = Prestamo.Estado.DEVOLUCION_INICIADA
            prestamo.save()
            return redirect('lista_prestamos')
        return render(request, "prestamos/form_devolucion.html", {'formset':formset, 'prestamo':prestamo})

@login_required
def lista_prestamos_estudiante(request):
    borrar_prestamos_vacios()
    lista = {'lista_prestamos': Prestamo.objects.filter(estudiante=request.user)}
    return render(request, "prestamos/lista_prestamos_estudiante.html",lista)

@login_required
def crear_prestamo_estudiante(request):
    prestamo = Prestamo.objects.create(
        estudiante=request.user,
        fecha_devolucion_prevista=Configuracion.objects.get(pk=1).fecha_devolucion_prevista,
        estado=Prestamo.Estado.PENDIENTE
    )
    return redirect('nuevo_prestamo_detalle_estudiante', id=prestamo.id)
    
PrestamoDetalleEstudianteFormSet = formset_factory(PrestamoDetalleEstudianteForm, extra=1)

@login_required
def form_prestamo_detalle_estudiante(request, id):
    prestamo = Prestamo.objects.get(pk=id)
    if prestamo.estudiante != request.user:
        return HttpResponseForbidden("No se puede acceder a prestamos de otro estudiante.")
    
    if prestamo.prestamodetalle_set.exists():
        return redirect('lista_prestamos_estudiante')
    
    if request.method == "GET":
        formset = PrestamoDetalleEstudianteFormSet()
        return render(request, "prestamos/form_prestamo_detalles_estudiante.html", {'formset': formset, 'prestamo': prestamo})
    else:
        formset = PrestamoDetalleEstudianteFormSet(request.POST)
        if formset.is_valid():
            stock_necesario = defaultdict(int)
            for form in formset:
                if form.cleaned_data:
                    recurso = form.cleaned_data.get('recurso')
                    cantidad = form.cleaned_data.get('cantidad')
                    if recurso and cantidad:
                        stock_necesario[recurso]+= cantidad
            for recurso, cantidad in stock_necesario.items():
                if recurso.stock - cantidad < 0:
                    formset.forms[0].add_error(None, f"No hay stock suficiente de {recurso}")
                    return render(request, "prestamos/form_prestamo_detalles_estudiante.html", {'formset': formset, 'prestamo': prestamo})
            for form in formset:
                if form.cleaned_data:
                    recurso = form.cleaned_data.get('recurso')
                    cantidad = form.cleaned_data.get('cantidad')
                    if recurso and cantidad:
                        existe = PrestamoDetalle.objects.filter(prestamo=prestamo, recurso=recurso).first()
                        if existe:
                            existe.cantidad += cantidad
                            existe.save()
                        else:
                            PrestamoDetalle(prestamo=prestamo, recurso=recurso, cantidad=cantidad).save()     
                                       
            return redirect('lista_prestamo_detalles', id=prestamo.id)
        return render(request, "prestamos/form_prestamo_detalles_estudiante.html", {'formset': formset, 'prestamo': prestamo})

@login_required
def confirmar_prestamo(request, id):
    prestamo = Prestamo.objects.get(pk=id)
    if prestamo.estudiante != request.user:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo.estado = Prestamo.Estado.EN_CURSO
    prestamo.fecha_retiro = datetime.now()
    prestamo.save()
    return redirect('lista_prestamos_estudiante')

@login_required
def aceptar_prestamo(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    
    for detalle in prestamo.prestamodetalle_set.all():
        if detalle.recurso.stock - detalle.cantidad < 0:
            messages.error(request, f"No hay stock suficiente de {detalle.recurso}")
            return redirect('lista_prestamos')
    
    for detalle in prestamo.prestamodetalle_set.all():
        detalle.recurso.stock -= detalle.cantidad
        detalle.recurso.save()
    
    prestamo.encargado = request.user
    prestamo.estado = Prestamo.Estado.EN_ESPERA
    prestamo.save()
    correo_prestamo_aceptado(prestamo)
    return redirect('lista_prestamos')

@login_required
def rechazar_prestamo(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    prestamo.estado = Prestamo.Estado.RECHAZADO
    prestamo.save()
    correo_prestamo_rechazado(prestamo)
    return redirect('lista_prestamos')

@login_required
def volver_atras_prestamo(request, id):
    prestamo = Prestamo.objects.get(pk=id)
    if not request.user.tiene_permiso and prestamo.estudiante != request.user:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    if not prestamo.prestamodetalle_set.exists():
        prestamo.delete()
        if request.user.rol == 'ESTUDIANTE':
            return redirect('lista_prestamos_estudiante')
        return redirect('lista_prestamos')
    if request.user.rol == 'ESTUDIANTE':
        return redirect('lista_prestamos_estudiante')
    return redirect('lista_prestamos')

def borrar_prestamos_vacios():
    Prestamo.objects.filter(estado__in=[Prestamo.Estado.PENDIENTE, Prestamo.Estado.EN_ESPERA]).exclude(prestamodetalle__isnull=False).delete()


def actualizar_estados():
    Prestamo.objects.filter(estado=Prestamo.Estado.EN_CURSO, fecha_devolucion_prevista__lt=date.today()).update(estado=Prestamo.Estado.EN_MORA)
    Prestamo.objects.filter(estado__in=[Prestamo.Estado.PENDIENTE, Prestamo.Estado.EN_ESPERA],fecha_devolucion_prevista__lt=date.today()).update(estado=Prestamo.Estado.EXPIRADO)

@login_required
def puede_dar_examen(request):
    if not (request.user.tiene_permiso or request.user.rol == "FUNCIONARIO"):
        return HttpResponseForbidden("No tenés permiso de acceso.")
    inicio = time.time()
    resultados = []

    if request.method == 'GET' and request.GET.get('cedula'):
        cedula = request.GET.get('cedula')
        usuario = Usuario.objects.filter(cedula= cedula).first()
        if usuario:
            autorizado = not Prestamo.objects.filter(estado__in=[Prestamo.Estado.EN_MORA, Prestamo.Estado.DEVUELTO_IRREGULARIDAD], estudiante=usuario).exists()
            resultados.append({'nombre': usuario.get_full_name(), 'cedula': cedula, 'autorizado': autorizado})
        else:
            resultados.append({'nombre': 'No encontrado', 'cedula': cedula, 'autorizado': False})
    if request.method == 'POST' and request.FILES.get('csv'):
        archivo = request.FILES['csv']
        archivo_decodificado = archivo.read().decode('utf-8')
        estudiantes = csv.reader(io.StringIO(archivo_decodificado))

        for estudiante in estudiantes:
            if estudiante:
                cedula = estudiante[0].strip()
                usuario = Usuario.objects.filter(cedula= cedula).first()
                if usuario:
                    autorizado = not Prestamo.objects.filter(estado__in=[Prestamo.Estado.EN_MORA, Prestamo.Estado.DEVUELTO_IRREGULARIDAD], estudiante=usuario).exists()
                    resultados.append({'nombre': usuario.get_full_name(), 'cedula': cedula, 'autorizado': autorizado})
                else:
                    resultados.append({'nombre': 'No encontrado', 'cedula': cedula, 'autorizado': False})
    fin = time.time()
    print(f"Tiempo: {fin - inicio} segundos")
    return render(request, "prestamos/puede_dar_examen.html", {'resultados': resultados})

def enviar_correo_aviso():
    prestamos_en_curso = Prestamo.objects.filter(estado=Prestamo.Estado.EN_CURSO)
    for prestamo in prestamos_en_curso:
        if (prestamo.fecha_devolucion_prevista - date.today()).days < Configuracion.objects.get(pk=1).dias_aviso and not prestamo.correo_enviado:
            prestamo.correo_enviado = True
            prestamo.save()
            correo_recordatorio_vencimiento(prestamo)

@login_required
def dashboard(request):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    
    recursos_mas_prestados = list(PrestamoDetalle.objects.values('recurso__nombre').annotate(total=Sum('cantidad')).order_by('-total')[:10])
    stock_bajo = Recurso.objects.filter(stock__lte=F('stock_minimo'))
    estudiantes_en_mora_o_prestamos_irregulares = list(Prestamo.objects.filter(estado__in=[Prestamo.Estado.EN_MORA, Prestamo.Estado.DEVUELTO_IRREGULARIDAD]).values('estudiante__username', 'estudiante__cedula').annotate(total=Count('id')).order_by('-total')[:10])

    return render(request, 'prestamos/dashboard.html', {'recursos_mas_prestados': recursos_mas_prestados, 'stock_bajo': stock_bajo, 'estudiantes_en_mora_o_prestamos_irregulares': estudiantes_en_mora_o_prestamos_irregulares})

@login_required
def prestamo_en_curso(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    prestamo.estado = Prestamo.Estado.EN_CURSO
    prestamo.fecha_retiro = datetime.now()
    prestamo.save()
    return redirect('lista_prestamos')

@login_required
def enviar_correo_prestamo_en_mora(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    if prestamo.estado == Prestamo.Estado.EN_MORA:
        correo_prestamo_en_mora(prestamo)
    return redirect('lista_prestamos')

@login_required
def extension_prestamo(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    form = ExtensionPrestamoForm(request.POST, instance=prestamo)
    if form.is_valid():
        prestamo = form.save(commit=False)
        prestamo.encargado = request.user
        prestamo.estado = Prestamo.Estado.EN_CURSO
        prestamo.save()
    return redirect('lista_prestamos')

@login_required
def devuelto_correctamente(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    prestamo.estado = Prestamo.Estado.DEVUELTO
    prestamo.save()
    return redirect('lista_prestamos')

@login_required
def devuelto_con_irregularidad(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    prestamo.estado = Prestamo.Estado.DEVUELTO_IRREGULARIDAD
    prestamo.save()
    return redirect('lista_prestamos')

@login_required
def cambiar_devuelto_correctamente(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    prestamo = Prestamo.objects.get(pk=id)
    prestamo.estado = Prestamo.Estado.DEVUELTO
    prestamo.save()
    return redirect('lista_prestamos')