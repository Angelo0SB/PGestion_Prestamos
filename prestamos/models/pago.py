import uuid
from decimal import Decimal, ROUND_HALF_UP
from django.db import models
from django.conf import settings 
from django.utils import timezone
from django.db import transaction
from .detalle_pago import DetallePago
from core.models import TimestampModel
from .metodo_pago import MetodoPago

class Pago(TimestampModel):
    """
    Registra un evento de pago realizado por un cliente para un préstamo.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    prestamo = models.ForeignKey(
        'prestamos.Préstamo',
        on_delete=models.PROTECT, 
        related_name="pagos",
        verbose_name="Préstamo Asociado"
    )
    monto_pagado = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="Monto Pagado"
    )
    fecha_pago = models.DateTimeField(
        default=timezone.now,
        verbose_name="Fecha y Hora del Pago"
    )
    metodo_pago = models.ForeignKey(
        MetodoPago,
        on_delete=models.PROTECT, 
        verbose_name="Método de Pago"
    )
    referencia = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        verbose_name="Referencia (Nro. Operación)"
    )
    # Quién registro el pago
    registrado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True, 
        related_name='pagos_registrados',
        verbose_name="Registrado por"
    )

    distribuido = models.BooleanField(default=False, editable=False)

    def __str__(self):
        prestamo_id_corto = str(self.prestamo_id)[:8] if self.prestamo_id else 'N/A'
        pago_id_corto = str(self.id)[:8]
        return f"Pago ...{pago_id_corto} de {self.monto_pagado} (Préstamo: ...{prestamo_id_corto})"

    @transaction.atomic 
    def save(self, *args, **kwargs):
        """
        Sobrescribe save para distribuir el monto pagado entre las cuotas
        pendientes del préstamo asociado, solo al crear un nuevo pago.
        """

        es_nuevo_y_no_distribuido = not hasattr(self, 'fecha_creacion') or self.fecha_creacion is None

        super().save(*args, **kwargs)

        if es_nuevo_y_no_distribuido:
            monto_a_distribuir = self.monto_pagado
            prestamo_asociado = self.prestamo 

            if not prestamo_asociado:

                return 
            
            from .plan_pago import PlanPago
            from datetime import date
            from dateutil.relativedelta import relativedelta

            fecha_pago_date = self.fecha_pago.date() if hasattr(self.fecha_pago, 'date') else self.fecha_pago

            cuotas_ids = getattr(self, '_cuotas_ids', None) or kwargs.get('cuotas_ids', None)
            if cuotas_ids:
                cuotas_pendientes = PlanPago.objects.filter(
                    prestamo=prestamo_asociado,
                    id__in=cuotas_ids,
                    estado__in=['Pendiente', 'Vencida', 'Pagada Parcialmente']
                ).order_by('numero_cuota')
            else:
                cuotas_pendientes = PlanPago.objects.filter(
                    prestamo=prestamo_asociado,
                    estado__in=['Pendiente', 'Vencida', 'Pagada Parcialmente']
                ).order_by('numero_cuota')

            monto_real_necesario = Decimal('0.00')
            
            for cuota in cuotas_pendientes:
                saldo_cuota_temp = cuota.saldo_pendiente
                if saldo_cuota_temp <= Decimal('0.00'):
                    continue
                    
                # Verificar si será anticipado
                es_pago_anticipado = fecha_pago_date < cuota.fecha_vencimiento
                
                if es_pago_anticipado and cuota.monto_interes > 0:
                    # Buscar la cuota anterior 
                    cuota_anterior_temp = PlanPago.objects.filter(
                        prestamo=prestamo_asociado,
                        numero_cuota__lt=cuota.numero_cuota
                    ).order_by('-numero_cuota').first()
                    
                    if cuota_anterior_temp:
                        fecha_base_interes_temp = cuota_anterior_temp.fecha_vencimiento
                    else:
                        fecha_base_interes_temp = prestamo_asociado.fecha_emision
                    
                    dias_transcurridos_temp = (fecha_pago_date - fecha_base_interes_temp).days
                    dias_periodo_total_temp = (cuota.fecha_vencimiento - fecha_base_interes_temp).days
                    
                    if dias_periodo_total_temp > 0:
                        if dias_transcurridos_temp <= 0:
                            interes_proporcional_temp = Decimal('0.00')
                        else:
                            proporcion_interes_temp = Decimal(str(dias_transcurridos_temp)) / Decimal(str(dias_periodo_total_temp))
                            interes_proporcional_temp = (cuota.monto_interes * proporcion_interes_temp).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                        
                        monto_total_cuota_temp = cuota.monto_capital + interes_proporcional_temp
                        monto_pagado_anterior_temp = cuota.monto_pagado or Decimal('0.00')
                        saldo_cuota_temp = monto_total_cuota_temp - monto_pagado_anterior_temp
                
                if saldo_cuota_temp > Decimal('0.00'):
                    monto_real_necesario += saldo_cuota_temp

                if monto_real_necesario >= monto_a_distribuir:
                    break
            
            if monto_real_necesario < monto_a_distribuir:
                monto_ajustado = monto_real_necesario
                Pago.objects.filter(pk=self.pk).update(monto_pagado=monto_ajustado)
                monto_a_distribuir = monto_ajustado
                self.monto_pagado = monto_ajustado
            
            for cuota in cuotas_pendientes:
                if monto_a_distribuir <= Decimal('0.00'):
                    break 

                saldo_cuota_original = cuota.saldo_pendiente
                if saldo_cuota_original <= Decimal('0.00'):
                    continue 

                es_pago_anticipado = fecha_pago_date < cuota.fecha_vencimiento
                interes_original = cuota.monto_interes
                
                if es_pago_anticipado and cuota.monto_interes > 0:
                    
                    cuota_anterior = PlanPago.objects.filter(
                        prestamo=prestamo_asociado,
                        numero_cuota__lt=cuota.numero_cuota
                    ).order_by('-numero_cuota').first()
                    
                    if cuota_anterior:
                        fecha_base_interes = cuota_anterior.fecha_vencimiento
                    else:
                        fecha_base_interes = prestamo_asociado.fecha_emision
                    
                    dias_transcurridos = (fecha_pago_date - fecha_base_interes).days
                    
                    dias_periodo_total = (cuota.fecha_vencimiento - fecha_base_interes).days
                    
                    if dias_periodo_total > 0:
                        if dias_transcurridos <= 0:
                            interes_proporcional = Decimal('0.00')
                        else:
                            proporcion_interes = Decimal(str(dias_transcurridos)) / Decimal(str(dias_periodo_total))
                            interes_proporcional = (cuota.monto_interes * proporcion_interes).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
                        
                        nuevo_monto_total_cuota = cuota.monto_capital + interes_proporcional
                        
                        cuota.monto_interes = interes_proporcional
                        cuota.monto_total_cuota = nuevo_monto_total_cuota
                        
                        monto_pagado_anterior = cuota.monto_pagado or Decimal('0.00')
                        nuevo_saldo_cuota = nuevo_monto_total_cuota - monto_pagado_anterior
                        
                        saldo_cuota = nuevo_saldo_cuota
                    else:
                        saldo_cuota = saldo_cuota_original
                else:
                    saldo_cuota = saldo_cuota_original

                monto_aplicar_a_cuota = min(monto_a_distribuir, saldo_cuota)
                
                if es_pago_anticipado and interes_original != cuota.monto_interes:
                    
                    PlanPago.objects.filter(pk=cuota.pk).update(
                        monto_interes=cuota.monto_interes,
                        monto_total_cuota=cuota.monto_total_cuota
                    )
                    cuota.refresh_from_db(fields=['monto_interes', 'monto_total_cuota'])

                DetallePago.objects.create(
                    pago=self,
                    cuota_plan=cuota,
                    monto_aplicado=monto_aplicar_a_cuota
                )
                cuota.monto_pagado = (cuota.monto_pagado or Decimal('0.00')) + monto_aplicar_a_cuota
                
                cuota.save()
                monto_a_distribuir -= monto_aplicar_a_cuota

            Pago.objects.filter(pk=self.pk).update(distribuido=True)
            self.distribuido = True

            if not PlanPago.objects.filter(prestamo=prestamo_asociado).exclude(estado='Pagada').exists():
               from .prestamo import Préstamo
               prestamo_asociado.estado = 'Pagado'
               Préstamo.objects.filter(pk=prestamo_asociado.pk).update(estado='Pagado')
               prestamo_asociado.refresh_from_db(fields=['estado'])




    class Meta:
        verbose_name = "Pago"
        verbose_name_plural = "Pagos"
        ordering = ['-fecha_pago'] 