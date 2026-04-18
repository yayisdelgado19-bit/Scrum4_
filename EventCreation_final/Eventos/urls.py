from django.urls import path
from . import views

urlpatterns = [

path('', views.inicio, name="inicio"),

# AUTH (Pipe)
path('login/', views.LoginView.as_view(), name='login'),
path('logout/', views.logout_view, name='logout'),
path('registro/', views.RegistroView.as_view(), name='registro'),
path('perfil/', views.perfil_view, name='perfil'),
path('perfil/editar/', views.editar_perfil_view, name='editar_perfil'),
path('perfil/password/', views.cambiar_password_view, name='cambiar_password'),
path('usuarios/gestion/', views.gestion_usuarios_view, name='gestion_usuarios'),
path('usuarios/gestion/crear/', views.crear_usuario_admin_view, name='crear_usuario_admin'),
path('usuarios/gestion/<int:pk>/editar/', views.editar_usuario_admin_view, name='editar_usuario_admin'),
path('usuarios/gestion/<int:pk>/estado/', views.toggle_estado_usuario, name='toggle_estado_usuario'),
path('usuarios/gestion/<int:pk>/eliminar/', views.eliminar_usuario_admin_view, name='eliminar_usuario_admin'),

# LISTA
path('administradores/', views.listaAdministradoes.as_view(), name='listaAdministradores'),
path('eventos/', views.listaEventos.as_view(), name='listaEventos'),
path('horarios/', views.listaHorarios.as_view(), name='listaHorarios'),
path('invitados/', views.listaInvitados.as_view(), name='listaInvitados'),
path('recursos/', views.listaRecursos.as_view(), name='listaRecursos'),
path('tipoEvento/', views.listaTipoEvento.as_view(), name='listaTipoEvento'),
path('usuarios/', views.listaUsuarios.as_view(), name='listaUsuarios'),

# CREAR
path('administradores/crear/', views.createAdminitradores.as_view(), name='crearAdministrador'),
path('eventos/crear/', views.createEventos.as_view(), name='crearEvento'),
path('horarios/crear/', views.createHorarios.as_view(), name='crearHorario'),
path('invitados/crear/', views.createInvitados.as_view(), name='crearInvitado'),
path('recursos/crear/', views.createRecursos.as_view(), name='crearRecurso'),
path('tipoEvento/crear/', views.createTipoEventos.as_view(), name='crearTipoEvento'),
path('usuarios/crear/', views.createUsuarios.as_view(), name='crearUsuario'),

# ACTUALIZAR
path('administradores/editar/<int:pk>/', views.updateAdminitradores.as_view(), name='editarAdministrador'),
path('eventos/editar/<int:pk>/', views.updateEventos.as_view(), name='editarEvento'),
path('horarios/editar/<int:pk>/', views.updateHorarios.as_view(), name='editarHorario'),
path('invitados/editar/<int:pk>/', views.updateInvitados.as_view(), name='editarInvitado'),
path('recursos/editar/<int:pk>/', views.updateRecursos.as_view(), name='editarRecurso'),
path('tipoEvento/editar/<int:pk>/', views.updateTipoEventos.as_view(), name='editarTipoEvento'),
path('usuarios/editar/<int:pk>/', views.updateUsuarios.as_view(), name='editarUsuario'),

# ELIMINAR
path('administradores/eliminar/<int:pk>/', views.deleteAdministradores.as_view(), name='eliminarAdministrador'),
path('eventos/eliminar/<int:pk>/', views.deleteEventos.as_view(), name='eliminarEvento'),
path('horarios/eliminar/<int:pk>/', views.deleteHorarios.as_view(), name='eliminarHorario'),
path('invitados/eliminar/<int:pk>/', views.deleteInvitados.as_view(), name='eliminarInvitado'),
path('recursos/eliminar/<int:pk>/', views.deleteRecursos.as_view(), name='eliminarRecurso'),
path('tipoEvento/eliminar/<int:pk>/', views.deleteTipoEvento.as_view(), name='eliminarTipoEvento'),
path('usuarios/eliminar/<int:pk>/', views.deleteUsuarios.as_view(), name='eliminarUsuario'),
]
