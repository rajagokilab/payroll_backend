from django.urls import path
from . import views

urlpatterns = [
    path('employee/list/', views.employee_list, name='employee_list'),
    path('attendance/', views.attendance_view, name='attendance'),
    path('payroll/', views.payroll_view, name='payroll'),
    path('payroll/generate/', views.generate_payroll, name='generate_payroll'),
    path('payroll/export/pdf/<int:id>/', views.export_payroll_pdf, name='export_payroll_pdf'),
    path('payroll/export/excel/<int:id>/', views.export_payroll_excel, name='export_payroll_excel'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('home/', views.home, name='home'),
]
