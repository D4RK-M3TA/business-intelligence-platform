import csv
from django.core.management.base import BaseCommand
from projects.models import Project
from django.conf import settings
from datetime import datetime

class Command(BaseCommand):
    help = 'Import projects from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        
        try:
            with open(csv_file, 'r') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    Project.objects.create(
                        project_id=row['Project_ID'],
                        task_type=row['Task_Type'],
                        load_count=int(row['Load_Count']),
                        material_status=row['Material_Status'],
                        start_date=datetime.strptime(row['Start_Date'], '%Y-%m-%d').date(),
                        end_date=datetime.strptime(row['End_Date'], '%Y-%m-%d').date(),
                        duration_days=int(row['Duration_Days']),
                        cost_zar=float(row['Cost_ZAR'])
                    )
            self.stdout.write(self.style.SUCCESS('Successfully imported projects'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error importing projects: {str(e)}')) 