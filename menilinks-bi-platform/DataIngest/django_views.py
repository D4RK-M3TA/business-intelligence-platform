"""
Django REST API Views for Menilinks Mining BI Data Validation

This module provides REST API endpoints for the data ingestion and validation pipeline.
"""

import os
import json
import logging
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FileUploadParser
from rest_framework.response import Response
from rest_framework import status
from rest_framework.views import APIView

# Import our validation module
from ingest_validate import MenilinksDataValidator, SCHEMAS

# Configure logging
logger = logging.getLogger(__name__)


class DataValidationView(APIView):
    """
    Main API view for data validation pipeline
    """
    parser_classes = (MultiPartParser, FileUploadParser)
    
    def post(self, request):
        """
        POST /api/validate-file/
        
        Accepts CSV file upload and schema type, returns validation results
        """
        try:
            # Get uploaded file and parameters
            uploaded_file = request.FILES.get('file')
            schema_type = request.data.get('schema_type', 'sales')
            reference_file = request.FILES.get('reference_file')
            reference_key = request.data.get('reference_key')
            
            if not uploaded_file:
                return Response(
                    {'error': 'No file uploaded'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validate schema type
            if schema_type not in SCHEMAS:
                return Response(
                    {'error': f'Invalid schema type. Must be one of: {list(SCHEMAS.keys())}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Save uploaded file temporarily
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{schema_type}_{timestamp}.csv"
            file_path = os.path.join(settings.MEDIA_ROOT, 'uploads', filename)
            
            # Ensure upload directory exists
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'wb+') as destination:
                for chunk in uploaded_file.chunks():
                    destination.write(chunk)
            
            logger.info(f"File uploaded: {filename} with schema: {schema_type}")
            
            # Initialize validator
            validator = MenilinksDataValidator()
            
            # Load reference data if provided
            reference_df = None
            if reference_file and reference_key:
                ref_filename = f"ref_{timestamp}.csv"
                ref_path = os.path.join(settings.MEDIA_ROOT, 'uploads', ref_filename)
                
                with open(ref_path, 'wb+') as destination:
                    for chunk in reference_file.chunks():
                        destination.write(chunk)
                
                # Load reference data
                ref_schema = 'sales'  # Default reference schema
                reference_df = validator.ingest_csv(ref_path, ref_schema)
                
                # Clean up reference file
                os.remove(ref_path)
            
            # Run validation pipeline
            results = validator.run_full_pipeline(
                file_path, 
                schema_type, 
                reference_df=reference_df,
                reference_key=reference_key
            )
            
            # Generate validation report
            validation_report = validator.generate_validation_report(results)
            
            # Clean up uploaded file
            os.remove(file_path)
            
            # Return results
            return Response({
                'status': 'success',
                'message': 'Data validation completed successfully',
                'timestamp': datetime.now().isoformat(),
                'filename': filename,
                'schema_type': schema_type,
                'validation_report': validation_report,
                'download_links': {
                    'cleaned_data': f'/api/download/{filename.replace(".csv", "_cleaned.csv")}',
                    'anomaly_data': f'/api/download/{filename.replace(".csv", "_with_anomalies.csv")}',
                    'validation_report': f'/api/download/{filename.replace(".csv", "_validation_report.json")}'
                }
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Validation error: {str(e)}")
            return Response(
                {'error': f'Validation failed: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@api_view(['POST'])
@parser_classes([MultiPartParser])
def validate_multiple_files(request):
    """
    POST /api/validate-multiple/
    
    Accepts multiple CSV files and validates them together
    """
    try:
        files = request.FILES.getlist('files')
        schema_types = request.data.getlist('schema_types')
        
        if not files or not schema_types:
            return Response(
                {'error': 'Files and schema types required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if len(files) != len(schema_types):
            return Response(
                {'error': 'Number of files must match number of schema types'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        validator = MenilinksDataValidator()
        all_results = {}
        
        for i, (file, schema_type) in enumerate(zip(files, schema_types)):
            if schema_type not in SCHEMAS:
                return Response(
                    {'error': f'Invalid schema type for file {i+1}: {schema_type}'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Save file temporarily
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{schema_type}_{i}_{timestamp}.csv"
            file_path = os.path.join(settings.MEDIA_ROOT, 'uploads', filename)
            
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            
            with open(file_path, 'wb+') as destination:
                for chunk in file.chunks():
                    destination.write(chunk)
            
            # Run validation
            results = validator.run_full_pipeline(file_path, schema_type)
            all_results[schema_type] = results
            
            # Clean up
            os.remove(file_path)
        
        # Generate combined report
        combined_report = {
            'timestamp': datetime.now().isoformat(),
            'total_files': len(files),
            'file_results': all_results,
            'summary': {
                'total_records': sum(r.get('summary', {}).get('total_records', 0) for r in all_results.values()),
                'total_flagged': sum(r.get('summary', {}).get('flagged_records', 0) for r in all_results.values()),
                'overall_quality_score': sum(r.get('summary', {}).get('data_quality_score', 0) for r in all_results.values()) / len(all_results)
            }
        }
        
        return Response({
            'status': 'success',
            'message': f'Validated {len(files)} files successfully',
            'combined_report': combined_report
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Multiple file validation error: {str(e)}")
        return Response(
            {'error': f'Multiple file validation failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def get_schemas(request):
    """
    GET /api/schemas/
    
    Returns available data schemas and validation rules
    """
    try:
        schemas_info = {}
        for schema_name, schema_data in SCHEMAS.items():
            schemas_info[schema_name] = {
                'required_columns': schema_data['required_columns'],
                'column_types': schema_data['column_types'],
                'validation_rules': schema_data['validation_rules'],
                'description': f'{schema_name.title()} data schema for mining operations'
            }
        
        return Response({
            'status': 'success',
            'schemas': schemas_info,
            'total_schemas': len(schemas_info)
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Schema retrieval error: {str(e)}")
        return Response(
            {'error': f'Schema retrieval failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['POST'])
def retrain_model(request):
    """
    POST /api/retrain-model/
    
    Retrains the Random Forest model with new data
    """
    try:
        schema_type = request.data.get('schema_type', 'sales')
        training_data_path = request.data.get('training_data_path')
        
        if not training_data_path:
            return Response(
                {'error': 'Training data path required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not os.path.exists(training_data_path):
            return Response(
                {'error': 'Training data file not found'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        validator = MenilinksDataValidator()
        
        # Load training data
        training_df = validator.ingest_csv(training_data_path, schema_type)
        
        # Train new model
        training_results = validator.train_rf_validator(training_df, schema=schema_type)
        
        # Save updated model
        model_path = f'rf_validator_{schema_type}_{datetime.now().strftime("%Y%m%d")}.joblib'
        validator.save_model(validator.model, model_path)
        
        return Response({
            'status': 'success',
            'message': 'Model retrained successfully',
            'training_results': training_results,
            'new_model_path': model_path
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Model retraining error: {str(e)}")
        return Response(
            {'error': f'Model retraining failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def get_validation_status(request, task_id):
    """
    GET /api/validation-status/{task_id}/
    
    Returns the status of a validation task (for async processing)
    """
    try:
        # This would typically check a task queue or database
        # For now, return a mock status
        return Response({
            'status': 'completed',
            'task_id': task_id,
            'progress': 100,
            'message': 'Validation completed successfully'
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Status retrieval error: {str(e)}")
        return Response(
            {'error': f'Status retrieval failed: {str(e)}'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


# URL patterns (add to urls.py)
"""
from django.urls import path
from . import views

urlpatterns = [
    path('api/validate-file/', views.DataValidationView.as_view(), name='validate_file'),
    path('api/validate-multiple/', views.validate_multiple_files, name='validate_multiple'),
    path('api/schemas/', views.get_schemas, name='get_schemas'),
    path('api/retrain-model/', views.retrain_model, name='retrain_model'),
    path('api/validation-status/<str:task_id>/', views.get_validation_status, name='validation_status'),
]
"""

# Example usage with curl:
"""
# Single file validation
curl -X POST http://localhost:8000/api/validate-file/ \
  -F "file=@sales_data.csv" \
  -F "schema_type=sales"

# Multiple file validation
curl -X POST http://localhost:8000/api/validate-multiple/ \
  -F "files=@sales_data.csv" \
  -F "files=@expenses_data.csv" \
  -F "schema_types=sales" \
  -F "schema_types=expenses"

# Get available schemas
curl http://localhost:8000/api/schemas/

# Retrain model
curl -X POST http://localhost:8000/api/retrain-model/ \
  -F "schema_type=sales" \
  -F "training_data_path=/path/to/new/training/data.csv"
"""
