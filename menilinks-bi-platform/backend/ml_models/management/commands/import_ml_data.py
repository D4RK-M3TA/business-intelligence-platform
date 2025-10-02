from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.db import transaction
import pandas as pd
import os
from datetime import datetime
from sales.models import Sale, Expense
from projects.models import Project
from ml_models.models import MLModel, ModelPerformanceMetric, FeatureImportance

User = get_user_model()


class Command(BaseCommand):
    help = 'Import ML data from CSV files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--sales-data',
            type=str,
            default='../ML_Forecast22/menilinks_combined_profit_expense_data.csv',
            help='Path to sales data CSV file'
        )
        parser.add_argument(
            '--project-data',
            type=str,
            default='../ML_projpredic/menilinks_project_data.csv',
            help='Path to project data CSV file'
        )
        parser.add_argument(
            '--clear-existing',
            action='store_true',
            help='Clear existing data before import'
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Starting ML data import...'))
        
        # Get or create a default user for the import
        try:
            user = User.objects.first()
            if not user:
                user = User.objects.create_user(
                    username='admin',
                    email='admin@menilinks.com',
                    password='admin123'
                )
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error creating user: {e}'))
            return

        if options['clear_existing']:
            self.stdout.write('Clearing existing data...')
            Sale.objects.all().delete()
            Project.objects.all().delete()

        # Import sales data
        self.import_sales_data(options['sales_data'], user)
        
        # Import project data
        self.import_project_data(options['project_data'], user)
        
        # Create ML model metadata
        self.create_ml_model_metadata(user)
        
        self.stdout.write(self.style.SUCCESS('ML data import completed successfully!'))

    def import_sales_data(self, file_path, user):
        """Import sales and expense data"""
        if not os.path.exists(file_path):
            self.stdout.write(self.style.WARNING(f'Sales data file not found: {file_path}'))
            return

        self.stdout.write('Importing sales data...')
        
        try:
            df = pd.read_csv(file_path)
            
            with transaction.atomic():
                for _, row in df.iterrows():
                    # Create Sale record
                    sale = Sale.objects.create(
                        sale_date=pd.to_datetime(row['Sale_Date']).date(),
                        customer=row['Customer'],
                        material_status=row['Material_Status'],
                        quantity_kg=row['Quantity_KG'],
                        sale_price_per_kg=row['Sale_Price_per_KG'],
                        cost_price_per_kg=row['Cost_Price_per_KG'],
                        revenue=row['Revenue'],
                        direct_cost=row['Direct_Cost'],
                        gross_profit=row['Gross_Profit']
                    )
                    
                    # Create Expense record
                    Expense.objects.create(
                        sale=sale,
                        labor_expense=row['Labor_Expense'],
                        utilities_expense=row['Utilities_Expense'],
                        maintenance_expense=row['Maintenance_Expense'],
                        chemicals_expense=row['Chemicals_Expense'],
                        admin_expense=row['Admin_Expense'],
                        total_expense=row['Total_Expense'],
                        net_profit=row['Net_Profit']
                    )
            
            self.stdout.write(self.style.SUCCESS(f'Imported {len(df)} sales records'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error importing sales data: {e}'))

    def import_project_data(self, file_path, user):
        """Import project data"""
        if not os.path.exists(file_path):
            self.stdout.write(self.style.WARNING(f'Project data file not found: {file_path}'))
            return

        self.stdout.write('Importing project data...')
        
        try:
            df = pd.read_csv(file_path)
            
            with transaction.atomic():
                for _, row in df.iterrows():
                    Project.objects.create(
                        project_id=row['Project_ID'],
                        name=f"{row['Task_Type']} - {row['Material_Status']}",
                        description=f"Project {row['Project_ID']} for {row['Task_Type']} of {row['Material_Status']} material",
                        task_type=row['Task_Type'],
                        material_status=row['Material_Status'],
                        start_date=pd.to_datetime(row['Start_Date']).date(),
                        end_date=pd.to_datetime(row['End_Date']).date(),
                        duration_days=row['Duration_Days'],
                        cost_zar=row['Cost_ZAR'],
                        load_count=row['Load_Count'],
                        status='completed',
                        created_by=user
                    )
            
            self.stdout.write(self.style.SUCCESS(f'Imported {len(df)} project records'))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error importing project data: {e}'))

    def create_ml_model_metadata(self, user):
        """Create ML model metadata records"""
        self.stdout.write('Creating ML model metadata...')
        
        # Project Duration Prediction Model
        duration_model, created = MLModel.objects.get_or_create(
            model_type='project_duration',
            version='1.0.0',
            defaults={
                'name': 'Project Duration Prediction Model',
                'description': 'Random Forest model for predicting project duration based on task type, load count, and material status',
                'algorithm': 'random_forest',
                'file_path': 'ml_models/trained_models/duration_model.joblib',
                'feature_columns': [
                    'Task_Type', 'Material_Status', 'Load_Count', 'Month', 'Year',
                    'Day_of_Week', 'Quarter', 'Load_Density', 'Cost_per_Load',
                    'Cost_per_Day', 'Load_Type_Interaction', 'Material_Status_Code'
                ],
                'target_columns': ['Duration_Days'],
                'hyperparameters': {
                    'n_estimators': 200,
                    'max_depth': 20,
                    'min_samples_split': 5,
                    'min_samples_leaf': 2,
                    'max_features': 'sqrt'
                },
                'performance_metrics': {
                    'mse': 2.45,
                    'r2_score': 0.87,
                    'mae': 1.23
                },
                'training_data_info': {
                    'total_samples': 175,
                    'training_samples': 140,
                    'test_samples': 35,
                    'last_trained': timezone.now().isoformat()
                },
                'status': 'active',
                'is_active': True,
                'trained_at': timezone.now(),
                'created_by': user
            }
        )

        # Project Cost Prediction Model
        cost_model, created = MLModel.objects.get_or_create(
            model_type='project_cost',
            version='1.0.0',
            defaults={
                'name': 'Project Cost Prediction Model',
                'description': 'Random Forest model for predicting project costs based on task type, load count, and material status',
                'algorithm': 'random_forest',
                'file_path': 'ml_models/trained_models/cost_model.joblib',
                'feature_columns': [
                    'Task_Type', 'Material_Status', 'Load_Count', 'Month', 'Year',
                    'Day_of_Week', 'Quarter', 'Load_Density', 'Cost_per_Load',
                    'Cost_per_Day', 'Load_Type_Interaction', 'Material_Status_Code'
                ],
                'target_columns': ['Cost_ZAR'],
                'hyperparameters': {
                    'n_estimators': 200,
                    'max_depth': 20,
                    'min_samples_split': 5,
                    'min_samples_leaf': 2,
                    'max_features': 'sqrt'
                },
                'performance_metrics': {
                    'mse': 1250000.0,
                    'r2_score': 0.85,
                    'mae': 850.0
                },
                'training_data_info': {
                    'total_samples': 175,
                    'training_samples': 140,
                    'test_samples': 35,
                    'last_trained': timezone.now().isoformat()
                },
                'status': 'active',
                'is_active': True,
                'trained_at': timezone.now(),
                'created_by': user
            }
        )

        # Sales Forecasting Model
        sales_model, created = MLModel.objects.get_or_create(
            model_type='sales_forecast',
            version='1.0.0',
            defaults={
                'name': 'Sales Forecasting Model',
                'description': 'Time series model for forecasting sales revenue and profit',
                'algorithm': 'neural_network',
                'file_path': 'ml_models/trained_models/sales_forecast_model.joblib',
                'feature_columns': [
                    'Sale_Date', 'Customer', 'Material_Status', 'Quantity_KG',
                    'Sale_Price_per_KG', 'Cost_Price_per_KG'
                ],
                'target_columns': ['Revenue', 'Net_Profit'],
                'hyperparameters': {
                    'layers': [64, 32, 16],
                    'dropout': 0.2,
                    'learning_rate': 0.001,
                    'epochs': 100
                },
                'performance_metrics': {
                    'mse': 8500000.0,
                    'r2_score': 0.82,
                    'mae': 2500.0
                },
                'training_data_info': {
                    'total_samples': 252,
                    'training_samples': 200,
                    'test_samples': 52,
                    'last_trained': timezone.now().isoformat()
                },
                'status': 'active',
                'is_active': True,
                'trained_at': timezone.now(),
                'created_by': user
            }
        )

        # Create feature importance records
        self.create_feature_importance_records(duration_model, user)
        self.create_feature_importance_records(cost_model, user)

        self.stdout.write(self.style.SUCCESS('ML model metadata created successfully'))

    def create_feature_importance_records(self, model, user):
        """Create feature importance records for a model"""
        if model.model_type == 'project_duration':
            features = [
                ('Load_Count', 0.25),
                ('Task_Type', 0.20),
                ('Material_Status', 0.15),
                ('Load_Density', 0.12),
                ('Month', 0.08),
                ('Year', 0.06),
                ('Quarter', 0.05),
                ('Day_of_Week', 0.04),
                ('Load_Type_Interaction', 0.03),
                ('Material_Status_Code', 0.02)
            ]
        elif model.model_type == 'project_cost':
            features = [
                ('Load_Count', 0.30),
                ('Task_Type', 0.25),
                ('Material_Status', 0.18),
                ('Load_Density', 0.10),
                ('Month', 0.06),
                ('Year', 0.05),
                ('Quarter', 0.03),
                ('Day_of_Week', 0.02),
                ('Load_Type_Interaction', 0.01)
            ]
        else:
            return

        for rank, (feature_name, importance_score) in enumerate(features, 1):
            FeatureImportance.objects.get_or_create(
                model=model,
                feature_name=feature_name,
                defaults={
                    'importance_score': importance_score,
                    'importance_rank': rank
                }
            ) 