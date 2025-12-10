from django.db import models

class TimestampModel(models.Model):
    """
    Un modelo base abstracto que proporciona campos de auditoría para otros modelos.
    """
    fecha_creacion = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Fecha de creación"
    )
    fecha_actualizacion = models.DateTimeField(
        auto_now=True,
        verbose_name="Fecha de actualización"
    )

    class Meta:
        abstract = True