from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponseForbidden
from django.contrib.auth.forms import PasswordChangeForm
from django_datatables_view.base_datatable_view import BaseDatatableView
from django.db.models import Q
from django.contrib import messages
from .models import Usuario
from .forms import UsuarioForm, PerfilForm, RegistroForm, EditarUsuarioForm
from .emails import correo_bienvenida, correo_solicitud_aprobada


def login_view(request):
    if request.method == "POST":
        nombre_usuario = request.POST['username']
        contrasenia = request.POST['password']
        usuario = authenticate(request, username = nombre_usuario, password = contrasenia)
        if usuario is not None:
            login(request, usuario)
            return redirect('index')
        else:
            messages.error(request, "Ocurrió un error. Intentá de nuevo")
            return redirect('login')
    return render (request, 'usuarios/login.html', {})

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

def registro_view(request):
    if request.method == "GET":
        form = RegistroForm()
    else:
        form = RegistroForm(request.POST)
        if form.is_valid():
            correo = form.cleaned_data['email']
            nombre_usuario = correo.split("@")[0]
            nombre_usuario_split = nombre_usuario.split(".")
            nombre = nombre_usuario_split[0].title()
            apellido = nombre_usuario_split[1].title()
            usuario = Usuario.objects.create_user(
                username=nombre_usuario,
                email=correo,
                password=form.cleaned_data['password1'],
                first_name=nombre,
                last_name=apellido,
                cedula=form.cleaned_data['cedula'],
                rol=form.cleaned_data['rol'],
            )
            usuario.is_active = False
            usuario.estado_solicitud = Usuario.EstadoSolicitud.PENDIENTE
            usuario.save()
            messages.success(request, "Tu solicitud fue enviada. En caso de ser aprobada, te notificaremos por correo.")
            return redirect('login')
    return render(request, 'usuarios/registro.html', {'form': form})

@login_required
def index (request):
    if request.user.rol == 'ESTUDIANTE':
        return redirect('lista_prestamos_estudiante')
    elif request.user.rol == 'FUNCIONARIO':
        return redirect('puede_dar_examen')
    return redirect('dashboard')

@login_required
def lista_usuarios(request):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    return render(request, "usuarios/lista_usuarios.html")

class UsuarioDataTable(LoginRequiredMixin, BaseDatatableView):
    model = Usuario
    columns = ['username', 'cedula', 'email', 'rol', 'is_active', 'acciones']
    order_columns = ['username', 'cedula', 'email', 'rol', 'is_active', '']

    def get(self, request, *args, **kwargs):
        if not request.user.tiene_permiso:
            return HttpResponseForbidden("No tenés permiso de acceso.")
        return super().get(request, *args, **kwargs)

    def render_column(self, row, column):
        if column == 'is_active':
            return 'Activo' if row.is_active else 'Inactivo'
        if column == 'acciones':
            editar = f'<a href="/usuarios/editar/{row.id}/" class="text-secondary px-0"><i class="fa-solid fa-pen"></i></a>'
            estado_icono = 'fa-ban' if row.is_active else 'fa-check'
            cambiar_estado = f'<button class="p-0 border-0 bg-transparent text-secondary px-0 btn-cambiar-estado-usuario" data-id="{row.id}"><i class="fa-solid {estado_icono}"></i></button>'
            if self.request.user.rol == 'ADMIN':
                return editar + cambiar_estado
            return cambiar_estado
        
        return super().render_column(row, column)
    
    def filter_queryset(self, qs):
        search = self.request.GET.get('search[value]', None)
        if search:
            qs = qs.filter(
                Q(username__icontains=search) |
                Q(cedula__icontains=search)
            )
        return qs

@login_required    
def form_usuarios(request, id=0):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    if request.method == "GET":
        if id == 0:
            form = UsuarioForm(rol_actual=request.user.rol)
            return render(request, "usuarios/form_usuarios.html", {'form': form, 'editando': False})
        else:
            usuario = Usuario.objects.get(pk=id)
            form = EditarUsuarioForm(instance=usuario, rol_actual=request.user.rol)
            return render(request, "usuarios/form_usuarios.html", {'form': form, 'editando': True, 'usuario': usuario})
    else:
        if id == 0:
            form = UsuarioForm(request.POST, rol_actual=request.user.rol)
            if form.is_valid():
                correo = form.cleaned_data['email']
                nombre_usuario = correo.split("@")[0]
                nombre_usuario_split = nombre_usuario.split(".")
                nombre = nombre_usuario_split[0].title()
                apellido = nombre_usuario_split[1].title()
                cedula = form.cleaned_data['cedula']
                rol = form.cleaned_data['rol']
                usuario = Usuario.objects.create_user(
                    username=nombre_usuario,
                    email=correo,
                    password=cedula,
                    first_name=nombre,
                    last_name=apellido,
                    cedula=cedula,
                    rol=rol
                )
                correo_bienvenida(usuario)
        else:
            usuario = Usuario.objects.get(pk=id)
            form = EditarUsuarioForm(request.POST, instance=usuario, rol_actual=request.user.rol)
            if form.is_valid():
                form.save()
        return redirect('lista_usuarios')
    
@login_required
def solicitudes_pendientes(request):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    solicitudes = Usuario.objects.filter(estado_solicitud=Usuario.EstadoSolicitud.PENDIENTE)
    return render(request, "usuarios/solicitudes_pendientes.html", {'solicitudes': solicitudes})

@login_required    
def cambiar_estado_usuario(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    usuario = Usuario.objects.get(pk=id)
    usuario.is_active = not usuario.is_active
    usuario.save()
    return redirect('lista_usuarios')

@login_required
def aprobar_solicitud(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    usuario = Usuario.objects.get(pk=id)
    usuario.is_active = True
    usuario.estado_solicitud = Usuario.EstadoSolicitud.APROBADA
    usuario.save()
    correo_solicitud_aprobada(usuario)
    return redirect('solicitudes_pendientes')

@login_required
def rechazar_solicitud(request, id):
    if not request.user.tiene_permiso:
        return HttpResponseForbidden("No tenés permiso de acceso.")
    usuario = Usuario.objects.get(pk=id)
    usuario.is_active = False
    usuario.estado_solicitud = Usuario.EstadoSolicitud.RECHAZADA
    usuario.save()
    return redirect('solicitudes_pendientes')

@login_required
def perfil(request):
    form_perfil = PerfilForm(instance=request.user)
    form_contrasenia = PasswordChangeForm(request.user)

    for field in form_contrasenia.fields.values():
        field.widget.attrs['class'] = "form-control"

    if request.method == "POST":
        if 'guardar_perfil' in request.POST:
            form_perfil = PerfilForm(request.POST, instance=request.user)
            if form_perfil.is_valid():
                form_perfil.save()
                return redirect('perfil')
        elif 'cambiar_contrasenia' in request.POST:
            form_contrasenia = PasswordChangeForm(request.user, request.POST)
            for field in form_contrasenia.fields.values():
                field.widget.attrs['class'] = "form-control"
            if form_contrasenia.is_valid():
                usuario = form_contrasenia.save()
                update_session_auth_hash(request, usuario)
                messages.success(request, 'Contraseña cambiada correctamente')
                return redirect('perfil')
            else:
                if form_contrasenia.errors.get('old_password'):
                    messages.error(request, 'La contraseña actual es incorrecta')
                elif form_contrasenia.errors.get('new_password2'):
                    messages.error(request, 'Las contraseñas nuevas no coinciden')
    
    return render(request, 'usuarios/perfil.html', {'form_perfil': form_perfil, 'form_contrasenia': form_contrasenia})

