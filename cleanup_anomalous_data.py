#!/usr/bin/env python3

import os
import sys
import django

# Add the backend directory to Python path
backend_path = "/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/backend"
sys.path.append(backend_path)

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from projects.models import Project
from data_ingestion.models import DataUpload
from django.contrib.auth import get_user_model

User = get_user_model()

def cleanup_anomalous_data():
    """Clean up any data that was previously accepted from anomalous files"""
    
    print("🧹 Cleaning up anomalous data from database...")
    
    # List of anomalous project IDs that should be removed
    anomalous_project_ids = [
        'MLK-PJ-200', 'MLK-PJ-201', 'MLK-PJ-202', 'MLK-PJ-203', 'MLK-PJ-204',
        'MLK-PJ-205', 'MLK-PJ-206', 'MLK-PJ-207', 'MLK-PJ-208', 'MLK-PJ-209',
        'MLK-PJ-210', 'MLK-PJ-211', 'MLK-PJ-212', 'MLK-PJ-213', 'MLK-PJ-214',
        'MLK-PJ-215', 'MLK-PJ-216', 'MLK-PJ-217', 'MLK-PJ-218', 'MLK-PJ-219',
        'MLK-PJ-220', 'MLK-PJ-221', 'MLK-PJ-222', 'MLK-PJ-223', 'MLK-PJ-224',
        'MLK-PJ-225', 'MLK-PJ-226', 'MLK-PJ-227', 'MLK-PJ-228', 'MLK-PJ-229',
        'MLK-PJ-300', 'MLK-PJ-301', 'MLK-PJ-302', 'MLK-PJ-303', 'MLK-PJ-304',
        'MLK-PJ-305', 'MLK-PJ-306', 'MLK-PJ-307', 'MLK-PJ-308', 'MLK-PJ-309',
        'MLK-PJ-310', 'MLK-PJ-311', 'MLK-PJ-312', 'MLK-PJ-313', 'MLK-PJ-314',
        'MLK-PJ-315', 'MLK-PJ-316', 'MLK-PJ-317', 'MLK-PJ-318', 'MLK-PJ-319',
        'MLK-PJ-320', 'MLK-PJ-321', 'MLK-PJ-322', 'MLK-PJ-323', 'MLK-PJ-324',
        'MLK-PJ-325', 'MLK-PJ-326', 'MLK-PJ-327', 'MLK-PJ-328', 'MLK-PJ-329',
        'MLK-PJ-400', 'MLK-PJ-401', 'MLK-PJ-402', 'MLK-PJ-403', 'MLK-PJ-404',
        'MLK-PJ-405', 'MLK-PJ-406', 'MLK-PJ-407', 'MLK-PJ-408', 'MLK-PJ-409',
        'MLK-PJ-410', 'MLK-PJ-411', 'MLK-PJ-412', 'MLK-PJ-413', 'MLK-PJ-414',
        'MLK-PJ-415', 'MLK-PJ-416', 'MLK-PJ-417', 'MLK-PJ-418', 'MLK-PJ-419',
        'MLK-PJ-420', 'MLK-PJ-421', 'MLK-PJ-422', 'MLK-PJ-423', 'MLK-PJ-424',
        'MLK-PJ-425', 'MLK-PJ-426', 'MLK-PJ-427', 'MLK-PJ-428', 'MLK-PJ-429',
        'MLK-PJ-500', 'MLK-PJ-501', 'MLK-PJ-502', 'MLK-PJ-503', 'MLK-PJ-504',
        'MLK-PJ-505', 'MLK-PJ-506', 'MLK-PJ-507', 'MLK-PJ-508', 'MLK-PJ-509',
        'MLK-PJ-510', 'MLK-PJ-511', 'MLK-PJ-512', 'MLK-PJ-513', 'MLK-PJ-514',
        'MLK-PJ-515', 'MLK-PJ-516', 'MLK-PJ-517', 'MLK-PJ-518', 'MLK-PJ-519',
        'MLK-PJ-520', 'MLK-PJ-521', 'MLK-PJ-522', 'MLK-PJ-523', 'MLK-PJ-524',
        'MLK-PJ-525', 'MLK-PJ-526', 'MLK-PJ-527', 'MLK-PJ-528', 'MLK-PJ-529'
    ]
    
    # Count existing projects before cleanup
    total_projects_before = Project.objects.count()
    print(f"📊 Total projects before cleanup: {total_projects_before}")
    
    # Remove anomalous projects
    deleted_count = 0
    for project_id in anomalous_project_ids:
        try:
            project = Project.objects.filter(project_id=project_id).first()
            if project:
                project.delete()
                deleted_count += 1
                print(f"🗑️  Deleted project: {project_id}")
        except Exception as e:
            print(f"❌ Error deleting project {project_id}: {e}")
    
    # Count projects after cleanup
    total_projects_after = Project.objects.count()
    print(f"📊 Total projects after cleanup: {total_projects_after}")
    print(f"🗑️  Deleted {deleted_count} anomalous projects")
    
    # Clean up any data upload records for anomalous files
    anomalous_filenames = [
        'menilinks_projects_anomaly.csv',
        'menilinks_projects_date_anomaly.csv', 
        'menilinks_projects_anomaly_column.csv',
        'menilinks_projects_flag_anomaly.csv'
    ]
    
    upload_records_before = DataUpload.objects.count()
    print(f"📊 Data upload records before cleanup: {upload_records_before}")
    
    deleted_uploads = 0
    for filename in anomalous_filenames:
        try:
            uploads = DataUpload.objects.filter(file_name__icontains=filename)
            count = uploads.count()
            if count > 0:
                uploads.delete()
                deleted_uploads += count
                print(f"🗑️  Deleted {count} upload records for {filename}")
        except Exception as e:
            print(f"❌ Error deleting upload records for {filename}: {e}")
    
    upload_records_after = DataUpload.objects.count()
    print(f"📊 Data upload records after cleanup: {upload_records_after}")
    print(f"🗑️  Deleted {deleted_uploads} upload records")
    
    print("✅ Database cleanup completed!")
    print(f"📈 Summary:")
    print(f"   - Projects removed: {deleted_count}")
    print(f"   - Upload records removed: {deleted_uploads}")
    print(f"   - Total projects remaining: {total_projects_after}")
    print(f"   - Total upload records remaining: {upload_records_after}")

if __name__ == "__main__":
    cleanup_anomalous_data()


