import csv
from django.core.management.base import BaseCommand
from sales.models import Sale, Expense
from datetime import datetime

class Command(BaseCommand):
    help = 'Import sales and expense data from CSV file'

    def add_arguments(self, parser):
        parser.add_argument('csv_file', type=str, help='Path to the CSV file')

    def handle(self, *args, **options):
        csv_file = options['csv_file']
        
        with open(csv_file, 'r') as file:
            reader = csv.DictReader(file)
            for row in reader:
                # Create Sale record with Sale ID
                sale, created = Sale.objects.get_or_create(
                    sale_id=row['Sale_ID'],
                    defaults={
                        'sale_date': datetime.strptime(row['Sale_Date'], '%Y-%m-%d').date(),
                        'customer': row['Customer'],
                        'material_status': row['Material_Status'],
                        'quantity_kg': float(row['Quantity_KG']),
                        'sale_price_per_kg': float(row['Sale_Price_per_KG']),
                        'cost_price_per_kg': float(row['Cost_Price_per_KG']),
                        'revenue': float(row['Revenue']),
                        'direct_cost': float(row['Direct_Cost']),
                        'gross_profit': float(row['Gross_Profit'])
                    }
                )
                
                # Update sale_id if it's None (for existing records)
                if not created and not sale.sale_id:
                    sale.sale_id = row['Sale_ID']
                    sale.save()
                
                # Create associated Expense record
                if created:
                    Expense.objects.create(
                        sale=sale,
                        labor_expense=float(row['Labor_Expense']),
                        utilities_expense=float(row['Utilities_Expense']),
                        maintenance_expense=float(row['Maintenance_Expense']),
                        chemicals_expense=float(row['Chemicals_Expense']),
                        admin_expense=float(row['Admin_Expense']),
                        total_expense=float(row['Total_Expense']),
                        net_profit=float(row['Net_Profit'])
                    )
                
                if created:
                    self.stdout.write(f'Created new sale {row["Sale_ID"]}')
                else:
                    self.stdout.write(f'Updated existing sale {row["Sale_ID"]}')
                
        self.stdout.write(self.style.SUCCESS('Successfully imported sales and expense data')) 