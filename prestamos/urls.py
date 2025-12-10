from django.urls import path
from . import views

app_name = 'prestamos'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('lista/', views.lista_prestamos, name='lista_prestamos'),
    path('<uuid:pk>/', views.detalle_prestamo, name='detalle_prestamo'),
    path('<uuid:pk>/registrar-pago/', views.registrar_pago, name='registrar_pago'),
    path('crear/', views.crear_prestamo, name='crear_prestamo'),
    path('reportes/', views.reportes, name='reportes'),
    path('metodos-pago/', views.lista_metodos_pago, name='lista_metodos_pago'),
    path('metodos-pago/crear/', views.crear_metodo_pago, name='crear_metodo_pago'),
    path('metodos-pago/<int:pk>/editar/', views.editar_metodo_pago, name='editar_metodo_pago'),
    path('metodos-pago/<int:pk>/eliminar/', views.eliminar_metodo_pago, name='eliminar_metodo_pago'),
    path('tasas-interes/', views.lista_tasas_interes, name='lista_tasas_interes'),
    path('tasas-interes/crear/', views.crear_tasa_interes, name='crear_tasa_interes'),
    path('tasas-interes/<int:pk>/editar/', views.editar_tasa_interes, name='editar_tasa_interes'),
    path('tasas-interes/<int:pk>/eliminar/', views.eliminar_tasa_interes, name='eliminar_tasa_interes'),
]