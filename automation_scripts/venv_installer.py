import os
import sys
import subprocess
import venv

def create_and_setup_venv(env_name="doctor_env"):
    print(f"=== Django Environment Builder ===")
    print(f"Step 1: Creating virtual environment '{env_name}'...")
    
    # Create the virtual environment
    venv.create(env_name, with_pip=True)
    print(f"Virtual environment '{env_name}' created successfully.")

    # Determine paths based on OS
    if sys.platform == "win32":
        pip_path = os.path.join(env_name, "Scripts", "pip")
        python_path = os.path.join(env_name, "Scripts", "python")
        activate_cmd = f"{env_name}\\Scripts\\activate.bat"
        ps_activate_cmd = f".\\{env_name}\\Scripts\\Activate.ps1"
    else:
        pip_path = os.path.join(env_name, "bin", "pip")
        python_path = os.path.join(env_name, "bin", "python")
        activate_cmd = f"source {env_name}/bin/activate"
        ps_activate_cmd = activate_cmd

    print(f"\nStep 2: Installing Django inside the virtual environment...")
    try:
        # Upgrade pip first
        print("Upgrading pip...")
        subprocess.run([python_path, "-m", "pip", "install", "--upgrade", "pip"], check=True)
        
        # Install Django
        print("Installing Django...")
        subprocess.run([pip_path, "install", "django"], check=True)
        
        # Check installed Django version
        version_check = subprocess.run([python_path, "-m", "django", "--version"], 
                                       capture_output=True, text=True, check=True)
        print(f"Django installed successfully! Version: {version_check.stdout.strip()}")
    except subprocess.CalledProcessError as e:
        print(f"Error occurred during installation: {e}")
        return

    print(f"\n=== Setup Complete! ===")
    print(f"To activate the virtual environment manually, run the appropriate command for your shell:")
    if sys.platform == "win32":
        print(f"  Command Prompt (cmd.exe):  {activate_cmd}")
        print(f"  PowerShell:                 {ps_activate_cmd}")
    else:
        print(f"  Bash/Zsh:                   {activate_cmd}")
    print(f"Once activated, run your Django server or command lines.\n")

if __name__ == "__main__":
    # Allow passing custom env name
    env = sys.argv[1] if len(sys.argv) > 1 else "doctor_env"
    create_and_setup_venv(env)
