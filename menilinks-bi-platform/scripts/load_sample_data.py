#!/usr/bin/env python3
"""
Sample Data Loader for Menilinks BI Platform
Loads sample data for testing and demonstration purposes
"""

import os
import sys
import django
from datetime import datetime, timedelta
import random
from decimal import Decimal

# Add the backend directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'backend'))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'menilinks_bi.settings')
django.setup()

from django.contrib.auth.models import User
from data_ingestion.models import (
    WeighbridgeLog, CrushStatus, Expense, SalesData, DataSource
)
from analytics.models import KPI, KPIMeasurement, Dashboard, DashboardWidget
from scenarios.models import Scenario, ScenarioVariable, CostScenario, PriceScenario
from alerts.models import AlertRule, AlertNotification
from reporting.models import ReportTemplate, ScheduledReport
from chatbot.models import Intent, Entity, QueryTemplate


def create_sample_users():
    """Create sample users with different roles"""
    users = []
    
    # Create admin user
    admin_user, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@menilinks.com',
            'first_name': 'Admin',
            'last_name': 'User',
            'is_staff': True,
            'is_superuser': True
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
    users.append(admin_user)
    
    # Create operator user
    operator_user, created = User.objects.get_or_create(
        username='operator',
        defaults={
            'email': 'operator@menilinks.com',
            'first_name': 'Plant',
            'last_name': 'Operator'
        }
    )
    if created:
        operator_user.set_password('operator123')
        operator_user.save()
    users.append(operator_user)
    
    # Create manager user
    manager_user, created = User.objects.get_or_create(
        username='manager',
        defaults={
            'email': 'manager@menilinks.com',
            'first_name': 'Operations',
            'last_name': 'Manager'
        }
    )
    if created:
        manager_user.set_password('manager123')
        manager_user.save()
    users.append(manager_user)
    
    print(f"Created {len(users)} sample users")
    return users


def create_sample_data_sources():
    """Create sample data sources"""
    sources = []
    
    source_data = [
        ('weighbridge', 'Weighbridge Logs', 'weighbridge'),
        ('crush', 'Crushing Plant Data', 'crush'),
        ('expense', 'Expense Records', 'expense'),
        ('sales', 'Sales Data', 'sales'),
    ]
    
    for source_type, name, description in source_data:
        source, created = DataSource.objects.get_or_create(
            source_type=source_type,
            defaults={
                'name': name,
                'description': f'Sample {description} data source'
            }
        )
        sources.append(source)
    
    print(f"Created {len(sources)} data sources")
    return sources


def create_sample_weighbridge_data():
    """Create sample weighbridge data"""
    vehicles = ['ABC123', 'DEF456', 'GHI789', 'JKL012', 'MNO345']
    drivers = ['John Smith', 'Jane Doe', 'Bob Johnson', 'Alice Brown', 'Charlie Wilson']
    materials = ['chrome_ore', 'waste', 'overburden']
    locations = ['Pit A', 'Pit B', 'Stockpile', 'Crusher']
    
    weighbridge_data = []
    
    for i in range(100):
        entry_time = datetime.now() - timedelta(days=random.randint(0, 30), hours=random.randint(0, 23))
        exit_time = entry_time + timedelta(minutes=random.randint(15, 45))
        
        gross_weight = Decimal(random.uniform(20.0, 35.0))
        tare_weight = Decimal(random.uniform(8.0, 12.0))
        net_weight = gross_weight - tare_weight
        
        log = WeighbridgeLog.objects.create(
            ticket_number=f"WB{datetime.now().strftime('%Y%m%d')}{i:04d}",
            vehicle_registration=random.choice(vehicles),
            vehicle_type='truck',
            driver_name=random.choice(drivers),
            material_type=random.choice(materials),
            source_location=random.choice(locations),
            destination='Crusher',
            gross_weight=gross_weight,
            tare_weight=tare_weight,
            net_weight=net_weight,
            entry_time=entry_time,
            exit_time=exit_time,
            moisture_content=Decimal(random.uniform(2.0, 8.0)),
            chrome_content=Decimal(random.uniform(30.0, 45.0)) if random.choice(materials) == 'chrome_ore' else None,
            operator=User.objects.first()
        )
        weighbridge_data.append(log)
    
    print(f"Created {len(weighbridge_data)} weighbridge records")
    return weighbridge_data


