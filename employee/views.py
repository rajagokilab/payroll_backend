from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from datetime import datetime, date as dt_date
import calendar
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

from .models import Employee, Attendance, Payroll

# -----------------------------
# Login / Logout / Home
# -----------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        messages.error(request, "Invalid credentials")
    return render(request, 'employee/login.html')


@login_required
def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def home(request):
    return render(request, 'employee/home.html')


# -----------------------------
# Employee List (Admin Only)
# -----------------------------
@staff_member_required
def employee_list(request):
    employees = Employee.objects.all()
    return render(request, 'employee/employee_list.html', {'employees': employees})


# -----------------------------
# Attendance View (Admin Only)
# -----------------------------
@staff_member_required
def attendance_view(request):
    employees = Employee.objects.all()
    attendance_records = Attendance.objects.all().order_by('-date', 'employee')

    if request.method == "POST":
        employee_id = request.POST.get('employee')
        selected_date = request.POST.get('date')
        status = request.POST.get('status')

        if employee_id and selected_date and status:
            # Avoid duplicate entry for same employee and date
            attendance, created = Attendance.objects.update_or_create(
                employee_id=employee_id,
                date=selected_date,
                defaults={'status': status}
            )
            if created:
                messages.success(request, "Attendance marked successfully.")
            else:
                messages.success(request, "Attendance updated successfully.")

        return redirect('attendance')  # Ensure this matches your URL name

    return render(request, 'employee/attendance.html', {
        'employees': employees,
        'attendance_records': attendance_records
    })


# -----------------------------
# Payroll Views (Admin Only)
# -----------------------------
@staff_member_required
def payroll_view(request):
    payroll_records = Payroll.objects.all().order_by('-year', '-month')
    months = list(enumerate(calendar.month_name))[1:]
    today = datetime.today()
    return render(request, 'employee/payroll.html', {
        'payroll_records': payroll_records,
        'months': months,
        'current_month': today.month,
        'current_year': today.year
    })


@staff_member_required
def calculate_monthly_payroll(request, month=None, year=None):
    if not month or not year:
        today = datetime.today()
        month = today.month
        year = today.year

    total_days_in_month = calendar.monthrange(year, month)[1]
    employees = Employee.objects.all()

    for emp in employees:
        present_days = Attendance.objects.filter(
            employee=emp,
            date__year=year,
            date__month=month,
            status='Present'
        ).count()

        salary_paid = (emp.salary / total_days_in_month) * present_days

        Payroll.objects.update_or_create(
            employee=emp,
            month=calendar.month_name[month],
            year=year,
            defaults={
                'total_days': total_days_in_month,
                'present_days': present_days,
                'salary_paid': salary_paid
            }
        )
    return HttpResponse(f"Payroll calculated for {calendar.month_name[month]} {year}")


@staff_member_required
def generate_payroll(request):
    if request.method == "POST":
        month = int(request.POST['month'])
        year = int(request.POST['year'])
        calculate_monthly_payroll(request, month, year)
        messages.success(request, f"Payroll generated for {calendar.month_name[month]} {year}")
    return redirect('payroll')


@staff_member_required
def export_payroll_pdf(request, id):
    payroll = Payroll.objects.get(id=id)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{payroll.employee.first_name}_Payroll.pdf"'

    pdf = canvas.Canvas(response, pagesize=A4)
    width, height = A4

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(200, height - 50, "Salary Slip")

    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, height - 100, f"Employee: {payroll.employee.first_name} {payroll.employee.last_name}")
    pdf.drawString(50, height - 120, f"Month: {payroll.month} / Year: {payroll.year}")
    pdf.drawString(50, height - 140, f"Total Days: {payroll.total_days}")
    pdf.drawString(50, height - 160, f"Present Days: {payroll.present_days}")
    pdf.drawString(50, height - 180, f"Salary Paid: ${payroll.salary_paid:.2f}")

    pdf.showPage()
    pdf.save()
    return response


@staff_member_required
def export_payroll_excel(request, id):
    payroll = Payroll.objects.get(id=id)
    data = {
        "Employee": [f"{payroll.employee.first_name} {payroll.employee.last_name}"],
        "Month": [payroll.month],
        "Year": [payroll.year],
        "Total Days": [payroll.total_days],
        "Present Days": [payroll.present_days],
        "Salary Paid": [payroll.salary_paid],
    }
    df = pd.DataFrame(data)
    response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename="{payroll.employee.first_name}_Payroll.xlsx"'
    with pd.ExcelWriter(response, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Payroll')
        worksheet = writer.sheets['Payroll']
        worksheet.set_column('A:F', 20)
    return response
