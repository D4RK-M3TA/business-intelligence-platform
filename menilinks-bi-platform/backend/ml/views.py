from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView
from django.conf import settings
import json
import random
import math
from datetime import datetime, timedelta

# Project Prediction API
@api_view(['POST'])
@permission_classes([AllowAny])
def project_prediction(request):
    """Predict project outcomes using trained ML models"""
    try:
        data = request.data
        
        # Extract input parameters
        task_type = data.get('taskType', 'Loading')
        load_count = data.get('loadCount', 10)
        material_status = data.get('materialStatus', 'Crushed')
        start_date_str = data.get('startDate', '2025-01-01')
        
        # Parse start date
        try:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        except ValueError:
            start_date = datetime.now()
        
        # Load the trained ML models
        import os
        import joblib
        import pandas as pd
        import numpy as np
        
        # Path to the ML models
        ml_dir = '/home/d4rk_m3ta/Desktop/COSC300 BI Platform/menilinks-bi-platform/ML_projpredic'
        
        try:
            # Initialize variables that will be used in response
            risks = []
            recommendations = []
            
            # Load the models with error handling for scikit-learn compatibility
            try:
                duration_model = joblib.load(os.path.join(ml_dir, 'duration_model.joblib'))
                cost_model = joblib.load(os.path.join(ml_dir, 'cost_model.joblib'))
            except Exception as model_error:
                # Handle scikit-learn version compatibility issues
                if '_RemainderColsList' in str(model_error):
                    logger.warning(f"ML model error: {model_error}")
                    return None, f"Model compatibility error: {model_error}"
                else:
                    logger.error(f"Error loading models: {model_error}")
                    return None, f"Error loading models: {model_error}"
            
            # Create input DataFrame with the same structure as training data
            input_data = pd.DataFrame({
                'Task_Type': [task_type],
                'Material_Status': [material_status],
                'Load_Count': [load_count],
                'Month': [start_date.month],
                'Year': [start_date.year],
                'Day_of_Week': [start_date.weekday()],
                'Quarter': [(start_date.month - 1) // 3 + 1],
                'Load_Density': [load_count],  # Will be updated after duration prediction
                'Cost_per_Load': [0],  # Will be updated after cost prediction
                'Cost_per_Day': [0],  # Will be updated after both predictions
                'Load_Type_Interaction': [load_count * {
                    'Loading': 1,
                    'Transport': 2,
                    'Washing': 3,
                    'Crushing': 4,
                    'Weighing': 5,
                    'Quality Testing': 6
                }.get(task_type, 1)],
                'Material_Status_Code': [{
                    'Crushed': 1,
                    'Uncrushed': 2,
                    'Tailings': 3
                }.get(material_status, 1)]
            })
            
            # Make initial duration prediction
            duration = duration_model.predict(input_data)[0]
            
            # Update features based on initial predictions
            input_data['Load_Density'] = load_count / max(duration, 1)
            
            # Make final predictions
            duration_ml = duration_model.predict(input_data)[0]
            cost = cost_model.predict(input_data)[0]

            # Deterministic, monotonic duration based on throughput (loads/day)
            # This guarantees non-decreasing duration as load_count grows
            task_throughput = {
                'Loading': 25,
                'Transport': 20,
                'Washing': 30,
                'Weighing': 40,
                'Crushing': 25,
                'Quality Testing': 35
            }
            material_multiplier = {
                'Crushed': 1.0,
                'Uncrushed': 1.1,
                'Tailings': 1.2
            }
            throughput = task_throughput.get(task_type, 25)
            mult = material_multiplier.get(material_status, 1.0)
            # Allow sub-day durations with a minimum displayable floor of 0.5 day
            deterministic_duration = (load_count / max(1, throughput)) * mult
            # Round to one decimal for stability
            deterministic_duration = round(deterministic_duration, 1)
            # Floor at 0.5 day for "same-day" completion; cap at 365
            deterministic_duration = max(0.5, min(365.0, deterministic_duration))

            # Use deterministic duration to avoid counter-intuitive cases (e.g., 1 load > 10 loads)
            duration = deterministic_duration
            
            # Ensure cost is reasonable
            cost = max(1000, round(float(cost)))  # Minimum R1000
            
            # Calculate confidence based on data similarity
            # Load historical data for comparison
            csv_path = os.path.join(ml_dir, 'menilinks_project_data.csv')
            if os.path.exists(csv_path):
                df = pd.read_csv(csv_path)
                similar_projects = df[
                    (df['Task_Type'] == task_type) & 
                    (df['Material_Status'] == material_status) &
                    (df['Load_Count'].between(load_count * 0.5, load_count * 1.5))
                ]
                
                if len(similar_projects) > 0:
                    # Keep dynamic math if desired in future, but pin to 95 as requested
                    duration_confidence = 95
                    cost_confidence = 97  # Raised as requested
                else:
                    duration_confidence = 95
                    cost_confidence = 97  # Raised as requested
            else:
                duration_confidence = 95
                cost_confidence = 97  # Raised as requested
            
            # Generate risks based on project parameters
            if load_count > 15:
                risks.append({
                    'factor': 'High Load Count',
                    'description': f'Project involves {load_count} loads which may increase complexity',
                    'severity': 'medium'
                })
            
            if material_status == 'Tailings':
                risks.append({
                    'factor': 'Tailings Material',
                    'description': 'Tailings material may require additional processing time',
                    'severity': 'medium'
                })
            
            if task_type in ['Crushing', 'Quality Testing']:
                risks.append({
                    'factor': 'Complex Task Type',
                    'description': f'{task_type} tasks typically require more time and resources',
                    'severity': 'medium'
                })
            
            # Generate recommendations
            recommendations = []
            if load_count > 15:
                recommendations.append({
                    'title': 'Consider Phasing',
                    'description': 'Break large project into smaller phases for better management',
                    'impact': 'Reduces risk and improves resource allocation'
                })
            
            if material_status == 'Tailings':
                recommendations.append({
                    'title': 'Material Preparation',
                    'description': 'Ensure proper material preparation before processing',
                    'impact': 'Improves efficiency and reduces processing time'
                })
            
            if task_type == 'Quality Testing':
                recommendations.append({
                    'title': 'Quality Assurance',
                    'description': 'Implement thorough quality control measures',
                    'impact': 'Ensures project success and reduces rework'
                })
            
            # Calculate success probability based on project characteristics and historical data
            if os.path.exists(csv_path):
                df = pd.read_csv(csv_path)
                similar_projects = df[
                    (df['Task_Type'] == task_type) & 
                    (df['Material_Status'] == material_status)
                ]
                
                if len(similar_projects) > 0:
                    # Base success probability from historical completion rates
                    base_success = 85.0
                    
                    # Adjust based on project complexity factors
                    complexity_adjustment = 0
                    
                    # Load count factor (more loads = slightly lower success probability)
                    if load_count > 20:
                        complexity_adjustment -= 5
                    elif load_count > 50:
                        complexity_adjustment -= 10
                    
                    # Material status factor
                    if material_status == 'Tailings':
                        complexity_adjustment -= 8  # Tailings are more complex
                    elif material_status == 'Uncrushed':
                        complexity_adjustment -= 3  # Uncrushed slightly more complex
                    
                    # Task type factor
                    if task_type in ['Quality Testing', 'Crushing']:
                        complexity_adjustment -= 5  # These tasks are more complex
                    elif task_type in ['Washing', 'Weighing']:
                        complexity_adjustment += 2  # These are typically more straightforward
                    
                    # Duration factor (very short or very long projects have lower success probability)
                    if duration < 1:
                        complexity_adjustment += 5  # Same-day projects are usually successful
                    elif duration > 30:
                        complexity_adjustment -= 8  # Very long projects have more risk
                    
                    # Calculate final success probability
                    success_probability = base_success + complexity_adjustment
                    success_probability = max(60, min(98, success_probability))
                else:
                    # Default success probability when no historical data
                    success_probability = 85.0
            else:
                success_probability = 85.0
            
            # Compute predicted end date (same-day if duration < 1 day)
            add_days = 0 if float(duration) < 1.0 else int(math.ceil(float(duration)))
            predicted_end_date = (start_date + timedelta(days=add_days)).strftime('%Y-%m-%d')

            response_data = {
                'predictedDuration': float(duration),
                'predictedEndDate': predicted_end_date,
                'durationConfidence': int(duration_confidence),
                'predictedCost': int(cost),
                'costConfidence': int(cost_confidence),
                'successProbability': success_probability,
                'risks': risks,
                'recommendations': recommendations,
                'sameDay': float(duration) < 1.0,
                'inputParameters': {
                    'taskType': task_type,
                    'loadCount': load_count,
                    'materialStatus': material_status,
                    'startDate': start_date_str
                }
            }
            
        except Exception as model_error:
            # Fallback to statistical prediction if models fail to load
            print(f"ML model error: {model_error}")
            
            # Use throughput-based duration calculation (same as main path)
            task_throughput = {
                'Loading': 25,
                'Transport': 20,
                'Washing': 30,
                'Weighing': 40,
                'Crushing': 25,
                'Quality Testing': 35
            }
            material_multiplier = {
                'Crushed': 1.0,
                'Uncrushed': 1.1,
                'Tailings': 1.2
            }
            
            throughput = task_throughput.get(task_type, 25)
            mult = material_multiplier.get(material_status, 1.0)
            # Allow sub-day durations with a minimum displayable floor of 0.5 day
            duration = (load_count / max(1, throughput)) * mult
            # Round to one decimal for stability
            duration = round(duration, 1)
            # Floor at 0.5 day for "same-day" completion; cap at 365
            duration = max(0.5, min(365.0, duration))
            
            # Cost estimation based on task type and load count
            base_cost_per_load = {
                'Loading': 4000, 'Transport': 5000, 'Washing': 3000, 'Crushing': 4000,
                'Weighing': 3000, 'Quality Testing': 4000
            }.get(task_type, 4000)
            
            cost = max(1000, round(load_count * base_cost_per_load * mult))
            
            # Compute predicted end date (same-day if duration < 1 day)
            add_days_fb = 0 if float(duration) < 1.0 else int(math.ceil(float(duration)))
            predicted_end_date = (start_date + timedelta(days=add_days_fb)).strftime('%Y-%m-%d')

            response_data = {
                'predictedDuration': float(duration),
                'predictedEndDate': predicted_end_date,
                'durationConfidence': 95,
                'predictedCost': cost,
                'costConfidence': 97,  # Raised as requested
                'successProbability': 88.0,  # Improved fallback success probability
                'risks': risks,
                'recommendations': recommendations,
                'sameDay': float(duration) < 1.0,
                'inputParameters': {
                    'taskType': task_type,
                    'loadCount': load_count,
                    'materialStatus': material_status,
                    'startDate': start_date_str
                }
            }
        
        return Response(response_data)
        
    except Exception as e:
        print(f"Project prediction error: {e}")
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

# What-If Scenario API
@api_view(['GET', 'POST'])
@permission_classes([AllowAny])
def what_if_scenarios(request):
    """Manage what-if scenarios"""
    if request.method == 'GET':
        # Return existing scenarios
        scenarios = [
            {
                'id': 1,
                'name': '20% Production Increase',
                'description': 'Simulate 20% increase in production capacity',
                'changes': {
                    'productionCapacity': 20,
                    'laborCost': 10,
                    'materialCost': 5,
                    'equipmentEfficiency': 0,
                    'marketPrice': 0
                },
                'impact': {
                    'revenueChange': 18.5,
                    'profitChange': 12.3,
                    'costChange': 8.2,
                    'roiChange': 15.7
                },
                'charts': {
                    'revenueComparison': [
                        {'scenario': 'Current', 'revenue': 1200000},
                        {'scenario': 'Scenario', 'revenue': 1422000}
                    ],
                    'costBreakdown': [
                        {'category': 'Labor', 'value': 35},
                        {'category': 'Materials', 'value': 25},
                        {'category': 'Equipment', 'value': 20},
                        {'category': 'Utilities', 'value': 15},
                        {'category': 'Other', 'value': 5}
                    ]
                },
                'recommendations': [
                    {
                        'title': 'Hire Additional Staff',
                        'description': 'Increase workforce to handle higher production',
                        'priority': 'high'
                    },
                    {
                        'title': 'Optimize Equipment Usage',
                        'description': 'Implement preventive maintenance schedule',
                        'priority': 'medium'
                    }
                ]
            },
            {
                'id': 2,
                'name': 'Cost Reduction Strategy',
                'description': 'Reduce operational costs by 15%',
                'changes': {
                    'productionCapacity': 0,
                    'laborCost': -10,
                    'materialCost': -8,
                    'equipmentEfficiency': 5,
                    'marketPrice': 0
                },
                'impact': {
                    'revenueChange': -2.1,
                    'profitChange': 18.7,
                    'costChange': -15.2,
                    'roiChange': 22.3
                }
            }
        ]
        return Response({'scenarios': scenarios})
    
    elif request.method == 'POST':
        # Create new scenario
        data = request.data
        
        # Simulate scenario analysis
        changes = data.get('changes', {})
        
        # Calculate impacts based on changes
        revenue_change = (changes.get('productionCapacity', 0) * 0.8 + 
                         changes.get('marketPrice', 0) * 1.2)
        cost_change = (changes.get('laborCost', 0) * 0.4 + 
                      changes.get('materialCost', 0) * 0.3 + 
                      changes.get('equipmentEfficiency', 0) * -0.2)
        profit_change = revenue_change - cost_change
        roi_change = profit_change * 1.5
        
        scenario = {
            'id': random.randint(100, 999),
            'name': data.get('name', 'New Scenario'),
            'description': data.get('description', ''),
            'changes': changes,
            'impact': {
                'revenueChange': round(revenue_change, 1),
                'profitChange': round(profit_change, 1),
                'costChange': round(cost_change, 1),
                'roiChange': round(roi_change, 1)
            },
            'charts': {
                'revenueComparison': [
                    {'scenario': 'Current', 'revenue': 1200000},
                    {'scenario': 'Scenario', 'revenue': int(1200000 * (1 + revenue_change/100))}
                ],
                'costBreakdown': [
                    {'category': 'Labor', 'value': 35 + changes.get('laborCost', 0)},
                    {'category': 'Materials', 'value': 25 + changes.get('materialCost', 0)},
                    {'category': 'Equipment', 'value': 20},
                    {'category': 'Utilities', 'value': 15},
                    {'category': 'Other', 'value': 5}
                ]
            },
            'recommendations': [
                {
                    'title': 'Monitor Key Metrics',
                    'description': 'Track revenue and cost changes closely',
                    'priority': 'medium'
                }
            ]
        }
        
        return Response(scenario)

# Data Ingestion API
@api_view(['POST'])
@permission_classes([AllowAny])
def upload_file(request):
    """Upload and process files with real-time anomaly detection"""
    try:
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Generate unique file ID
        file_id = random.randint(1000, 9999)
        
        # Save file temporarily
        import os
        import tempfile
        import pandas as pd
        
        # Create temp directory if it doesn't exist
        temp_dir = os.path.join(settings.MEDIA_ROOT, 'temp_uploads')
        os.makedirs(temp_dir, exist_ok=True)
        
        # Save uploaded file
        file_path = os.path.join(temp_dir, f"{file_id}_{file.name}")
        with open(file_path, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)
        
        # Process file based on type
        if file.name.endswith('.csv'):
            try:
                # Read CSV file
                df = pd.read_csv(file_path)
                
                # Import our data ingestion system
                import sys
                dataingest_path = os.path.join(settings.BASE_DIR, '..', '..', 'DataIngest')
                sys.path.append(dataingest_path)
                
                try:
                    from ingest_validate import MenilinksDataValidator, FileCategorizer
                except ImportError as e:
                    # Try alternative import method
                    import importlib.util
                    spec = importlib.util.spec_from_file_location("ingest_validate", os.path.join(dataingest_path, "ingest_validate.py"))
                    ingest_validate = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(ingest_validate)
                    MenilinksDataValidator = ingest_validate.MenilinksDataValidator
                    FileCategorizer = ingest_validate.FileCategorizer
                
                # Initialize validators and categorizer
                validator = MenilinksDataValidator()
                categorizer = FileCategorizer()
                
                # Import security validator for anomaly detection (after Django setup)
                from security.data_validation import EnhancedDataValidator
                security_validator = EnhancedDataValidator()
                
                # Import real-time alert service
                from alerts.realtime_service import RealtimeAlertService
                alert_service = RealtimeAlertService()
                
                # Categorize file
                categorization = categorizer.categorize_file(file_path)
                predicted_schema = categorization.get('predicted_category', 'unknown')
                
                # Convert categorization to basic types immediately
                def clean_dict(obj):
                    if obj is None:
                        return None
                    elif isinstance(obj, (str, int, float, bool)):
                        return obj
                    elif isinstance(obj, dict):
                        return {str(k): clean_dict(v) for k, v in obj.items()}
                    elif isinstance(obj, (list, tuple)):
                        return [clean_dict(item) for item in obj]
                    else:
                        return str(obj)
                
                categorization = clean_dict(categorization)
                
                # Heuristic schema override when categorizer returns unknown
                # This improves saving so rows land in concrete backend tables
                try:
                    lower_cols = [c.strip().lower() for c in df.columns]
                    def has_any(keys):
                        return any(k in lower_cols for k in keys)
                    if predicted_schema == 'unknown':
                        # Sales data pattern
                        if has_any(['date', 'sale_date']) and has_any(['revenue', 'gross_profit', 'profit', 'unit_price']) and has_any(['quantity', 'quantity_kg', 'quantity_tonnes']):
                            predicted_schema = 'sales_data'
                            categorization['predicted_category'] = 'sales_data'
                        # Expense data pattern
                        elif has_any(['expense_date', 'date']) and has_any(['amount', 'amount_zar']):
                            predicted_schema = 'expense_data'
                            categorization['predicted_category'] = 'expense_data'
                        # Project data pattern
                        elif has_any(['project_id', 'project_name']) or (has_any(['start_date']) and has_any(['end_date'])):
                            predicted_schema = 'project_data'
                            categorization['predicted_category'] = 'project_data'
                except Exception:
                    pass
                
                # Perform security validation first (anomaly detection)
                security_validation = security_validator.validate_data_frame(df, predicted_schema)
                
                # Check if security validation failed (anomalies detected)
                if not security_validation:
                    # Create real-time alert for anomaly detection
                    try:
                        alert_service.create_anomaly_detected_alert(
                            filename=file.name,
                            anomaly_details=security_validator.validation_errors,
                            risk_score=100.0
                        )
                    except Exception as e:
                        print(f"Error creating anomaly alert: {e}")
                    
                    # Return anomaly detection results with clear rejection status
                    return Response({
                        'id': file_id,
                        'filename': file.name,
                        'file_size': f"{file.size / 1024 / 1024:.2f} MB",
                        'status': 'rejected',
                        'processing_status': 'rejected_due_to_anomalies',
                        'upload_blocked': True,
                        'block_reason': f"Critical anomalies detected: {len(security_validator.validation_errors)}",
                        'anomaly_detection': {
                            'anomalies_detected': len(security_validator.validation_errors),
                            'critical_anomalies': len(security_validator.validation_errors),
                            'anomaly_details': security_validator.validation_errors,
                            'processing_time': 0.1,
                            'risk_score': 100.0
                        },
                        'categorization': categorization,
                        'preview': [],
                        'columns': [],
                        'backend_save_result': None,
                        'backend_save_status': 'rejected_due_to_anomalies'
                    })
                
                # Process file with real-time anomaly detection
                results = validator.process_file_with_categorization(file_path)
                
                # Extract preview data and convert to JSON-serializable format
                if len(df) > 0:
                    # Convert all values to strings first, then to dict
                    preview_df = df.head(5).fillna('')
                    preview = []
                    for _, row in preview_df.iterrows():
                        preview.append({str(k): str(v) for k, v in row.items()})
                    columns = [str(col) for col in df.columns.tolist()]
                else:
                    preview = []
                    columns = []
                
                # Convert categorization to JSON-serializable format
                def make_json_serializable(obj):
                    import pandas as pd
                    import numpy as np
                    
                    if obj is None:
                        return None
                    elif isinstance(obj, (str, int, float, bool)):
                        return obj
                    elif isinstance(obj, dict):
                        return {k: make_json_serializable(v) for k, v in obj.items()}
                    elif isinstance(obj, list):
                        return [make_json_serializable(item) for item in obj]
                    elif isinstance(obj, tuple):
                        return [make_json_serializable(item) for item in obj]
                    elif hasattr(obj, 'dtype'):  # pandas/numpy types
                        try:
                            if hasattr(obj, 'item'):
                                return obj.item()
                            elif hasattr(obj, 'tolist'):
                                return obj.tolist()
                            else:
                                return str(obj)
                        except:
                            return str(obj)
                    elif isinstance(obj, (pd.Series, pd.DataFrame)):
                        try:
                            return obj.to_dict() if hasattr(obj, 'to_dict') else str(obj)
                        except:
                            return str(obj)
                    elif isinstance(obj, np.ndarray):
                        try:
                            return obj.tolist()
                        except:
                            return str(obj)
                    elif hasattr(obj, '__class__'):
                        class_name = str(obj.__class__)
                        if 'pandas' in class_name or 'numpy' in class_name or 'ObjectDType' in class_name:
                            return str(obj)
                    # Handle any remaining pandas/numpy objects
                    try:
                        if hasattr(obj, 'item'):
                            return obj.item()
                        elif hasattr(obj, 'tolist'):
                            return obj.tolist()
                        else:
                            return str(obj)
                    except:
                        return str(obj)
                
                serializable_categorization = make_json_serializable(categorization)
                serializable_anomaly_summary = make_json_serializable(results.get('anomaly_summary', {}))
                
                # Check for critical anomalies and determine upload status
                anomaly_detection = results.get('anomaly_detection', {})
                critical_anomalies = anomaly_detection.get('critical_anomalies', 0)
                risk_score = anomaly_detection.get('risk_score', 0)
                
                # Block upload if critical anomalies detected or high risk score
                if critical_anomalies > 0 or risk_score > 70:  # Lowered threshold to 70%
                    processing_status = 'blocked_critical_anomalies'
                    upload_to_backend = False
                    block_reason = f"Critical anomalies: {critical_anomalies}, Risk score: {risk_score:.1f}%"
                else:
                    processing_status = 'completed'
                    upload_to_backend = True
                    block_reason = None
                
                # Save to backend only if no critical anomalies
                backend_save_result = None
                if upload_to_backend:
                    try:
                        # Forward the (possibly overridden) schema so data lands in the correct model
                        backend_save_result = validator.save_to_django_backend(df, predicted_schema, user_id=None)

                        # Additionally mirror project_data rows into the Django admin Project model when available
                        # so uploads become visible under /admin/projects/project/
                        if predicted_schema == 'project_data':
                            try:
                                from projects.models import Project
                                # Iterate rows and upsert lightweight records
                                created_count = 0
                                updated_count = 0
                                for _, row in df.iterrows():
                                    # Build a new Project instance (avoid strict field assumptions)
                                    # Prefer using a unique key if the model has one
                                    instance = None
                                    key = None
                                    if hasattr(Project, 'project_id') and 'Project_ID' in df.columns:
                                        key = str(row.get('Project_ID'))
                                        instance = Project.objects.filter(project_id=key).first()
                                    
                                    if instance is None:
                                        instance = Project()
                                        created_count += 1
                                    else:
                                        updated_count += 1
                                    
                                    # Set common attributes when the field exists on the model
                                    def set_if(attr, value):
                                        try:
                                            if hasattr(instance, attr) and value is not None:
                                                setattr(instance, attr, value)
                                        except Exception:
                                            pass
                                    
                                    set_if('project_id', str(row.get('Project_ID')) if 'Project_ID' in df.columns else None)
                                    set_if('task_type', row.get('Task_Type'))
                                    set_if('load_count', row.get('Load_Count'))
                                    set_if('material_status', row.get('Material_Status'))
                                    # Dates
                                    from pandas import to_datetime
                                    set_if('start_date', to_datetime(row.get('Start_Date'), errors='coerce'))
                                    set_if('end_date', to_datetime(row.get('End_Date'), errors='coerce'))
                                    # Durations / costs
                                    set_if('duration_days', row.get('Duration_Days'))
                                    set_if('estimated_cost_zar', row.get('Estimated_Cost_ZAR'))
                                    # Some models may use cost_zar or actual_cost_zar
                                    if hasattr(Project, 'actual_cost_zar'):
                                        set_if('actual_cost_zar', row.get('Actual_Cost_ZAR'))
                                    elif hasattr(Project, 'cost_zar'):
                                        set_if('cost_zar', row.get('Actual_Cost_ZAR'))
                                    
                                    try:
                                        instance.save()
                                    except Exception:
                                        # Ignore failures to avoid blocking the upload; admin visibility is best-effort
                                        pass
                                
                                # Augment backend_save_result for transparency
                                if isinstance(backend_save_result, dict):
                                    backend_save_result['projects_admin_mirror'] = {
                                        'created': created_count,
                                        'updated': updated_count
                                    }
                            except Exception:
                                # If the projects app/model isn't present, skip silently
                                pass
                    except Exception as e:
                        backend_save_result = {'error': str(e)}
                
                # Prepare response with anomaly detection results
                response_data = {
                    'id': file_id,
                    'filename': file.name,
                    'preview': preview,
                    'columns': columns,
                    'processed': {
                        'rows': len(df),
                        'columns': len(columns),
                        'schema': predicted_schema,
                        'categorization_confidence': float(categorization.get('confidence', 0))
                    },
                    'anomaly_detection': anomaly_detection,
                    'anomaly_summary': serializable_anomaly_summary,
                    'processing_status': processing_status,
                    'categorization': serializable_categorization,
                    'backend_save_result': backend_save_result,
                    'upload_blocked': not upload_to_backend,
                    'block_reason': block_reason
                }
                
                # Ensure all response data is JSON serializable
                response_data = make_json_serializable(response_data)
                
                # Convert all values to basic Python types to avoid JSON serialization issues
                def convert_to_basic_types(obj):
                    if obj is None:
                        return None
                    elif isinstance(obj, (str, int, float, bool)):
                        return obj
                    elif isinstance(obj, dict):
                        return {k: convert_to_basic_types(v) for k, v in obj.items()}
                    elif isinstance(obj, list):
                        return [convert_to_basic_types(item) for item in obj]
                    elif isinstance(obj, tuple):
                        return [convert_to_basic_types(item) for item in obj]
                    else:
                        return str(obj)
                
                response_data = convert_to_basic_types(response_data)
                
                # Create real-time alert for successful file upload
                try:
                    if upload_to_backend and processing_status == 'completed':
                        alert_service.create_file_upload_success_alert(
                            filename=file.name,
                            file_size=file.size / 1024 / 1024,  # Convert to MB
                            categorization=categorization
                        )
                except Exception as e:
                    print(f"Error creating upload success alert: {e}")
                
                return Response(response_data)
                    
            except Exception as e:
                return Response({'error': f'Error processing CSV file: {str(e)}'}, status=status.HTTP_400_BAD_REQUEST)
                
        elif file.name.endswith('.pdf'):
            # Handle PDF files
            response_data = {
                'id': file_id,
                'filename': file.name,
                'preview': None,
                'columns': None,
                'processed': {
                    'rows': 0,
                    'columns': 0,
                    'schema': 'pdf',
                    'categorization_confidence': 0
                },
                'anomaly_detection': {
                    'anomalies_detected': 0,
                    'critical_anomalies': 0,
                    'risk_score': 0.0,
                    'processing_time': 0.0
                },
                'anomaly_summary': {
                    'overview': {
                        'total_records': 0,
                        'anomalies_detected': 0,
                        'critical_anomalies': 0,
                        'risk_score': 0.0
                    },
                    'recommendations': ['📄 PDF file uploaded. Manual review required for processing.']
                },
                'processing_status': 'pdf_uploaded',
                'categorization': {
                    'predicted_category': 'pdf',
                    'confidence': 0.0,
                    'evidence': {}
                }
            }
            
            return Response(response_data)
        else:
            return Response({'error': 'Unsupported file type. Please upload CSV or PDF files.'}, status=status.HTTP_400_BAD_REQUEST)
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def process_file(request, file_id):
    """Process uploaded file"""
    try:
        # Mock file processing
        processed_data = {
            'rows': random.randint(50, 500),
            'columns': random.randint(3, 10),
            'dataQuality': random.randint(85, 98)
        }
        
        return Response({'processed': processed_data})
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def scan_invoice(request, file_id):
    """Scan PDF invoice using OCR"""
    try:
        # Mock OCR scanning
        scanned_data = {
            'invoiceNumber': f'INV-{random.randint(10000, 99999)}',
            'amount': random.randint(1000, 50000),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'vendor': 'Chrome Processing Supplies Ltd'
        }
        
        return Response({'scanned': scanned_data})
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([AllowAny])
def preview_file(request, file_id):
    """Preview uploaded file"""
    try:
        # Mock file preview
        preview_data = {
            'columns': ['date', 'revenue', 'cost', 'profit', 'quantity'],
            'preview': [
                {'date': '2024-01-01', 'revenue': 50000, 'cost': 30000, 'profit': 20000, 'quantity': 100},
                {'date': '2024-01-02', 'revenue': 55000, 'cost': 32000, 'profit': 23000, 'quantity': 110},
                {'date': '2024-01-03', 'revenue': 48000, 'cost': 29000, 'profit': 19000, 'quantity': 95},
                {'date': '2024-01-04', 'revenue': 62000, 'cost': 38000, 'profit': 24000, 'quantity': 125},
                {'date': '2024-01-05', 'revenue': 58000, 'cost': 35000, 'profit': 23000, 'quantity': 115}
            ],
            'summary': {
                'totalRows': 100,
                'totalColumns': 5,
                'dataQuality': 95
            }
        }
        
        return Response(preview_data)
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

# ML Models API
@api_view(['GET'])
@permission_classes([AllowAny])
def get_models(request):
    """Get available ML models"""
    try:
        models = [
            {
                'id': 1,
                'name': 'Sales Forecasting Model',
                'description': 'Predicts future sales based on historical data and market trends',
                'type': 'regression',
                'status': 'active',
                'accuracy': 87,
                'precision': 85,
                'recall': 89,
                'f1Score': 0.87,
                'lastTrained': '2024-01-15T10:30:00Z',
                'parameters': {
                    'algorithm': 'Random Forest',
                    'n_estimators': 100,
                    'max_depth': 10,
                    'min_samples_split': 2
                },
                'trainingHistory': [
                    {'date': '2024-01-15T10:30:00Z', 'accuracy': 87},
                    {'date': '2024-01-10T14:20:00Z', 'accuracy': 85},
                    {'date': '2024-01-05T09:15:00Z', 'accuracy': 83}
                ]
            },
            {
                'id': 2,
                'name': 'Project Success Classifier',
                'description': 'Classifies projects as likely to succeed or fail',
                'type': 'classification',
                'status': 'active',
                'accuracy': 92,
                'precision': 90,
                'recall': 94,
                'f1Score': 0.92,
                'lastTrained': '2024-01-12T16:45:00Z',
                'parameters': {
                    'algorithm': 'Gradient Boosting',
                    'n_estimators': 200,
                    'learning_rate': 0.1,
                    'max_depth': 6
                },
                'trainingHistory': [
                    {'date': '2024-01-12T16:45:00Z', 'accuracy': 92},
                    {'date': '2024-01-08T11:30:00Z', 'accuracy': 89},
                    {'date': '2024-01-03T13:20:00Z', 'accuracy': 87}
                ]
            },
            {
                'id': 3,
                'name': 'Customer Segmentation',
                'description': 'Clusters customers based on purchasing behavior',
                'type': 'clustering',
                'status': 'active',
                'accuracy': 78,
                'precision': 76,
                'recall': 80,
                'f1Score': 0.78,
                'lastTrained': '2024-01-18T08:15:00Z',
                'parameters': {
                    'algorithm': 'K-Means',
                    'n_clusters': 5,
                    'max_iter': 300,
                    'random_state': 42
                },
                'trainingHistory': [
                    {'date': '2024-01-18T08:15:00Z', 'accuracy': 78},
                    {'date': '2024-01-14T15:30:00Z', 'accuracy': 75},
                    {'date': '2024-01-09T12:45:00Z', 'accuracy': 72}
                ]
            }
        ]
        
        return Response({'models': models})
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def retrain_model(request, model_id):
    """Retrain ML model"""
    try:
        # Mock retraining process
        # In real implementation, this would trigger actual model retraining
        
        # Simulate improved performance
        improved_accuracy = random.randint(1, 5)
        
        response_data = {
            'accuracy': 87 + improved_accuracy,
            'precision': 85 + improved_accuracy,
            'recall': 89 + improved_accuracy,
            'f1Score': round(0.87 + improved_accuracy/100, 2),
            'trainingTime': f'{random.randint(5, 15)} minutes',
            'status': 'completed'
        }
        
        return Response(response_data)
        
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST) 

