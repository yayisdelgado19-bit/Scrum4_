from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import ListView, UpdateView, CreateView, DeleteView
from django.views import View
from django.contrib import messages
from django.utils.decorators import method_decorator
from functools import wraps

from .models import Administradores, Eventos, Horarios, Invitados, Recursos, TipoEvento, Usuarios
from .forms import LoginForm, RegistroForm, EditarPerfilForm, CambiarPasswordForm, GestionUsuarioForm


# ══════════════════════════════════════════════════════
#  DECORADORES DE SESION  (Pipe)
# ══════════════════════════════════════════════════════

def login_requerido(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if 'usuario_id' not in request.session:
            messages.warning(request, 'Debes iniciar sesion para continuar.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return wrapper


def solo_admin(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if 'usuario_id' not in request.session:
            return redirect('login')
        if request.session.get('usuario_rol') != 'admin':
            messages.error(request, 'No tienes permiso para acceder a esa seccion.')
            return redirect('inicio')
        return view_func(request, *args, **kwargs)
    return wrapper


def get_usuario_sesion(request):
    uid = request.session.get('usuario_id')
    if uid:
        try:
            return Usuarios.objects.get(pk=uid)
        except Usuarios.DoesNotExist:
            pass
    return None


# ══════════════════════════════════════════════════════
#  INICIO
# ══════════════════════════════════════════════════════

def inicio(request):
    return render(request, 'inicio.html')


# ══════════════════════════════════════════════════════
#  LOGIN / LOGOUT / REGISTRO  (Pipe)
# ══════════════════════════════════════════════════════

class LoginView(View):
    template_name = 'auth/login.html'

    def get(self, request):
        if 'usuario_id' in request.session:
            return self._redirigir(request)
        return render(request, self.template_name, {'form': LoginForm()})

    def post(self, request):
        form = LoginForm(request.POST)
        if form.is_valid():
            u = form.usuario
            request.session['usuario_id']     = u.pk
            request.session['usuario_nombre'] = u.nombre + ' ' + u.apellido
            request.session['usuario_rol']    = u.rol
            request.session['usuario_email']  = u.email
            messages.success(request, 'Bienvenido, ' + u.nombre + '!')
            return self._redirigir(request)
        return render(request, self.template_name, {'form': form})

    def _redirigir(self, request):
        if request.session.get('usuario_rol') == 'admin':
            return redirect('gestion_usuarios')
        return redirect('inicio')


def logout_view(request):
    request.session.flush()
    messages.info(request, 'Sesion cerrada.')
    return redirect('login')


class RegistroView(View):
    template_name = 'auth/registro.html'

    def get(self, request):
        return render(request, self.template_name, {'form': RegistroForm()})

    def post(self, request):
        form = RegistroForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cuenta creada. Ahora puedes iniciar sesion.')
            return redirect('login')
        return render(request, self.template_name, {'form': form})


# ══════════════════════════════════════════════════════
#  PERFIL PROPIO  (Pipe)
# ══════════════════════════════════════════════════════

@login_requerido
def perfil_view(request):
    return render(request, 'auth/perfil.html', {'usuario': get_usuario_sesion(request)})


@login_requerido
def editar_perfil_view(request):
    usuario = get_usuario_sesion(request)
    if request.method == 'POST':
        form = EditarPerfilForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            request.session['usuario_nombre'] = usuario.nombre + ' ' + usuario.apellido
            request.session['usuario_email']  = usuario.email
            messages.success(request, 'Perfil actualizado.')
            return redirect('perfil')
    else:
        form = EditarPerfilForm(instance=usuario)
    return render(request, 'auth/editar_perfil.html', {'form': form})


@login_requerido
def cambiar_password_view(request):
    from django.contrib.auth.hashers import check_password, make_password
    usuario = get_usuario_sesion(request)
    if request.method == 'POST':
        form = CambiarPasswordForm(request.POST)
        if form.is_valid():
            if not check_password(form.cleaned_data['password_actual'], usuario.password):
                form.add_error('password_actual', 'La contrasena actual es incorrecta.')
            else:
                usuario.password = make_password(form.cleaned_data['password_nueva'])
                usuario.save()
                messages.success(request, 'Contrasena cambiada correctamente.')
                return redirect('perfil')
    else:
        form = CambiarPasswordForm()
    return render(request, 'auth/cambiar_password.html', {'form': form})


# ══════════════════════════════════════════════════════
#  GESTION DE USUARIOS - solo Admin  (Pipe)
# ══════════════════════════════════════════════════════

@solo_admin
def gestion_usuarios_view(request):
    usuarios = Usuarios.objects.all().order_by('apellido', 'nombre')
    return render(request, 'auth/gestion_usuarios.html', {'usuarios': usuarios})


@solo_admin
def crear_usuario_admin_view(request):
    from django.contrib.auth.hashers import make_password
    if request.method == 'POST':
        form = GestionUsuarioForm(request.POST)
        password_raw = request.POST.get('password_inicial', '').strip()
        if form.is_valid():
            if not password_raw:
                form.add_error(None, 'Debes ingresar una contrasena inicial.')
            else:
                u = form.save(commit=False)
                u.password = make_password(password_raw)
                u.save()
                messages.success(request, 'Usuario ' + u.email + ' creado.')
                return redirect('gestion_usuarios')
    else:
        form = GestionUsuarioForm()
    return render(request, 'auth/crear_usuario_admin.html', {'form': form})


@solo_admin
def editar_usuario_admin_view(request, pk):
    usuario = get_object_or_404(Usuarios, pk=pk)
    if request.method == 'POST':
        form = GestionUsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            form.save()
            messages.success(request, 'Usuario ' + usuario.email + ' actualizado.')
            return redirect('gestion_usuarios')
    else:
        form = GestionUsuarioForm(instance=usuario)
    return render(request, 'auth/editar_usuario_admin.html', {'form': form, 'usuario': usuario})


@solo_admin
def toggle_estado_usuario(request, pk):
    usuario = get_object_or_404(Usuarios, pk=pk)
    usuario.estado = 'inactivo' if usuario.estado == 'activo' else 'activo'
    usuario.save()
    messages.success(request, 'Estado de ' + usuario.email + ' cambiado a ' + usuario.estado + '.')
    return redirect('gestion_usuarios')


@solo_admin
def eliminar_usuario_admin_view(request, pk):
    usuario = get_object_or_404(Usuarios, pk=pk)
    if request.method == 'POST':
        email = usuario.email
        usuario.delete()
        messages.success(request, 'Usuario ' + email + ' eliminado.')
        return redirect('gestion_usuarios')
    return render(request, 'auth/eliminar_usuario.html', {'usuario': usuario})


# ══════════════════════════════════════════════════════
#  CRUD LISTAS  (tu amigo, protegidas con login)
# ══════════════════════════════════════════════════════

@method_decorator(login_requerido, name='dispatch')
class listaAdministradoes(ListView):
    model = Administradores
    template_name = 'administradores/listaAdministradores.html'
    context_object_name = 'administradores'

@method_decorator(login_requerido, name='dispatch')
class listaEventos(ListView):
    model = Eventos
    template_name = 'eventos/listaEventos.html'
    context_object_name = 'eventos'

@method_decorator(login_requerido, name='dispatch')
class listaHorarios(ListView):
    model = Horarios
    template_name = 'horarios/listaHorarios.html'
    context_object_name = 'horarios'

@method_decorator(login_requerido, name='dispatch')
class listaInvitados(ListView):
    model = Invitados
    template_name = 'invitados/listaInvitados.html'
    context_object_name = 'invitados'

@method_decorator(login_requerido, name='dispatch')
class listaRecursos(ListView):
    model = Recursos
    template_name = 'recursos/listaRecursos.html'
    context_object_name = 'recursos'

@method_decorator(login_requerido, name='dispatch')
class listaTipoEvento(ListView):
    model = TipoEvento
    template_name = 'tipoEvento/listaTipoEvento.html'
    context_object_name = 'tipoEvento'

@method_decorator(login_requerido, name='dispatch')
class listaUsuarios(ListView):
    model = Usuarios
    template_name = 'usuarios/listaUsuarios.html'
    context_object_name = 'usuarios'


# ══════════════════════════════════════════════════════
#  CRUD CREAR  (tu amigo)
# ══════════════════════════════════════════════════════

@method_decorator(login_requerido, name='dispatch')
class createAdminitradores(CreateView):
    model = Administradores
    fields = ['nombre', 'apellido', 'telefono']
    template_name = 'administradores/crearAdministrador.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class createEventos(CreateView):
    model = Eventos
    fields = ['titulo', 'fecha', 'lugar', 'id_tipo']
    template_name = 'eventos/crearEvento.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class createHorarios(CreateView):
    model = Horarios
    fields = ['fecha', 'hora_inicio', 'hora_fin']
    template_name = 'horarios/crearHorario.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class createInvitados(CreateView):
    model = Invitados
    fields = ['nombre', 'email', 'telefono']
    template_name = 'invitados/crearInvitado.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class createRecursos(CreateView):
    model = Recursos
    fields = ['nombre', 'descripcion', 'disponibilidad']
    template_name = 'recursos/crearRecurso.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class createTipoEventos(CreateView):
    model = TipoEvento
    fields = ['nombre', 'descripcion']
    template_name = 'tipoEventos/crearTipoEvento.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class createUsuarios(CreateView):
    model = Usuarios
    fields = ['nombre', 'apellido', 'email', 'password', 'rol', 'estado']
    template_name = 'usuarios/crearUsuario.html'
    success_url = reverse_lazy('inicio')


# ══════════════════════════════════════════════════════
#  CRUD ACTUALIZAR  (tu amigo)
# ══════════════════════════════════════════════════════

@method_decorator(login_requerido, name='dispatch')
class updateAdminitradores(UpdateView):
    model = Administradores
    fields = ['nombre', 'apellido', 'telefono']
    template_name = 'administradores/crearAdministrador.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class updateEventos(UpdateView):
    model = Eventos
    fields = ['titulo', 'fecha', 'lugar', 'id_tipo']
    template_name = 'eventos/crearEvento.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class updateHorarios(UpdateView):
    model = Horarios
    fields = ['fecha', 'hora_inicio', 'hora_fin']
    template_name = 'horarios/crearHorario.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class updateInvitados(UpdateView):
    model = Invitados
    fields = ['nombre', 'email', 'telefono']
    template_name = 'invitados/crearInvitado.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class updateRecursos(UpdateView):
    model = Recursos
    fields = ['nombre', 'descripcion', 'disponibilidad']
    template_name = 'recursos/crearRecurso.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class updateTipoEventos(UpdateView):
    model = TipoEvento
    fields = ['nombre', 'descripcion']
    template_name = 'tipoEventos/crearTipoEvento.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class updateUsuarios(UpdateView):
    model = Usuarios
    fields = ['nombre', 'apellido', 'email', 'password', 'rol', 'estado']
    template_name = 'usuarios/crearUsuario.html'
    success_url = reverse_lazy('inicio')


# ══════════════════════════════════════════════════════
#  CRUD ELIMINAR  (tu amigo)
# ══════════════════════════════════════════════════════

@method_decorator(login_requerido, name='dispatch')
class deleteAdministradores(DeleteView):
    model = Administradores
    template_name = 'administradores/eliminarAdministrador.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class deleteEventos(DeleteView):
    model = Eventos
    template_name = 'eventos/eliminarEvento.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class deleteHorarios(DeleteView):
    model = Horarios
    template_name = 'horarios/eliminarHorario.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class deleteInvitados(DeleteView):
    model = Invitados
    template_name = 'invitados/eliminarInvitado.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class deleteRecursos(DeleteView):
    model = Recursos
    template_name = 'recursos/eliminarRecurso.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class deleteTipoEvento(DeleteView):
    model = TipoEvento
    template_name = 'tipoEventos/eliminarTipoEvento.html'
    success_url = reverse_lazy('inicio')

@method_decorator(login_requerido, name='dispatch')
class deleteUsuarios(DeleteView):
    model = Usuarios
    template_name = 'usuarios/eliminarUsuario.html'
    success_url = reverse_lazy('inicio')
