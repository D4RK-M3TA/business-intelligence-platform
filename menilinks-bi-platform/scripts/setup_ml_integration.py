#!/usr/bin/env python3
"""
Comprehensive ML Integration Setup Script
"""
import os
import sys
import subprocess
import django
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent / 'backend'
sys.path.insert(0, str(backend_dir))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print('='*60)
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print("✅ Success!")
        if result.stdout:
            print("Output:", result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("❌ Error!")
        print("Error:", e.stderr)
        return False

def main():
    """Main setup function"""
    print("🚀 Starting ML Integration Setup")
    print("This script will:")
    print("1. Copy ML models to backend")
    print("2. Import sales and project data")
    print("3. Train enhanced ML models")
    print("4. Set up database")
    
    # Change to backend directory
    os.chdir(backend_dir)
    
    # Step 1: Run migrations
    print("\n📊 Step 1: Running database migrations...")
    if not run_command("python manage.py makemigrations", "Creating migrations"):
        print("❌ Failed to create migrations")
        return False
    
    if not run_command("python manage.py migrate", "Applying migrations"):
        print("❌ Failed to apply migrations")
        return False
    
    # Step 2: Copy ML models
    print("\n🤖 Step 2: Copying ML models...")
    if not run_command("python manage.py copy_ml_models --force", "Copying ML models"):
        print("❌ Failed to copy ML models")
        return False
    
    # Step 3: Import data
    print("\n📈 Step 3: Importing sales and project data...")
    if not run_command("python manage.py import_ml_data --clear-existing", "Importing ML data"):
        print("❌ Failed to import ML data")
        return False
    
    # Step 4: Train enhanced models
    print("\n🧠 Step 4: Training enhanced ML models...")
    if not run_command("python manage.py train_enhanced_models --force-retrain", "Training enhanced models"):
        print("❌ Failed to train enhanced models")
        return False
    
    # Step 5: Create superuser if needed
    print("\n👤 Step 5: Creating superuser...")
    try:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        
        if not User.objects.filter(is_superuser=True).exists():
            print("Creating superuser...")
            subprocess.run([
                "python", "manage.py", "createsuperuser",
                "--username", "admin",
                "--email", "admin@menilinks.com",
                "--noinput"
            ], check=True)
            
            # Set password
            admin_user = User.objects.get(username="admin")
            admin_user.set_password("admin123")
            admin_user.save()
            print("✅ Superuser created: admin/admin123")
        else:
            print("✅ Superuser already exists")
    except Exception as e:
        print(f"⚠️  Warning: Could not create superuser: {e}")
    
    # Step 6: Collect static files
    print("\n📁 Step 6: Collecting static files...")
    if not run_command("python manage.py collectstatic --noinput", "Collecting static files"):
        print("⚠️  Warning: Failed to collect static files")
    
    print("\n🎉 ML Integration Setup Completed Successfully!")
    print("\n📋 Summary:")
    print("✅ Database migrations applied")
    print("✅ ML models copied to backend")
    print("✅ Sales and project data imported")
    print("✅ Enhanced ML models trained")
    print("✅ API endpoints available at /api/v1/ml/")
    
    print("\n🔗 Available ML API Endpoints:")
    print("• POST /api/v1/ml/predict/duration/ - Predict project duration")
    print("• POST /api/v1/ml/predict/cost/ - Predict project cost")
    print("• GET /api/v1/ml/forecast/sales/ - Get sales forecast")
    print("• GET /api/v1/ml/anomalies/detect/ - Detect anomalies")
    print("• POST /api/v1/ml/scenarios/analyze/ - Analyze scenarios")
    print("• GET /api/v1/ml/recommendations/cost/ - Get cost recommendations")
    print("• GET /api/v1/ml/models/ - List ML models")
    print("• GET /api/v1/ml/analytics/dashboard/ - Get analytics dashboard")
    
    print("\n🚀 Next Steps:")
    print("1. Start the Django server: python manage.py runserver")
    print("2. Access admin interface: http://localhost:8000/admin/")
    print("3. Test ML endpoints: http://localhost:8000/api/v1/ml/")
    print("4. View API documentation: http://localhost:8000/api/docs/")

if __name__ == "__main__":
    main() 