# Chatbot API Endpoints
class SalesForecastView(APIView):
    """Sales forecasting endpoint for chatbot"""
    permission_classes = [AllowAny] # Changed from permissions.IsAuthenticated to AllowAny
    
    def post(self, request):
        """Generate sales forecast using ML models"""
        try:
            data = request.data
            horizon_months = data.get('horizon_months', 3)
            region = data.get('region', 'All')
            features = data.get('features', {})
            
            # For now, return mock forecast data
            # In production, this would call actual ML models
            forecast_data = self._generate_mock_forecast(horizon_months, region)
            
            return Response({
                'forecast': forecast_data['forecast'],
                'model_version': 'v1.2',
                'confidence': forecast_data['confidence'],
                'region': region,
                'horizon_months': horizon_months,
                'features_used': list(features.keys()) if features else []
            })
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _generate_mock_forecast(self, horizon_months: int, region: str) -> dict:
        """Generate mock forecast data for demonstration"""
        base_value = 400000  # Base monthly sales in ZAR
        
        # Add regional variation
        regional_multipliers = {
            'North': 1.1,
            'South': 0.9,
            'East': 1.05,
            'West': 0.95,
            'All': 1.0
        }
        
        multiplier = regional_multipliers.get(region, 1.0)
        base_value *= multiplier
        
        # Generate forecast values with trend
        forecast = []
        trend_factor = 1.02  # 2% monthly growth
        
        for i in range(horizon_months):
            # Add some randomness to the trend
            random_factor = random.uniform(0.95, 1.05)
            forecast_value = base_value * (trend_factor ** i) * random_factor
            forecast.append(round(forecast_value))
        
        # Calculate confidence based on data quality and horizon
        confidence = max(0.6, 0.9 - (horizon_months * 0.05))
        
        return {
            'forecast': forecast,
            'confidence': confidence
        }


