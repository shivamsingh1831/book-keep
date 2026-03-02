import os
import subprocess
import sys
import venv

# Paths
backend_dir = os.path.join(os.getcwd(), 'Book_Keep_Backend')

venv_dir = os.path.join(backend_dir, 'venv')
requirements_file = os.path.join(backend_dir, 'requirements.txt')
python_executable = os.path.join(venv_dir, 'Scripts', 'python.exe' if os.name == 'nt' else 'bin/python')

def run_command(command, cwd=None):
    """Run shell command with live output"""
    print(f"\n👉 Running: {command}")
    result = subprocess.run(command, shell=True, cwd=cwd)
    if result.returncode != 0:
        print(f"❌ Command failed: {command}")
        sys.exit(1)

def main():
    print("🔧 Setting up Django Project...")

    # Step 1: Create virtual environment
    if not os.path.exists(venv_dir):
        print("📦 Creating virtual environment...")
        venv.create(venv_dir, with_pip=True)
    else:
        print("✅ Virtual environment already exists.")

    # Step 2: Install dependencies
    print("📚 Installing dependencies from requirements.txt...")
    run_command(f'"{python_executable}" -m pip install --upgrade pip')
    run_command(f'"{python_executable}" -m pip install -r "{requirements_file}"')

    # Step 3: Make migrations
    print("🧱 Making migrations...")
    run_command(f'"{python_executable}" manage.py makemigrations', cwd=backend_dir)

    # Step 4: Apply migrations
    print("⚙️ Applying migrations...")
    run_command(f'"{python_executable}" manage.py migrate', cwd=backend_dir)

    # Step 5 (Optional): Run server
    print("🚀 Starting Django server...")
    run_command(f'"{python_executable}" manage.py runserver ', cwd=backend_dir)

if __name__ == '__main__':
    main()