def create_sample_crush_data():
    """Create sample crushing plant data"""
    statuses = ['running', 'stopped', 'maintenance']
    shifts = ['day', 'night']
    
    crush_data = []
    
    for i in range(200):
        timestamp = datetime.now() - timedelta(hours=random.randint(0, 720))
        
        status = random.choice(statuses)
        feed_rate = Decimal(random.uniform(80.0, 120.0)) if status == 'running' else None
        product_rate = Decimal(random.uniform(75.0, 110.0)) if status == 'running' else None
        power_consumption = Decimal(random.uniform(200.0, 300.0)) if status == 'running' else None
        
        crush = CrushStatus.objects.create(
            timestamp=timestamp,
            status=status,
            feed_rate=feed_rate,
            product_rate=product_rate,
            power_consumption=power_consumption,
            moisture_content=Decimal(random.uniform(2.0, 8.0)),
            crusher_type='Primary Crusher',
            screen_size='50mm',
            shift=random.choice(shifts),
            operator=User.objects.first()
        )
        crush_data.append(crush)
    
    print(f"Created {len(crush_data)} crush status records")
    return crush_data


def create_sample_expense_data():
    """Create sample expense data"""
    categories = ['fuel', 'labor', 'maintenance', 'equipment', 'utilities', 'transport']
    departments = ['Operations', 'Maintenance', 'Transport', 'Administration']
    projects = ['Mining', 'Processing', 'Infrastructure', 'General']
    
    expense_data = []
    
    for i in range(50):
        date = datetime.now().date() - timedelta(days=random.randint(0, 90))
        
        expense = Expense.objects.create(
            date=date,
            category=random.choice(categories),
            description=f"Sample {random.choice(categories)} expense {i+1}",
            amount=Decimal(random.uniform(100.0, 10000.0)),
            currency='ZAR',
            department=random.choice(departments),
            project=random.choice(projects),
            is_approved=random.choice([True, False]),
            created_by=User.objects.first()
        )
        expense_data.append(expense)
    
    print(f"Created {len(expense_data)} expense records")
    return expense_data


def create_sample_sales_data():
    """Create sample sales data"""
    customers = ['Customer A', 'Customer B', 'Customer C', 'Customer D']
    product_types = ['chrome_concentrate', 'chrome_ore', 'by_product']
    
    sales_data = []
    
    for i in range(30):
        date = datetime.now().date() - timedelta(days=random.randint(0, 60))
        
        quantity = Decimal(random.uniform(10.0, 100.0))
        unit_price = Decimal(random.uniform(200.0, 500.0))
        total_amount = quantity * unit_price
        
        sale = SalesData.objects.create(
            date=date,
            product_type=random.choice(product_types),
            quantity=quantity,
            unit_price=unit_price,
            total_amount=total_amount,
            currency='ZAR',
            customer_name=random.choice(customers),
            chrome_content=Decimal(random.uniform(30.0, 45.0)),
            moisture_content=Decimal(random.uniform(2.0, 8.0)),
            delivery_date=date + timedelta(days=random.randint(1, 7)),
            created_by=User.objects.first()
        )
        sales_data.append(sale)
    
    print(f"Created {len(sales_data)} sales records")
    return sales_data