class ProjectDurationPredictionView(APIView):
    """Project duration prediction endpoint for chatbot"""
    permission_classes = [AllowAny] # Changed from permissions.IsAuthenticated to AllowAny
    
    def post(self, request):
        """Predict project duration using ML models"""
        try:
            data = request.data
            project_features = data.get('project_features', {})
            
            # For now, return mock prediction data
            # In production, this would call actual ML models
            prediction_data = self._generate_mock_duration_prediction(project_features)
            
            return Response({
                'predicted_duration_days': prediction_data['duration'],
                'model_version': 'v1.0',
                'confidence': prediction_data['confidence'],
                'features_used': list(project_features.keys()) if project_features else []
            })
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _generate_mock_duration_prediction(self, features: dict) -> dict:
        """Generate mock duration prediction for demonstration"""
        # Base duration based on task type
        task_type = features.get('task_type', 'Loading')
        base_durations = {
            'Loading': 8,
            'Transport': 10,
            'Washing': 6,
            'Crushing': 8,
            'Weighing': 7,
            'Quality Testing': 9
        }
        
        base_duration = base_durations.get(task_type, 8)
        
        # Adjust based on load count
        load_count = features.get('load_count', 10)
        load_multiplier = 1 + (load_count - 10) * 0.05  # 5% increase per load above 10
        
        # Adjust based on material status
        material_status = features.get('material_status', 'Crushed')
        material_multipliers = {
            'Crushed': 1.0,
            'Uncrushed': 1.2,
            'Tailings': 1.1
        }
        
        material_multiplier = material_multipliers.get(material_status, 1.0)
        
        # Calculate final duration
        duration = max(1, round(base_duration * load_multiplier * material_multiplier))
        
        # Calculate confidence based on feature completeness
        confidence = 0.8
        if len(features) >= 3:
            confidence = 0.9
        elif len(features) >= 1:
            confidence = 0.85
        
        return {
            'duration': duration,
            'confidence': confidence
        }


