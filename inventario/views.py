from django.shortcuts import render, redirect
from django_datatables_view.base_datatable_view import BaseDatatableView
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden
from .models import Recurso, Kit, KitDetalle
from .forms import RecursoForm, KitForm, KitDetalleForm

@login_required
def lista_recursos(request):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    return render(request, "inventario/lista_recursos.html")

class RecursoDataTable(LoginRequiredMixin, BaseDatatableView):
    model = Recurso
    columns = ['nombre', 'stock', 'stock_minimo', 'ubicacion', 'activo', 'acciones']
    order_columns = ['nombre', 'stock', 'stock_minimo', 'ubicacion', 'activo', '']

    def get(self, request, *args, **kwargs):
        if not request.user.tiene_permiso:
            return HttpResponseForbidden("No tenés permiso de acceso.")
        return super().get(request, *args, **kwargs)

    def render_column(self, row, column):
        if column == 'activo':
            return 'Activo' if row.activo else 'Inactivo'
        if column == 'acciones':
            editar = f'<a href="/inventario/recursos/editar/{row.id}" class="text-secondary px-0"><i class="fa-solid fa-pen"></i></a>'
            estado_icono = 'fa-ban' if row.activo else 'fa-check'
            cambiar_estado = f'<button class="p-0 border-0 bg-transparent text-secondary btn-cambiar-estado" data-id="{row.id}"><i class="fa-solid {estado_icono}"></i></button>'
            return editar + cambiar_estado
        return super().render_column(row, column)
    
    def filter_queryset(self, qs):
        search = self.request.GET.get('search[value]', None)
        if search:
            qs = qs.filter(nombre__icontains=search)
        return qs

@login_required
def form_recursos(request,id=0):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    if request.method == "GET":
        if id == 0:
            form = RecursoForm()
        else:
            recurso =  Recurso.objects.get(pk=id)
            form = RecursoForm(instance=recurso)
        return render(request, "inventario/form_recursos.html", {'form': form})
    else:
        if id == 0:
            form = RecursoForm(request.POST)
        else:
            recurso = Recurso.objects.get(pk=id)
            form = RecursoForm(request.POST, instance=recurso)
        if form.is_valid():
            form.save()
        return redirect('lista_recursos')

@login_required    
def cambiar_estado_recurso(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    recurso = Recurso.objects.get(pk=id)
    recurso.activo = not recurso.activo
    recurso.save()
    return redirect('lista_recursos')

@login_required
def lista_kits(request):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    return render(request, "inventario/lista_kits.html")


class KitDataTable(LoginRequiredMixin, BaseDatatableView):
    model = Kit
    columns = ['nombre', 'descripcion', 'activo', 'acciones']
    order_columns = ['nombre', 'descripcion', 'activo', '']

    def get(self, request, *args, **kwargs):
        if not request.user.tiene_permiso:
            return HttpResponseForbidden("No tenés permiso de acceso.")
        return super().get(request, *args, **kwargs)
    
    def render_column(self, row, column):
        if column == 'activo':
            return 'Activo' if row.activo else 'Inactivo'
        if column == 'acciones':
            editar = f'<a href="/inventario/kits/editar/{row.id}" class="btn text-secondary px-0"><i class="fa-solid fa-pen"></i></a>'
            ver = f'<a href="/inventario/kits/{row.id}/recursos/" class="btn text-secondary px-0"><i class="fa-solid fa-eye"></i></a>'
            estado_icono = 'fa-ban' if row.activo else 'fa-check'
            cambiar_estado = f'<button class="btn text-secondary px-0 btn-cambiar-estado-kit" data-id="{row.id}"><i class="fa-solid {estado_icono}"></i></button>'
            return editar + ver + cambiar_estado
        return super().render_column(row, column)
    
    def filter_queryset(self, qs):
        search = self.request.GET.get('search[value]', None)
        if search:
            qs = qs.filter(nombre__icontains=search)
        return qs

@login_required
def form_kits(request,id=0):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    if request.method == "GET":
        if id == 0:
            form = KitForm()
        else:
            kit = Kit.objects.get(pk=id)
            form = KitForm(instance=kit)
        return render(request, "inventario/form_kits.html", {'form': form})
    else:
        if id == 0:
            form = KitForm(request.POST)
        else:
            kit = Kit.objects.get(pk=id)
            form = KitForm(request.POST, instance=kit)
        if form.is_valid():
            kit = form.save()
            if id == 0:
                return redirect('lista_kit_detalles',id=kit.id)
            return redirect('lista_kits')
        return render(request, "inventario/form_kits.html", {'form': form})

@login_required    
def cambiar_estado_kit(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    kit = Kit.objects.get(pk=id)
    kit.activo = not kit.activo
    kit.save()
    return redirect('lista_kits')

@login_required
def lista_kit_detalles(request,id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    kit = Kit.objects.get(pk=id)
    lista = {'kit': kit, 'lista_kit_detalles': KitDetalle.objects.filter(kit=id).order_by('recurso__nombre')}
    return render(request, "inventario/lista_kit_detalles.html",lista)

@login_required
def form_kit_detalles(request,kit_id, detalle_id=0):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    kit = Kit.objects.get(pk=kit_id)
    if request.method == "GET":
        if detalle_id == 0:
            form = KitDetalleForm()
        else:
            detalle = KitDetalle.objects.get(id=detalle_id)
            form = KitDetalleForm(instance=detalle)
        return render(request, "inventario/form_kit_detalles.html", {'form': form, 'kit':kit})
    else:
        if detalle_id == 0:
            form = KitDetalleForm(request.POST)
        else:
            detalle = KitDetalle.objects.get(id=detalle_id)
            form = KitDetalleForm(request.POST, instance=detalle)
        if form.is_valid():
            detalle = form.save(commit=False)
            existe = KitDetalle.objects.filter(kit = kit, recurso = detalle.recurso).exclude(pk=detalle_id).first()
            if existe:
                existe.cantidad += detalle.cantidad
                existe.save()
            else: 
                detalle.kit = kit
                detalle.save()
        return redirect('lista_kit_detalles', id=kit.id)
    
@login_required
def eliminar_kit_detalle(request,id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    kit_detalle = KitDetalle.objects.get(id=id)
    kit = kit_detalle.kit
    kit_detalle.delete()
    return redirect('lista_kit_detalles', id=kit.id)