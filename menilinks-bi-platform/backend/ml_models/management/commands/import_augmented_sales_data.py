#!/usr/bin/env python3
"""
Django management command to import augmented sales data from CSV
"""
import os
import csv
import pandas as pd
from datetime import datetime
from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model
from sales.models import Sale
from utils.date_utils import get_cutoff_date

User = get_user_model()

class Command(BaseCommand):
    help = 'Import augmented sales data from CSV file'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv-file',
            type=str,
            default='menilinks_combined_profit_expense_data_augmented.csv',
            help='Path to the CSV file'
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force import even if data exists'
        )

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        force = options['force']
        
        # Get the cutoff date
        cutoff_date = get_cutoff_date()
        self.stdout.write(f"Using cutoff date: {cutoff_date}")
        
        # Check if file exists
        if not os.path.exists(csv_file):
            self.stdout.write(
                self.style.ERROR(f'CSV file not found: {csv_file}')
            )
            return
        
        # Check if data already exists
        if not force and Sale.objects.exists():
            self.stdout.write(
                self.style.WARNING(
                    'Sales data already exists. Use --force to overwrite.'
                )
            )
            return
        
        try:
            with transaction.atomic():
                if force:
                    # Clear existing data
                    Sale.objects.all().delete()
                    self.stdout.write('Cleared existing sales data')
                
                # Import new data
                self.import_sales_data(csv_file, cutoff_date)
                
                self.stdout.write(
                    self.style.SUCCESS('Sales data imported successfully!')
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error importing data: {str(e)}')
            )
            raise

    def import_sales_data(self, csv_file, cutoff_date):
        """Import sales data from CSV"""
        self.stdout.write('Starting data import...')
        
        # Read CSV with pandas for better handling
        df = pd.read_csv(csv_file)
        
        # Convert date column
        df['Sale_Date'] = pd.to_datetime(df['Sale_Date'])
        
        # Filter data up to cutoff date
        df = df[df['Sale_Date'].dt.date <= cutoff_date]
        
        self.stdout.write(f'Found {len(df)} records up to cutoff date {cutoff_date}')
        
        # Get or create a default user for the import
        user, created = User.objects.get_or_create(
            username='system_import',
            defaults={
                'email': 'system@menilinks.com',
                'first_name': 'System',
                'last_name': 'Import',
                'is_staff': False,
                'is_active': False
            }
        )
        
        # Process records in batches
        batch_size = 1000
        total_records = len(df)
        
        for i in range(0, total_records, batch_size):
            batch_df = df.iloc[i:i+batch_size]
            self.process_batch(batch_df, user)
            
            processed = min(i + batch_size, total_records)
            self.stdout.write(f'Processed {processed}/{total_records} records...')
        
        self.stdout.write(f'Successfully imported {total_records} sales records')

    def process_batch(self, batch_df, user):
        """Process a batch of sales records"""
        sales_to_create = []
        
        for _, row in batch_df.iterrows():
            try:
                # Create Sale object
                sale = Sale(
                    sale_date=row['Sale_Date'].date(),
                    customer=row['Customer'],
                    material_status=row['Material_Status'],
                    quantity_kg=float(row['Quantity_KG']),
                    sale_price_per_kg=float(row['Sale_Price_per_KG']),
                    cost_price_per_kg=float(row['Cost_Price_per_KG']),
                    revenue=float(row['Revenue']),
                    direct_cost=float(row['Direct_Cost']),
                    gross_profit=float(row['Gross_Profit']),
                    created_by=user
                )
                sales_to_create.append(sale)
                
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(
                        f'Error processing row: {row.get("Sale_Date", "Unknown")} - {str(e)}'
                    )
                )
                continue
        
        # Bulk create sales records
        if sales_to_create:
            Sale.objects.bulk_create(sales_to_create, ignore_conflicts=True)



