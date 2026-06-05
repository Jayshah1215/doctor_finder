import os
import sys
import subprocess

def print_directory_explanation(project_name, app_name):
    explanation = f"""
========================================================================
             DJANGO DIRECTORY STRUCTURE EXPLANATION
========================================================================
The created Django project '{project_name}' and app '{app_name}' have 
the following files and directories:

{project_name}/
│
├── manage.py                <-- A command-line utility that lets you interact with 
│                                this Django project in various ways (start server, 
│                                run migrations, create superusers, etc.).
│
├── {project_name}/          <-- This is the actual Python package for your project.
│   │                            Its name is the Python package name you'll use to 
│   │                            import anything inside it.
│   │
│   ├── __init__.py          <-- An empty file that tells Python this directory 
│   │                            should be considered a Python package.
│   │
│   ├── settings.py          <-- Configuration/settings for this Django project, 
│   │                            including database settings, installed apps, 
│   │                            middleware, static assets, etc.
│   │
│   ├── urls.py              <-- The URL declarations for this Django project; 
│   │                            the "table of contents" of your Django-powered site.
│   │
│   ├── asgi.py              <-- An entry-point for ASGI-compatible web servers 
│   │                            to serve your project (used for asynchronous/WebSockets).
│   │
│   └── wsgi.py              <-- An entry-point for WSGI-compatible web servers 
│                                to serve your project (used for standard deployments).
│
└── {app_name}/               <-- Your Django application workspace (Doctor module).
    │
    ├── __init__.py          <-- Tells Python this directory is a package.
    │
    ├── admin.py             <-- Configuration file for registering your models with 
    │                            the Django Admin panel to manage data easily.
    │
    ├── apps.py              <-- Config class for the app itself (e.g., app name and 
    │                            initialization logic).
    │
    ├── migrations/          <-- Folder that stores history of database changes 
    │   └── __init__.py          (migrations) so Django knows how to update your DB.
    │
    ├── models.py            <-- Where you define your database schemas/models 
    │                            using Django's ORM (Object-Relational Mapping).
    │
    ├── tests.py             <-- Where you write unit tests for your application.
    │
    └── views.py             <-- Request handlers that receive web requests, process 
                                 business logic, and return responses (HTML/JSON).
========================================================================
"""
    print(explanation)
    # Write explanation to a documentation text file as well
    doc_path = os.path.join(os.path.dirname(__file__), "django_directory_structure.txt")
    with open(doc_path, "w", encoding="utf-8") as f:
        f.write(explanation)
    print(f"Directory explanation report written to: {doc_path}")

def create_django_project_and_app(project_name="django_temp_proj", app_name="doctor"):
    print(f"=== Creating Django Project: {project_name} ===")
    
    # Try using virtualenv python if available, else standard python
    env_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "doctor_env")
    if sys.platform == "win32":
        python_exec = os.path.join(env_dir, "Scripts", "python.exe")
    else:
        python_exec = os.path.join(env_dir, "bin", "python")
        
    if not os.path.exists(python_exec):
        print(f"Virtual environment python at {python_exec} not found. Using system python instead.")
        python_exec = sys.executable

    # Execute django-admin startproject
    try:
        # Run startproject
        subprocess.run([python_exec, "-m", "django", "startproject", project_name], check=True)
        print(f"Created Django project structure for '{project_name}' successfully.")
        
        # Change directory into the created project
        os.chdir(project_name)
        
        # Run startapp
        subprocess.run([python_exec, "manage.py", "startapp", app_name], check=True)
        print(f"Created Django app '{app_name}' within the project.")
        
        # Go back to parent directory
        os.chdir("..")
        
        # Explain the structure
        print_directory_explanation(project_name, app_name)
        
    except subprocess.CalledProcessError as e:
        print(f"Error occurred during project creation: {e}")
        print("Please verify that Django is installed in the active python environment.")

if __name__ == "__main__":
    proj = sys.argv[1] if len(sys.argv) > 1 else "django_temp_proj"
    app = sys.argv[2] if len(sys.argv) > 2 else "doctor"
    create_django_project_and_app(proj, app)
