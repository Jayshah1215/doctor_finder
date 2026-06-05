from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.db import transaction
import decimal
import json
import uuid

from .models import Specialty, Doctor, Appointment, Payment

# ==========================================
# Navigation & Static Views
# ==========================================

def home_view(request):
    """Renders the Home Page (Requirement 1 & 9)"""
    doctors = Doctor.objects.filter(is_active=True)[:6]
    specialties = Specialty.objects.all()
    return render(request, 'home.html', {
        'doctors': doctors,
        'specialties': specialties
    })

def contact_view(request):
    """Renders the Contact Page (Requirement 9)"""
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        message = request.POST.get('message')
        # Here we would normally save/send message
        return render(request, 'contact.html', {'success': True})
    return render(request, 'contact.html')

def doctor_profile_view(request, pk):
    """Displays custom CSS styled Doctor Profile Page (Requirement 2 & 7)"""
    doctor = get_object_or_404(Doctor, pk=pk)
    return render(request, 'profile.html', {'doctor': doctor})

# ==========================================
# Authentication & User Management (Requirement 13)
# ==========================================

def register_view(request):
    """Handles Patient registration & client side Javascript validation (Requirement 3 & 10)"""
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    error_msg = None
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')

        if password != confirm_password:
            error_msg = "Passwords do not match."
        elif User.objects.filter(username=username).exists():
            error_msg = "Username already exists."
        elif User.objects.filter(email=email).exists():
            error_msg = "Email already registered."
        else:
            # Create user
            user = User.objects.create_user(
                username=username, 
                email=email, 
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            login(request, user)
            return redirect('dashboard')
            
    return render(request, 'register.html', {'error': error_msg})

def login_view(request):
    """User login page (Requirement 13)"""
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    error_msg = None
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            error_msg = "Invalid credentials. Please try again."
            
    return render(request, 'login.html', {'error': error_msg})

def logout_view(request):
    """User logout (Requirement 13)"""
    logout(request)
    return redirect('home')

@login_required
def dashboard_view(request):
    """User dashboard showing appointments, profile info and CRUD manager for Doctors (Requirement 12)"""
    # Fetch all doctors for the AJAX CRUD demo
    doctors = Doctor.objects.all()
    specialties = Specialty.objects.all()
    
    # Check if logged in user is a doctor
    is_doctor = hasattr(request.user, 'doctor_profile')
    doctor_profile = request.user.doctor_profile if is_doctor else None
    
    # Fetch appointments
    if is_doctor:
        appointments = Appointment.objects.filter(doctor=doctor_profile).order_by('-date')
    else:
        appointments = Appointment.objects.filter(patient=request.user).order_by('-date')
        
    return render(request, 'dashboard.html', {
        'doctors': doctors,
        'specialties': specialties,
        'appointments': appointments,
        'is_doctor': is_doctor,
        'doctor_profile': doctor_profile
    })

@login_required
def profile_update_view(request):
    """Handles updating patient or doctor profile (Requirement 13)"""
    user = request.user
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.email = request.POST.get('email')
        user.save()
        
        # If user is a doctor, update doctor profile fields
        if hasattr(user, 'doctor_profile'):
            profile = user.doctor_profile
            profile.phone = request.POST.get('phone')
            profile.clinic_address = request.POST.get('clinic_address')
            profile.bio = request.POST.get('bio')
            profile.consultation_fee = decimal.Decimal(request.POST.get('consultation_fee', 500))
            profile.availability_hours = request.POST.get('availability_hours')
            profile.save()
            
        return redirect('dashboard')
    return redirect('dashboard')

def password_reset_mock_view(request):
    """Mock view for resetting passwords (Requirement 13)"""
    if request.method == 'POST':
        email = request.POST.get('email')
        # Normally trigger password reset email logic here
        return render(request, 'password_reset.html', {'success': True, 'email': email})
    return render(request, 'password_reset.html')

# ==========================================
# AJAX CRUD API Endpoints (Requirement 12 & 14)
# ==========================================

def api_doctor_list(request):
    """API endpoint to get list of all doctors"""
    doctors = Doctor.objects.select_related('user', 'specialty').all()
    data = []
    for d in doctors:
        data.append({
            'id': d.id,
            'name': f"{d.user.first_name} {d.user.last_name}",
            'specialty': d.specialty.name if d.specialty else 'General Medicine',
            'phone': d.phone or '',
            'clinic_address': d.clinic_address or '',
            'consultation_fee': str(d.consultation_fee),
            'availability_hours': d.availability_hours,
            'rating': str(d.rating),
            'bio': d.bio or ''
        })
    return JsonResponse({'doctors': data})

@csrf_protect
def api_doctor_create(request):
    """API endpoint to create a new doctor record via AJAX"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST request required'}, status=400)
        
    try:
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        specialty_id = request.POST.get('specialty')
        bio = request.POST.get('bio', '')
        phone = request.POST.get('phone', '')
        clinic_address = request.POST.get('clinic_address', '')
        consultation_fee = request.POST.get('consultation_fee', '500.00')
        availability_hours = request.POST.get('availability_hours', 'Mon-Fri 09:00 AM - 05:00 PM')
        
        # Validate required inputs
        if not (first_name and last_name and email and username and password and specialty_id):
            return JsonResponse({'error': 'All fields are required.'}, status=400)
            
        if User.objects.filter(username=username).exists():
            return JsonResponse({'error': 'Username already exists.'}, status=400)

        specialty = get_object_or_404(Specialty, id=specialty_id)
        
        # Transaction safety
        with transaction.atomic():
            user = User.objects.create_user(
                username=username, 
                password=password, 
                email=email,
                first_name=first_name,
                last_name=last_name
            )
            doctor = Doctor.objects.create(
                user=user,
                specialty=specialty,
                bio=bio,
                phone=phone,
                clinic_address=clinic_address,
                consultation_fee=decimal.Decimal(consultation_fee),
                availability_hours=availability_hours
            )
            
        return JsonResponse({
            'success': True,
            'doctor': {
                'id': doctor.id,
                'name': doctor.full_name,
                'specialty': specialty.name,
                'phone': doctor.phone,
                'clinic_address': doctor.clinic_address,
                'consultation_fee': str(doctor.consultation_fee),
                'availability_hours': doctor.availability_hours,
                'rating': str(doctor.rating),
                'bio': doctor.bio
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_protect
def api_doctor_update(request, pk):
    """API endpoint to update an existing doctor record via AJAX"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST request required'}, status=400)
        
    try:
        doctor = get_object_or_404(Doctor, pk=pk)
        user = doctor.user
        
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        specialty_id = request.POST.get('specialty')
        bio = request.POST.get('bio', '')
        phone = request.POST.get('phone', '')
        clinic_address = request.POST.get('clinic_address', '')
        consultation_fee = request.POST.get('consultation_fee', '500.00')
        availability_hours = request.POST.get('availability_hours', 'Mon-Fri 09:00 AM - 05:00 PM')
        
        if not (first_name and last_name and email and specialty_id):
            return JsonResponse({'error': 'Name, Email and Specialty are required.'}, status=400)
            
        specialty = get_object_or_404(Specialty, id=specialty_id)
        
        with transaction.atomic():
            user.first_name = first_name
            user.last_name = last_name
            user.email = email
            user.save()
            
            doctor.specialty = specialty
            doctor.bio = bio
            doctor.phone = phone
            doctor.clinic_address = clinic_address
            doctor.consultation_fee = decimal.Decimal(consultation_fee)
            doctor.availability_hours = availability_hours
            doctor.save()
            
        return JsonResponse({
            'success': True,
            'doctor': {
                'id': doctor.id,
                'name': doctor.full_name,
                'specialty': specialty.name,
                'phone': doctor.phone,
                'clinic_address': doctor.clinic_address,
                'consultation_fee': str(doctor.consultation_fee),
                'availability_hours': doctor.availability_hours,
                'rating': str(doctor.rating),
                'bio': doctor.bio
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@csrf_protect
def api_doctor_delete(request, pk):
    """API endpoint to delete a doctor record via AJAX"""
    if request.method != 'POST':
        return JsonResponse({'error': 'POST request required'}, status=400)
        
    try:
        doctor = get_object_or_404(Doctor, pk=pk)
        user = doctor.user
        
        # Deleting the user deletes the related doctor profile due to models.CASCADE
        with transaction.atomic():
            user.delete()
            
        return JsonResponse({'success': True, 'deleted_id': pk})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# ==========================================
# Paytm Payments Mock (Requirement 16)
# ==========================================

@login_required
def paytm_checkout(request, appt_id):
    """Initializes payment checkout and renders Paytm redirect page"""
    appointment = get_object_or_404(Appointment, pk=appt_id, patient=request.user)
    
    # Generate mock transaction reference
    txn_ref = f"PAYTM_{uuid.uuid4().hex[:10].upper()}"
    
    # Register pending payment record
    payment = Payment.objects.create(
        user=request.user,
        appointment=appointment,
        amount=appointment.doctor.consultation_fee,
        paytm_txn_id=txn_ref,
        status='Pending'
    )
    
    # Mock Paytm Request Parameters
    paytm_params = {
        "MID": "YOUR_MID_HERE",
        "WEBSITE": "WEBSTAGING",
        "INDUSTRY_TYPE_ID": "Retail",
        "CHANNEL_ID": "WEB",
        "ORDER_ID": txn_ref,
        "CUST_ID": str(request.user.id),
        "TXN_AMOUNT": str(payment.amount),
        "CALLBACK_URL": request.build_absolute_uri('/paytm/callback/'),
        "CHECKSUMHASH": "MOCK_CHECKSUM_TOKEN_XYZ_123456789" # Generated via Paytm Checksum SDK
    }
    
    return render(request, 'paytm_checkout.html', {
        'paytm_params': paytm_params,
        'appointment': appointment,
        'payment': payment,
        'paytm_url': 'https://securegw-stage.paytm.in/order/process' # Staging API endpoint
    })

@csrf_exempt
def paytm_callback(request):
    """Callback receiver that handles response from Paytm gateway"""
    if request.method == 'POST':
        # Retrieve post data parameters sent by Paytm
        order_id = request.POST.get('ORDERID')
        txn_status = request.POST.get('STATUS')
        resp_msg = request.POST.get('RESPMSG', 'Transaction Complete')
        paytm_txn_id = request.POST.get('TXNID', '')
        
        try:
            payment = Payment.objects.get(paytm_txn_id=order_id)
            
            # Verify Paytm Checksum (Mock status check here)
            # In production: paytmChecksum.verifySignature(paytmParams, PAYTM_MERCHANT_KEY, paytmChecksumHash)
            
            if txn_status == 'TXN_SUCCESS':
                payment.status = 'Success'
                # Update Appointment Status
                if payment.appointment:
                    payment.appointment.status = 'Confirmed'
                    payment.appointment.save()
            else:
                payment.status = 'Failed'
                if payment.appointment:
                    payment.appointment.status = 'Cancelled'
                    payment.appointment.save()
                    
            payment.save()
            
            return render(request, 'paytm_callback.html', {
                'success': payment.status == 'Success',
                'order_id': order_id,
                'txn_status': txn_status,
                'message': resp_msg,
                'payment': payment
            })
        except Payment.DoesNotExist:
            return render(request, 'paytm_callback.html', {
                'success': False,
                'message': "Payment record not found."
            })
            
    return redirect('dashboard')

# ==========================================
# Google/Facebook Auth Mock info (Requirement 19)
# ==========================================

def social_auth_info_view(request):
    """Informational/documentation page for setting up OAuth authentication"""
    return render(request, 'social_auth_info.html')

# ==========================================
# Google Maps Location View (Requirement 20)
# ==========================================

def locations_view(request):
    """Renders location of all active clinics on Google Maps"""
    doctors = Doctor.objects.filter(is_active=True).select_related('user', 'specialty')
    doctors_list = []
    for d in doctors:
        doctors_list.append({
            'name': d.full_name,
            'specialty': d.specialty.name if d.specialty else 'General',
            'fee': str(d.consultation_fee),
            'address': d.clinic_address,
            'lat': float(d.latitude),
            'lng': float(d.longitude),
            'id': d.id
        })
    return render(request, 'locations.html', {
        'doctors_json': json.dumps(doctors_list)
    })
