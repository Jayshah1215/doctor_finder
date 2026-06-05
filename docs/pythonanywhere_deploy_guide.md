# PythonAnywhere Deployment Guide for Doctor Finder

PythonAnywhere is a popular hosting service for Python/Django projects. This guide describes how to deploy your **Doctor Finder** project onto a live domain on PythonAnywhere.

---

## Step 1: Open a Console on PythonAnywhere
1. Sign up/Log in to [PythonAnywhere](https://www.pythonanywhere.com/).
2. Navigate to the **Consoles** tab and start a new **Bash Console**.

---

## Step 2: Clone Your Repository
Clone your GitHub repository into your PythonAnywhere environment:
```bash
git clone https://github.com/YOUR_GITHUB_USERNAME/doctor-finder.git
cd doctor-finder
```

---

## Step 3: Set Up a Virtual Environment
Create a virtual environment and install Django:
```bash
mkvirtualenv --python=python3.10 doctor_env
pip install django
```

---

## Step 4: Configure the Web App
1. Go back to the PythonAnywhere Dashboard and click the **Web** tab.
2. Click **Add a new web app**.
3. Choose **Manual Configuration** (do NOT choose Django, as we already have a project setup).
4. Choose **Python 3.10**.
5. Once created, update the paths in the Web tab settings:
   - **Source code**: `/home/YOUR_USERNAME/doctor-finder/doctor_finder`
   - **Working directory**: `/home/YOUR_USERNAME/doctor-finder/doctor_finder`
   - **Virtualenv**: `/home/YOUR_USERNAME/.virtualenvs/doctor_env`

---

## Step 5: Configure the WSGI File
1. Under the **Web** tab, click on the **WSGI configuration file** link.
2. Replace the entire content of that file with the following Django configuration:
```python
import os
import sys

# Add your project directory to the sys.path
path = '/home/YOUR_USERNAME/doctor-finder/doctor_finder'
if path not in sys.path:
    sys.path.append(path)

# Set the settings module
os.environ['DJANGO_SETTINGS_MODULE'] = 'doctor_finder.settings'

# Run get_wsgi_application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```
3. Save the WSGI file.

---

## Step 6: Database Migrations and Superuser
Go back to your active Bash console (or open a new one) and execute migrations to generate the SQLite database:
```bash
cd ~/doctor-finder/doctor_finder
python manage.py migrate
python manage.py createsuperuser
```

---

## Step 7: Static Files Mapping
1. Run collectstatic to aggregate static files:
```bash
python manage.py collectstatic --noinput
```
2. Navigate back to the **Web** tab on the PythonAnywhere Dashboard.
3. Scroll down to the **Static files** section and add these mappings:
   - **URL**: `/static/` ➔ **Directory**: `/home/YOUR_USERNAME/doctor-finder/doctor_finder/staticfiles`
   - **URL**: `/media/` ➔ **Directory**: `/home/YOUR_USERNAME/doctor-finder/doctor_finder/media`

---

## Step 8: Reload Your Web App
Scroll to the top of the **Web** tab and click **Reload**. Your site will now be accessible online at `http://YOUR_USERNAME.pythonanywhere.com/`!
