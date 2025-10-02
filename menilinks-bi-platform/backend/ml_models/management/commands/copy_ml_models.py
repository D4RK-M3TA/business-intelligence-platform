from django.core.management.base import BaseCommand
import os
import shutil
from django.conf import settings

class Command(BaseCommand):
    help = 'Copy trained ML models to the backend'

    def add_arguments(self, parser):
        parser.add_argument(
            '--source-dir',
            type=str,
            default='ML_projpredic',
            help='Source directory containing trained models'
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force overwrite existing models'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting ML model copy...'))
        
        source_dir = options['source_dir']
        force = options['force']
        
        # Create target directory if it doesn't exist
        target_dir = os.path.join(settings.BASE_DIR, 'ml_models', 'trained_models')
        os.makedirs(target_dir, exist_ok=True)
        
        # Models to copy
        models_to_copy = [
            'duration_model.joblib',
            'cost_model.joblib',
            'label_encoders.joblib'
        ]
        
        copied_count = 0
        for model_file in models_to_copy:
            # Try relative path first
            source_path = os.path.join(source_dir, model_file)
            if not os.path.exists(source_path):
                # Try absolute path
                source_path = os.path.join(settings.BASE_DIR, '..', source_dir, model_file)
            
            target_path = os.path.join(target_dir, model_file)
            
            if os.path.exists(source_path):
                if os.path.exists(target_path) and not force:
                    self.stdout.write(
                        self.style.WARNING(f'Model {model_file} already exists. Use --force to overwrite.')
                    )
                    continue
                
                try:
                    shutil.copy2(source_path, target_path)
                    self.stdout.write(
                        self.style.SUCCESS(f'Copied {model_file} successfully')
                    )
                    copied_count += 1
                except Exception as e:
                    self.stdout.write(
                        self.style.ERROR(f'Error copying {model_file}: {e}')
                    )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Model file {model_file} not found in {source_dir}')
                )
        
        # Also copy from ML_Forecast22 if it exists
        forecast_dir = 'ML_Forecast22'
        if os.path.exists(forecast_dir):
            forecast_models = [
                'label_encoders.joblib'
            ]
            
            for model_file in forecast_models:
                source_path = os.path.join(forecast_dir, model_file)
                target_path = os.path.join(target_dir, f'forecast_{model_file}')
                
                if os.path.exists(source_path):
                    if os.path.exists(target_path) and not force:
                        self.stdout.write(
                            self.style.WARNING(f'Forecast model {model_file} already exists. Use --force to overwrite.')
                        )
                        continue
                    
                    try:
                        shutil.copy2(source_path, target_path)
                        self.stdout.write(
                            self.style.SUCCESS(f'Copied forecast {model_file} successfully')
                        )
                        copied_count += 1
                    except Exception as e:
                        self.stdout.write(
                            self.style.ERROR(f'Error copying forecast {model_file}: {e}')
                        )
        
        self.stdout.write(
            self.style.SUCCESS(f'ML model copy completed. {copied_count} models copied.')
        ) 