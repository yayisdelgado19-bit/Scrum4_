# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Administradores(models.Model):
    id_admin = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=50)
    telefono = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'administradores'


class Eventos(models.Model):
    id_evento = models.AutoField(primary_key=True)
    titulo = models.CharField(max_length=100)
    fecha = models.DateField()
    lugar = models.CharField(max_length=100)
    id_tipo = models.ForeignKey('TipoEvento', models.DO_NOTHING, db_column='id_tipo')
 
    class Meta:
        managed = False
        db_table = 'eventos'


class Horarios(models.Model):
    id_horario = models.AutoField(primary_key=True)
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()

    class Meta:
        managed = False
        db_table = 'horarios'


class Invitados(models.Model):
    id_invitado = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=60)
    email = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'invitados'


class Recursos(models.Model):
    id_recurso = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.CharField(max_length=255)
    disponibilidad = models.CharField(max_length=30)

    class Meta:
        managed = False
        db_table = 'recursos'


class TipoEvento(models.Model):
    id_tipo = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50)
    descripcion = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tipo_evento'


class Usuarios(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50)
    apellido = models.CharField(max_length=50)
    email = models.CharField(unique=True, max_length=100)
    password = models.CharField(max_length=255)
    rol = models.CharField(max_length=30)
    estado = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'usuarios'