def create_sample_kpis():
    """Create sample KPIs"""
    kpi_data = [
        {
            'name': 'Daily Production',
            'description': 'Total daily production in tons',
            'kpi_type': 'production',
            'calculation_type': 'sum',
            'formula': 'SUM(net_weight)',
            'data_source': 'data_ingestion.WeighbridgeLog',
            'target_field': 'net_weight',
            'target_value': Decimal('1000.0'),
            'unit': 'tons'
        },
        {
            'name': 'Plant Efficiency',
            'description': 'Crushing plant efficiency percentage',
            'kpi_type': 'operational',
            'calculation_type': 'average',
            'formula': 'AVG(efficiency)',
            'data_source': 'data_ingestion.CrushStatus',
            'target_field': 'efficiency',
            'target_value': Decimal('85.0'),
            'unit': '%'
        },
        {
            'name': 'Total Revenue',
            'description': 'Total monthly revenue',
            'kpi_type': 'financial',
            'calculation_type': 'sum',
            'formula': 'SUM(total_amount)',
            'data_source': 'data_ingestion.SalesData',
            'target_field': 'total_amount',
            'target_value': Decimal('500000.0'),
            'unit': 'ZAR'
        }
    ]
    
    kpis = []
    for kpi_info in kpi_data:
        kpi, created = KPI.objects.get_or_create(
            name=kpi_info['name'],
            defaults={
                'description': kpi_info['description'],
                'kpi_type': kpi_info['kpi_type'],
                'calculation_type': kpi_info['calculation_type'],
                'formula': kpi_info['formula'],
                'data_source': kpi_info['data_source'],
                'target_field': kpi_info['target_field'],
                'target_value': kpi_info['target_value'],
                'unit': kpi_info['unit'],
                'created_by': User.objects.first()
            }
        )
        kpis.append(kpi)
    
    print(f"Created {len(kpis)} KPIs")
    return kpis


def create_sample_scenarios():
    """Create sample scenarios"""
    scenarios = []
    
    # Cost scenario
    cost_scenario = Scenario.objects.create(
        name='High Fuel Cost Scenario',
        description='Scenario with 20% increase in fuel costs',
        scenario_type='cost',
        start_date=datetime.now().date(),
        end_date=datetime.now().date() + timedelta(days=365),
        created_by=User.objects.first()
    )
    
    CostScenario.objects.create(
        scenario=cost_scenario,
        fuel_price_change=Decimal('20.0'),
        labor_rate_change=Decimal('5.0'),
        maintenance_cost_change=Decimal('10.0')
    )
    scenarios.append(cost_scenario)
    
    # Price scenario
    price_scenario = Scenario.objects.create(
        name='High Chrome Price Scenario',
        description='Scenario with 30% increase in chrome prices',
        scenario_type='price',
        start_date=datetime.now().date(),
        end_date=datetime.now().date() + timedelta(days=365),
        created_by=User.objects.first()
    )
    
    PriceScenario.objects.create(
        scenario=price_scenario,
        chrome_price_change=Decimal('30.0'),
        by_product_price_change=Decimal('15.0'),
        market_demand_change=Decimal('10.0')
    )
    scenarios.append(price_scenario)
    
    print(f"Created {len(scenarios)} scenarios")
    return scenarios


def create_sample_alert_rules():
    """Create sample alert rules"""
    rules = []
    
    # Production alert
    production_rule = AlertRule.objects.create(
        name='Low Production Alert',
        description='Alert when daily production is below target',
        alert_type='threshold',
        severity='warning',
        data_source='data_ingestion.WeighbridgeLog',
        field_name='net_weight',
        condition_type='less_than',
        threshold_value=Decimal('800.0'),
        check_frequency=60,
        created_by=User.objects.first()
    )
    rules.append(production_rule)
    
    # Cost alert
    cost_rule = AlertRule.objects.create(
        name='High Expense Alert',
        description='Alert when daily expenses exceed budget',
        alert_type='threshold',
        severity='error',
        data_source='data_ingestion.Expense',
        field_name='amount',
        condition_type='greater_than',
        threshold_value=Decimal('50000.0'),
        check_frequency=60,
        created_by=User.objects.first()
    )
    rules.append(cost_rule)
    
    print(f"Created {len(rules)} alert rules")
    return rules


