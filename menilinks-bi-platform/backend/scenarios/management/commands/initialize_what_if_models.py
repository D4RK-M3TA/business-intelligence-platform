"""
Django management command to initialize What-If Scenario ML models
"""

from django.core.management.base import BaseCommand
from django.conf import settings
import os
import sys

# Add ml_models to path
sys.path.append(os.path.join(settings.BASE_DIR, 'ml_models'))

try:
    from ml_models.menilinks_ml_module import MenilinksMLModule
except ImportError as e:
    print(f"Failed to import MenilinksMLModule: {e}")
    MenilinksMLModule = None


class Command(BaseCommand):
    help = 'Initialize What-If Scenario ML models'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force-retrain',
            action='store_true',
            help='Force retraining of models even if they exist',
        )

    def handle(self, *args, **options):
        if MenilinksMLModule is None:
            self.stdout.write(
                self.style.ERROR('MenilinksMLModule not available. Please check the import.')
            )
            return

        try:
            data_dir = os.path.join(settings.BASE_DIR, 'ml_models', 'data')
            models_dir = os.path.join(settings.BASE_DIR, 'ml_models', 'trained_models')

            # Create directories if they don't exist
            os.makedirs(data_dir, exist_ok=True)
            os.makedirs(models_dir, exist_ok=True)

            self.stdout.write('Initializing What-If Scenario ML models...')

            # Check if models exist
            required_files = [
                'profit_model.joblib', 'profit_scaler.joblib',
                'duration_model.joblib', 'duration_scaler.joblib', 'model_info.json'
            ]
            
            models_exist = all(
                os.path.exists(os.path.join(models_dir, f)) for f in required_files
            )

            if models_exist and not options['force_retrain']:
                self.stdout.write(
                    self.style.SUCCESS('ML models already exist. Use --force-retrain to retrain.')
                )
                return

            # Initialize and train models
            self.stdout.write('Training ML models...')
            ml_module = MenilinksMLModule(data_dir=data_dir)
            ml_module.train_models()
            ml_module.save_models(models_dir)

            # Get model performance
            performance = ml_module.get_model_performance()
            
            self.stdout.write(
                self.style.SUCCESS('ML models trained and saved successfully!')
            )
            
            self.stdout.write('Model Performance:')
            self.stdout.write(f"Profit Model R² Score: {performance['profit_model']['r2_score']:.4f}")
            self.stdout.write(f"Profit Model RMSE: {performance['profit_model']['rmse']:.2f}")
            self.stdout.write(f"Duration Model R² Score: {performance['duration_model']['r2_score']:.4f}")
            self.stdout.write(f"Duration Model RMSE: {performance['duration_model']['rmse']:.2f}")

            # Get feature importance
            importance = ml_module.get_feature_importance()
            
            self.stdout.write('\nTop 5 Feature Importance (Profit Model):')
            profit_importance = list(importance['profit_model'].items())[:5]
            for feature, imp in profit_importance:
                self.stdout.write(f"  {feature}: {imp:.4f}")

            self.stdout.write('\nTop 5 Feature Importance (Duration Model):')
            duration_importance = list(importance['duration_model'].items())[:5]
            for feature, imp in duration_importance:
                self.stdout.write(f"  {feature}: {imp:.4f}")

        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Failed to initialize ML models: {e}')
            )
            raise 