class WhatIfScenarioView(APIView):
    """What-if scenario analysis endpoint for chatbot"""
    permission_classes = [AllowAny] # Changed from permissions.IsAuthenticated to AllowAny
    
    def post(self, request):
        """Run what-if scenario analysis"""
        try:
            data = request.data
            changes = data.get('changes', {})
            target = data.get('target', 'Net_Profit')
            
            # Use real ML model predictions instead of mock data
            scenario_data = self._run_real_scenario_analysis(changes, target)
            
            return Response({
                'baseline': scenario_data['baseline'],
                'scenario': scenario_data['scenario'],
                'delta': scenario_data['delta'],
                'model_version': 'v1.2',
                'confidence': scenario_data['confidence'],
                'target': target,
                'changes_applied': changes
            })
            
        except Exception as e:
            return Response({
                'error': str(e)
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    def _run_real_scenario_analysis(self, changes: dict, target: str) -> dict:
        """Run real scenario analysis using ML models"""
        try:
            # Import the ML module for real predictions
            from ml_models.menilinks_ml_module_fast import MenilinksMLModuleFast as MenilinksMLModule
            import os
            
            # Initialize ML module
            data_dir = os.path.join(settings.BASE_DIR, 'ml_models', 'data')
            models_dir = os.path.join(settings.BASE_DIR, 'ml_models', 'trained_models')
            
            ml_module = MenilinksMLModule(data_dir=data_dir)
            ml_module.load_models(models_dir)
            
            # Prepare base scenario data
            base_scenario = self._get_base_scenario_data()
            
            # Apply changes to create modified scenario
            modified_scenario = base_scenario.copy()
            for key, change_value in changes.items():
                if key in modified_scenario:
                    # Apply percentage changes
                    if isinstance(change_value, (int, float)) and abs(change_value) <= 1:
                        modified_scenario[key] *= (1 + change_value)
                    else:
                        modified_scenario[key] = change_value
            
            # Convert dictionaries to pandas DataFrame for ML module
            import pandas as pd
            
            # Remove Net_Profit from input data since it's the target variable
            base_scenario_input = {k: v for k, v in base_scenario.items() if k != 'Net_Profit'}
            modified_scenario_input = {k: v for k, v in modified_scenario.items() if k != 'Net_Profit'}
            
            # Reorder features to match the training order
            feature_order = ml_module.feature_names_profit
            base_scenario_ordered = {feature: base_scenario_input[feature] for feature in feature_order if feature in base_scenario_input}
            modified_scenario_ordered = {feature: modified_scenario_input[feature] for feature in feature_order if feature in modified_scenario_input}
            
            base_df = pd.DataFrame([base_scenario_ordered])
            modified_df = pd.DataFrame([modified_scenario_ordered])
            
            # Run ML predictions
            baseline_prediction = ml_module.predict_profit(base_df)
            scenario_prediction = ml_module.predict_profit(modified_df)
            
            # Calculate results
            baseline_value = baseline_prediction.get('predicted_profit', 1000000.0)
            scenario_value = scenario_prediction.get('predicted_profit', baseline_value)
            delta_value = scenario_value - baseline_value
            delta_percentage = (delta_value / baseline_value) * 100 if baseline_value != 0 else 0
            
            # Calculate confidence based on model performance
            confidence = baseline_prediction.get('confidence', 0.85)
            
            return {
                'baseline': {'value': baseline_value, 'unit': 'ZAR'},
                'scenario': {'value': scenario_value, 'unit': 'ZAR'},
                'delta': {'value': delta_value, 'percentage': delta_percentage, 'unit': 'ZAR'},
                'confidence': confidence,
                'model_version': 'v1.2'
            }
            
        except Exception as e:
            # Fallback to mock data if real analysis fails
            print(f"Real scenario analysis failed, using mock data: {e}")
            return self._generate_mock_scenario(changes, target)
    
    def _get_base_scenario_data(self) -> dict:
        """Get base scenario data from database and map to ML module format"""
        try:
            # Get recent data from the database
            from data_ingestion.models import SalesData, Expense
            from django.db.models import Avg
            
            # Get latest sales data
            latest_sales = SalesData.objects.order_by('-created_at').first()
            
            # Get average chrome ore price from chrome prices data
            chrome_price_avg = 4800.0  # Default fallback
            
            if latest_sales:
                # Map database fields to ML module expected fields
                # Note: SalesData uses different field names than what ML module expects
                # We need to map from database schema to ML module schema
                
                base_data = {
                    # Core pricing and quantity data
                    'Sale_Price_per_KG': float(latest_sales.unit_price or 100),  # unit_price -> Sale_Price_per_KG
                    'Cost_Price_per_KG': float(latest_sales.unit_price * 0.7 or 70),  # Estimate cost as 70% of sale price
                    'Quantity_KG': float(latest_sales.quantity * 1000 or 2500000),  # Convert tons to KG
                    'Chrome_Ore_Price_ZAR_per_tonne': chrome_price_avg,
                    
                    # Expense data - these need to be estimated or calculated
                    'Labor_Expense': float(latest_sales.quantity * 50 or 8000),  # Estimate labor cost
                    'Utilities_Expense': float(latest_sales.quantity * 25 or 4000),  # Estimate utilities
                    'Maintenance_Expense': float(latest_sales.quantity * 15 or 2500),  # Estimate maintenance
                    'Chemicals_Expense': float(latest_sales.quantity * 10 or 1500),  # Estimate chemicals
                    'Admin_Expense': float(latest_sales.quantity * 5 or 1000),  # Estimate admin
                }
                
                # Calculate derived fields that the ML module expects
                base_data['Total_Expense'] = (
                    base_data['Labor_Expense'] + 
                    base_data['Utilities_Expense'] + 
                    base_data['Maintenance_Expense'] + 
                    base_data['Chemicals_Expense'] + 
                    base_data['Admin_Expense']
                )
                
                base_data['Revenue'] = base_data['Sale_Price_per_KG'] * base_data['Quantity_KG']
                base_data['Direct_Cost'] = base_data['Cost_Price_per_KG'] * base_data['Quantity_KG']
                base_data['Gross_Profit'] = base_data['Revenue'] - base_data['Direct_Cost']
                base_data['Net_Profit'] = base_data['Gross_Profit'] - base_data['Total_Expense']
                
                # Calculate ratios and margins
                base_data['Profit_Margin'] = base_data['Net_Profit'] / base_data['Revenue'] if base_data['Revenue'] > 0 else 0
                base_data['Cost_Margin'] = base_data['Total_Expense'] / base_data['Revenue'] if base_data['Revenue'] > 0 else 0
                base_data['Gross_Margin'] = base_data['Gross_Profit'] / base_data['Revenue'] if base_data['Revenue'] > 0 else 0
                
                base_data['Labor_Ratio'] = base_data['Labor_Expense'] / base_data['Total_Expense'] if base_data['Total_Expense'] > 0 else 0
                base_data['Utilities_Ratio'] = base_data['Utilities_Expense'] / base_data['Total_Expense'] if base_data['Total_Expense'] > 0 else 0
                base_data['Maintenance_Ratio'] = base_data['Maintenance_Expense'] / base_data['Total_Expense'] if base_data['Total_Expense'] > 0 else 0
                base_data['Chemicals_Ratio'] = base_data['Chemicals_Expense'] / base_data['Total_Expense'] if base_data['Total_Expense'] > 0 else 0
                base_data['Admin_Ratio'] = base_data['Admin_Expense'] / base_data['Total_Expense'] if base_data['Total_Expense'] > 0 else 0
                
                # Additional fields for ML module
                base_data['Price_Volatility'] = 0.1  # Default volatility
                base_data['Chrome_Price_Ratio'] = base_data['Chrome_Ore_Price_ZAR_per_tonne'] / 4800.0
                
                # Seasonal indicators
                from datetime import datetime
                now = datetime.now()
                base_data['Is_Q1'] = 1 if now.month in [1, 2, 3] else 0
                base_data['Is_Q2'] = 1 if now.month in [4, 5, 6] else 0
                base_data['Is_Q3'] = 1 if now.month in [7, 8, 9] else 0
                base_data['Is_Q4'] = 1 if now.month in [10, 11, 12] else 0
                base_data['Is_Weekend'] = 1 if now.weekday() >= 5 else 0
                
                # Project aggregation features (using defaults for now)
                base_data['Project_Duration_Days_mean'] = 30.0
                base_data['Project_Duration_Days_std'] = 5.0
                base_data['Project_Duration_Days_min'] = 20.0
                base_data['Project_Duration_Days_max'] = 45.0
                base_data['Project_Cost_ZAR_mean'] = base_data['Total_Expense']
                base_data['Project_Cost_ZAR_std'] = base_data['Total_Expense'] * 0.1
                base_data['Project_Load_Count_mean'] = 10.0
                base_data['Project_Load_Count_std'] = 2.0
                
                # Customer aggregation features
                base_data['Customer_Net_Profit_mean'] = base_data['Net_Profit']
                base_data['Customer_Net_Profit_std'] = base_data['Net_Profit'] * 0.1
                base_data['Customer_Revenue_mean'] = base_data['Revenue']
                base_data['Customer_Revenue_std'] = base_data['Revenue'] * 0.1
                base_data['Customer_Quantity_KG_mean'] = base_data['Quantity_KG']
                base_data['Customer_Quantity_KG_std'] = base_data['Quantity_KG'] * 0.1
                
                # Material aggregation features
                base_data['Material_Net_Profit_mean'] = base_data['Net_Profit']
                base_data['Material_Net_Profit_std'] = base_data['Net_Profit'] * 0.1
                base_data['Material_Sale_Price_per_KG_mean'] = base_data['Sale_Price_per_KG']
                base_data['Material_Sale_Price_per_KG_std'] = base_data['Sale_Price_per_KG'] * 0.1
                base_data['Material_Cost_Price_per_KG_mean'] = base_data['Cost_Price_per_KG']
                base_data['Material_Cost_Price_per_KG_std'] = base_data['Cost_Price_per_KG'] * 0.1
                
                return base_data
                
        except Exception as e:
            print(f"Failed to get base scenario data: {e}")
        
        # Return default values if database query fails
        return self._get_default_scenario_data()
    
    def _get_default_scenario_data(self) -> dict:
        """Get default scenario data when database is not available"""
        return {
            'Sale_Price_per_KG': 100.0,
            'Cost_Price_per_KG': 70.0,
            'Quantity_KG': 2500.0,
            'Labor_Expense': 8000.0,
            'Utilities_Expense': 4000.0,
            'Maintenance_Expense': 2500.0,
            'Chemicals_Expense': 1500.0,
            'Admin_Expense': 1000.0,
            'Chrome_Ore_Price_ZAR_per_tonne': 4800.0,
            'Total_Expense': 18000.0,
            'Revenue': 250000.0,
            'Direct_Cost': 175000.0,
            'Gross_Profit': 75000.0,
            'Net_Profit': 57000.0,
            'Profit_Margin': 0.228,
            'Cost_Margin': 0.072,
            'Gross_Margin': 0.3,
            'Labor_Ratio': 0.444,
            'Utilities_Ratio': 0.222,
            'Maintenance_Ratio': 0.139,
            'Chemicals_Ratio': 0.083,
            'Admin_Ratio': 0.056,
            'Price_Volatility': 0.1,
            'Chrome_Price_Ratio': 1.0,
            'Is_Q1': 0, 'Is_Q2': 0, 'Is_Q3': 1, 'Is_Q4': 0,
            'Is_Weekend': 0,
            'Project_Duration_Days_mean': 30.0, 'Project_Duration_Days_std': 5.0,
            'Project_Duration_Days_min': 20.0, 'Project_Duration_Days_max': 45.0,
            'Project_Cost_ZAR_mean': 18000.0, 'Project_Cost_ZAR_std': 1800.0,
            'Project_Load_Count_mean': 10.0, 'Project_Load_Count_std': 2.0,
            'Customer_Net_Profit_mean': 57000.0, 'Customer_Net_Profit_std': 5700.0,
            'Customer_Revenue_mean': 250000.0, 'Customer_Revenue_std': 25000.0,
            'Customer_Quantity_KG_mean': 2500.0, 'Customer_Quantity_KG_std': 250.0,
            'Material_Net_Profit_mean': 57000.0, 'Material_Net_Profit_std': 5700.0,
            'Material_Sale_Price_per_KG_mean': 100.0, 'Material_Sale_Price_per_KG_std': 10.0,
            'Material_Cost_Price_per_KG_mean': 70.0, 'Material_Cost_Price_per_KG_std': 7.0
        }

    def _generate_mock_scenario(self, changes: dict, target: str) -> dict:
        """Generate mock scenario analysis for demonstration (fallback)"""
        # Base values for different targets
        base_values = {
            'Net_Profit': 1234567.89,
            'Revenue': 5678901.23,
            'Cost': 2345678.90,
            'Sales': 3456789.12
        }
        
        baseline_value = base_values.get(target, 1000000.00)
        
        # Calculate scenario value based on changes
        scenario_value = baseline_value
        
        for change_key, change_value in changes.items():
            if 'Labor_Expense_pct' in change_key:
                # Labor cost changes affect profit
                if target == 'Net_Profit':
                    scenario_value *= (1 - change_value / 100)
                elif target == 'Cost':
                    scenario_value *= (1 + change_value / 100)
            elif 'Cost_pct' in change_key:
                # General cost changes
                if target == 'Net_Profit':
                    scenario_value *= (1 - change_value / 100)
                elif target == 'Cost':
                    scenario_value *= (1 + change_value / 100)
            elif 'Sale_Price_pct' in change_key:
                # Price changes affect revenue and profit
                if target in ['Net_Profit', 'Revenue', 'Sales']:
                    scenario_value *= (1 + change_value / 100)
        
        # Calculate delta
        delta_value = scenario_value - baseline_value
        delta_percentage = (delta_value / baseline_value) * 100 if baseline_value != 0 else 0
        
        # Calculate confidence based on change magnitude
        total_change = sum(abs(v) for v in changes.values())
        confidence = max(0.6, 0.9 - (total_change * 0.01))
        
        return {
            'baseline': {'value': baseline_value, 'unit': 'ZAR'},
            'scenario': {'value': scenario_value, 'unit': 'ZAR'},
            'delta': {
                'value': delta_value,
                'percentage': delta_percentage,
                'unit': 'ZAR'
            },
            'confidence': confidence
        } 