def create_sample_report_templates():
    """Create sample report templates"""
    templates = []
    
    # Daily production report
    daily_report = ReportTemplate.objects.create(
        name='Daily Production Report',
        description='Daily production summary report',
        report_type='production',
        format_type='pdf',
        data_source='data_ingestion.WeighbridgeLog',
        query_config={'date_range': 'daily'},
        is_public=True,
        created_by=User.objects.first()
    )
    templates.append(daily_report)
    
    # Monthly financial report
    financial_report = ReportTemplate.objects.create(
        name='Monthly Financial Report',
        description='Monthly financial summary report',
        report_type='financial',
        format_type='excel',
        data_source='data_ingestion.SalesData',
        query_config={'date_range': 'monthly'},
        is_public=False,
        created_by=User.objects.first()
    )
    templates.append(financial_report)
    
    print(f"Created {len(templates)} report templates")
    return templates


def create_sample_chatbot_data():
    """Create sample chatbot data"""
    # Create intents
    intents = []
    
    intent_data = [
        ('kpi_query', 'KPI Queries', 'kpi'),
        ('sales_forecast', 'Sales Forecasting', 'forecast'),
        ('cost_analysis', 'Cost Analysis', 'analysis'),
        ('report_request', 'Report Requests', 'report')
    ]
    
    for name, description, category in intent_data:
        intent = Intent.objects.create(
            name=name,
            description=description,
            category=category,
            training_phrases=[
                f"What is the {name}?",
                f"Show me {name}",
                f"Get {name} data"
            ],
            response_templates=[
                f"Here is the {name} information: {{data}}"
            ]
        )
        intents.append(intent)
    
    # Create entities
    entities = []
    
    entity_data = [
        ('kpi', 'KPI', 'kpi'),
        ('date', 'Date', 'date'),
        ('time_period', 'Time Period', 'time_period'),
        ('metric', 'Metric', 'metric')
    ]
    
    for name, description, entity_type in entity_data:
        entity = Entity.objects.create(
            name=name,
            description=description,
            entity_type=entity_type,
            synonyms=[name.lower(), name.replace('_', ' ')]
        )
        entities.append(entity)
    
    print(f"Created {len(intents)} intents and {len(entities)} entities")
    return intents, entities


def main():
    """Main function to load all sample data"""
    print("Loading sample data for Menilinks BI Platform...")
    
    try:
        # Create users
        users = create_sample_users()
        
        # Create data sources
        sources = create_sample_data_sources()
        
        # Create sample data
        weighbridge_data = create_sample_weighbridge_data()
        crush_data = create_sample_crush_data()
        expense_data = create_sample_expense_data()
        sales_data = create_sample_sales_data()
        
        # Create KPIs
        kpis = create_sample_kpis()
        
        # Create scenarios
        scenarios = create_sample_scenarios()
        
        # Create alert rules
        alert_rules = create_sample_alert_rules()
        
        # Create report templates
        report_templates = create_sample_report_templates()
        
        # Create chatbot data
        intents, entities = create_sample_chatbot_data()
        
        print("\n✅ Sample data loading completed successfully!")
        print(f"\nSummary:")
        print(f"- Users: {len(users)}")
        print(f"- Data Sources: {len(sources)}")
        print(f"- Weighbridge Records: {len(weighbridge_data)}")
        print(f"- Crush Records: {len(crush_data)}")
        print(f"- Expense Records: {len(expense_data)}")
        print(f"- Sales Records: {len(sales_data)}")
        print(f"- KPIs: {len(kpis)}")
        print(f"- Scenarios: {len(scenarios)}")
        print(f"- Alert Rules: {len(alert_rules)}")
        print(f"- Report Templates: {len(report_templates)}")
        print(f"- Chatbot Intents: {len(intents)}")
        print(f"- Chatbot Entities: {len(entities)}")
        
        print(f"\nDefault login credentials:")
        print(f"- Admin: admin/admin123")
        print(f"- Operator: operator/operator123")
        print(f"- Manager: manager/manager123")
        
    except Exception as e:
        print(f"❌ Error loading sample data: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main() 