from django.contrib import admin
from .models import Employee, Attendance, Payroll

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'salary', 'phone', 'created_at')
    search_fields = ('first_name', 'last_name', 'email')

@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'date', 'status')
    list_filter = ('status', 'date')
    search_fields = ('employee__first_name', 'employee__last_name')

@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ('employee', 'month', 'year', 'total_days', 'present_days', 'salary_paid')
    list_filter = ('month', 'year')
    search_fields = ('employee__first_name', 'employee__last_name')
