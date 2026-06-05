import os
import sys
import django

# Set up django environment settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'doctor_finder.settings')
django.setup()

from django.contrib.auth.models import User
from doctor.models import Specialty, Doctor, Appointment

def populate():
    print("=== Seeding Doctor Finder Database ===")
    
    # 1. Create Superuser
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123', first_name='Staff', last_name='Administrator')
        print("Superuser account created: admin / admin123")
    else:
        print("Superuser 'admin' already exists.")
        
    # 2. Create Specialties
    specialties_data = [
        {"name": "Cardiology", "description": "Diagnosis and treatment of heart and vascular disorders."},
        {"name": "Pediatrics", "description": "Medical care for infants, children, and adolescents."},
        {"name": "Dermatology", "description": "Skin, hair, nails, and cosmetic surgeries."},
        {"name": "Neurology", "description": "Brain, spinal cord, nerves, and neurological disorders."},
        {"name": "General Medicine", "description": "Comprehensive primary healthcare and diagnostics."}
    ]
    
    specs = {}
    for spec in specialties_data:
        obj, created = Specialty.objects.get_or_create(name=spec["name"], defaults={"description": spec["description"]})
        specs[spec["name"]] = obj
        if created:
            print(f"Created Specialty: {spec['name']}")

    # 3. Create Doctor Profiles (Requirement 7 & 11)
    doctors_data = [
        {
            "username": "dr_sharma",
            "first_name": "Rohan",
            "last_name": "Sharma",
            "email": "rohan.sharma@example.com",
            "specialty": "Cardiology",
            "phone": "9876543210",
            "clinic_address": "Connaught Place, New Delhi",
            "consultation_fee": 800.00,
            "availability_hours": "Mon-Fri 09:00 AM - 01:00 PM",
            "bio": "Dr. Rohan Sharma is a leading cardiologist with over 15 years of experience specializing in cardiovascular health, heart failures, and cardiac surgeries.",
            "latitude": 28.6304,
            "longitude": 77.2177,
            "rating": 4.90
        },
        {
            "username": "dr_patel",
            "first_name": "Ananya",
            "last_name": "Patel",
            "email": "ananya.patel@example.com",
            "specialty": "Pediatrics",
            "phone": "8765432109",
            "clinic_address": "Saket, New Delhi",
            "consultation_fee": 600.00,
            "availability_hours": "Mon-Sat 10:00 AM - 04:00 PM",
            "bio": "Dr. Ananya Patel is dedicated to providing high-quality primary medical care to children from infants to young adults with a gentle, patient-first approach.",
            "latitude": 28.5244,
            "longitude": 77.2066,
            "rating": 4.80
        },
        {
            "username": "dr_verma",
            "first_name": "Siddharth",
            "last_name": "Verma",
            "email": "siddharth.verma@example.com",
            "specialty": "Dermatology",
            "phone": "7654321098",
            "clinic_address": "Rajouri Garden, New Delhi",
            "consultation_fee": 700.00,
            "availability_hours": "Tue-Sun 11:00 AM - 06:00 PM",
            "bio": "Dr. Siddharth Verma specializes in clinical dermatology, skin rejuvenation, acne treatment, and laser dermatological therapies.",
            "latitude": 28.6415,
            "longitude": 77.1248,
            "rating": 4.70
        },
        {
            "username": "dr_gupta",
            "first_name": "Meera",
            "last_name": "Gupta",
            "email": "meera.gupta@example.com",
            "specialty": "Neurology",
            "phone": "6543210987",
            "clinic_address": "Dwarka, New Delhi",
            "consultation_fee": 1000.00,
            "availability_hours": "Mon-Fri 02:00 PM - 07:00 PM",
            "bio": "Dr. Meera Gupta is an expert neurologist specializing in brain mapping, migraine treatments, and management of neuromuscular disorders.",
            "latitude": 28.5850,
            "longitude": 77.0490,
            "rating": 4.95
        }
    ]

    for doc in doctors_data:
        if not User.objects.filter(username=doc["username"]).exists():
            user = User.objects.create_user(
                username=doc["username"],
                email=doc["email"],
                password="doctor_pass123",
                first_name=doc["first_name"],
                last_name=doc["last_name"]
            )
            
            Doctor.objects.create(
                user=user,
                specialty=specs[doc["specialty"]],
                phone=doc["phone"],
                clinic_address=doc["clinic_address"],
                consultation_fee=doc["consultation_fee"],
                availability_hours=doc["availability_hours"],
                bio=doc["bio"],
                latitude=doc["latitude"],
                longitude=doc["longitude"],
                rating=doc["rating"]
            )
            print(f"Created Doctor: Dr. {doc['first_name']} {doc['last_name']}")
        else:
            print(f"Doctor '{doc['username']}' already exists.")

    print("\nDatabase seeding completed successfully!")

if __name__ == "__main__":
    populate()
