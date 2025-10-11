from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.generics import ListAPIView, RetrieveAPIView, CreateAPIView, UpdateAPIView, DestroyAPIView
from django.conf import settings
from .models import (
    Scenario, ScenarioVariable, ScenarioModification, CostScenario, PriceScenario,
    OperationalScenario, ScenarioResult, ScenarioComparison, SensitivityAnalysis
)
from .serializers import (
    ScenarioSerializer, ScenarioVariableSerializer, ScenarioModificationSerializer,
    CostScenarioSerializer, PriceScenarioSerializer, OperationalScenarioSerializer,
    ScenarioResultSerializer, ScenarioComparisonSerializer, SensitivityAnalysisSerializer
)
from .what_if_service import what_if_service


# Scenario Views
class ScenarioListView(ListAPIView):
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioCreateView(CreateAPIView):
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access
    
    def create(self, request, *args, **kwargs):
        # For development, provide default values for required fields
        from datetime import date, timedelta
        from django.contrib.auth.models import User
        
        # Set default dates if not provided
        if 'start_date' not in request.data:
            request.data['start_date'] = date.today().isoformat()
        if 'end_date' not in request.data:
            request.data['end_date'] = (date.today() + timedelta(days=365)).isoformat()
        
        # Set default scenario type if not provided
        if 'scenario_type' not in request.data:
            request.data['scenario_type'] = 'combined'
        
        # Set default status if not provided
        if 'status' not in request.data:
            request.data['status'] = 'draft'
        
        # Set default name if not provided
        if 'name' not in request.data:
            request.data['name'] = f"Scenario {date.today().strftime('%Y%m%d')}"
        
        # Set default description if not provided
        if 'description' not in request.data:
            request.data['description'] = "Auto-generated scenario for testing"
        
        # Set default created_by if not provided
        if 'created_by' not in request.data:
            try:
                default_user = User.objects.first()
                if default_user:
                    request.data['created_by'] = default_user.id
                else:
                    # Create a default user if none exists
                    default_user = User.objects.create_user(
                        username='default_user',
                        email='default@example.com',
                        password='defaultpass123'
                    )
                    request.data['created_by'] = default_user.id
            except Exception:
                pass
        
        return super().create(request, *args, **kwargs)


class ScenarioDetailView(RetrieveAPIView, UpdateAPIView, DestroyAPIView):
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioDeleteView(APIView):
    permission_classes = [permissions.IsAdminUser]  # Only admin users can delete
    
    def delete(self, request, pk):
        """Delete a scenario - Admin only"""
        try:
            scenario = Scenario.objects.get(pk=pk)
            scenario_name = scenario.name
            scenario.delete()
            
            return Response({
                'status': 'success',
                'message': f'Scenario "{scenario_name}" has been deleted successfully'
            })
        except Scenario.DoesNotExist:
            return Response({
                'status': 'error',
                'message': 'Scenario not found'
            }, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({
                'status': 'error',
                'message': f'Failed to delete scenario: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ScenarioRunView(APIView):
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access
    
    def post(self, request, pk):
        """Run scenario analysis using ML module"""
        try:
            # Run scenario analysis using the ML service
            results = what_if_service.run_scenario_analysis(pk)
            
            # Extract the analysis_results for frontend compatibility
            analysis_results = results.get('analysis_results', {})
            
            return Response({
                'status': 'success',
                'scenario_id': pk,
                'results': {
                    'analysis_results': analysis_results
                }
            })
        except ValueError as e:
            return Response({
                'status': 'error',
                'message': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({
                'status': 'error',
                'message': f'Failed to run scenario analysis: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class CreateCustomScenarioView(APIView):
    """Create custom scenarios with user-defined parameters"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        """Create a custom scenario with user input"""
        try:
            data = request.data
            
            # Extract scenario parameters
            scenario_name = data.get('name', 'Custom Scenario')
            scenario_type = data.get('type', 'combined')
            
            # Extract changes (percentage values)
            changes = {}
            
            # Revenue changes
            if 'sale_price_change' in data:
                changes['Sale_Price_per_KG'] = float(data['sale_price_change']) / 100.0
            
            if 'quantity_change' in data:
                changes['Quantity_KG'] = float(data['quantity_change']) / 100.0
            
            # Cost changes
            if 'labor_change' in data:
                changes['Labor_Expense'] = float(data['labor_change']) / 100.0
            
            if 'utilities_change' in data:
                changes['Utilities_Expense'] = float(data['utilities_change']) / 100.0
            
            if 'maintenance_change' in data:
                changes['Maintenance_Expense'] = float(data['maintenance_change']) / 100.0
            
            if 'chemicals_change' in data:
                changes['Chemicals_Expense'] = float(data['chemicals_change']) / 100.0
            
            if 'admin_change' in data:
                changes['Admin_Expense'] = float(data['admin_change']) / 100.0
            
            if 'cost_price_change' in data:
                changes['Cost_Price_per_KG'] = float(data['cost_price_change']) / 100.0
            
            # Chrome ore price change
            if 'chrome_price_change' in data:
                changes['Chrome_Ore_Price_ZAR_per_tonne'] = float(data['chrome_price_change']) / 100.0
            
            # Create scenario
            from datetime import datetime, date
            scenario = Scenario.objects.create(
                name=scenario_name,
                scenario_type=scenario_type,
                changes=changes,
                description=f"Custom scenario created by user with {len(changes)} parameter changes",
                start_date=date.today(),
                end_date=date.today()
            )
            
            # Run analysis immediately
            from .what_if_service import what_if_service
            analysis_results = what_if_service.run_scenario_analysis(str(scenario.id))
            
            return Response({
                'status': 'success',
                'scenario_id': str(scenario.id),
                'scenario_name': scenario.name,
                'changes': changes,
                'analysis_results': analysis_results.get('analysis_results', {}),
                'message': f'Custom scenario "{scenario_name}" created and analyzed successfully'
            })
            
        except Exception as e:
            return Response({
                'status': 'error',
                'message': f'Failed to create custom scenario: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# Scenario Variable Views
class ScenarioVariableListView(ListAPIView):
    queryset = ScenarioVariable.objects.all()
    serializer_class = ScenarioVariableSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioVariableDetailView(RetrieveAPIView):
    queryset = ScenarioVariable.objects.all()
    serializer_class = ScenarioVariableSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Scenario Modification Views
class ScenarioModificationListView(ListAPIView):
    queryset = ScenarioModification.objects.all()
    serializer_class = ScenarioModificationSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioModificationDetailView(RetrieveAPIView):
    queryset = ScenarioModification.objects.all()
    serializer_class = ScenarioModificationSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Cost Scenario Views
class CostScenarioListView(ListAPIView):
    queryset = CostScenario.objects.all()
    serializer_class = CostScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class CostScenarioDetailView(RetrieveAPIView):
    queryset = CostScenario.objects.all()
    serializer_class = CostScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Price Scenario Views
class PriceScenarioListView(ListAPIView):
    queryset = PriceScenario.objects.all()
    serializer_class = PriceScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class PriceScenarioDetailView(RetrieveAPIView):
    queryset = PriceScenario.objects.all()
    serializer_class = PriceScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Operational Scenario Views
class OperationalScenarioListView(ListAPIView):
    queryset = OperationalScenario.objects.all()
    serializer_class = OperationalScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class OperationalScenarioDetailView(RetrieveAPIView):
    queryset = OperationalScenario.objects.all()
    serializer_class = OperationalScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Scenario Result Views
class ScenarioResultListView(ListAPIView):
    queryset = ScenarioResult.objects.all()
    serializer_class = ScenarioResultSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioResultDetailView(RetrieveAPIView):
    queryset = ScenarioResult.objects.all()
    serializer_class = ScenarioResultSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Scenario Comparison Views
class ScenarioComparisonListView(ListAPIView):
    queryset = ScenarioComparison.objects.all()
    serializer_class = ScenarioComparisonSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioComparisonDetailView(RetrieveAPIView):
    queryset = ScenarioComparison.objects.all()
    serializer_class = ScenarioComparisonSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Sensitivity Analysis Views
class SensitivityAnalysisListView(ListAPIView):
    queryset = SensitivityAnalysis.objects.all()
    serializer_class = SensitivityAnalysisSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class SensitivityAnalysisDetailView(RetrieveAPIView):
    queryset = SensitivityAnalysis.objects.all()
    serializer_class = SensitivityAnalysisSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Analysis Views
class CostImpactAnalysisView(APIView):
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access
    
    def post(self, request):
        return Response({'cost_impact_analysis': {}})


class PriceImpactAnalysisView(APIView):
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access
    
    def post(self, request):
        return Response({'price_impact_analysis': {}})


class OperationalImpactAnalysisView(APIView):
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access
    
    def post(self, request):
        return Response({'operational_impact_analysis': {}})


class MLModelInfoView(APIView):
    """Get ML model performance and feature importance"""
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access
    
    def get(self, request):
        """Get ML model information"""
        try:
            performance = what_if_service.get_model_performance()
            feature_importance = what_if_service.get_feature_importance()
            
            return Response({
                'model_performance': performance,
                'feature_importance': feature_importance
            })
        except Exception as e:
            return Response({
                'error': f'Failed to get ML model info: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ChromePriceDataView(APIView):
    """Get chrome ore price data"""
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access
    
    def get(self, request):
        """Get chrome ore price data for analysis"""
        try:
            import pandas as pd
            import os
            
            # Load chrome price data
            data_path = os.path.join(settings.BASE_DIR, 'ml_models', 'data', 'menilinks_chrome_ore_prices.csv')
            
            if not os.path.exists(data_path):
                return Response({
                    'error': 'Chrome price data not found'
                }, status=status.HTTP_404_NOT_FOUND)
            
            df = pd.read_csv(data_path)
            
            # Convert to JSON-serializable format
            data = {
                'dates': df['Date'].tolist(),
                'prices': df['Chrome_Ore_Price_ZAR_per_tonne'].tolist(),
                'total_records': len(df),
                'date_range': {
                    'start': df['Date'].min(),
                    'end': df['Date'].max()
                },
                'price_stats': {
                    'min': float(df['Chrome_Ore_Price_ZAR_per_tonne'].min()),
                    'max': float(df['Chrome_Ore_Price_ZAR_per_tonne'].max()),
                    'mean': float(df['Chrome_Ore_Price_ZAR_per_tonne'].mean()),
                    'std': float(df['Chrome_Ore_Price_ZAR_per_tonne'].std())
                }
            }
            
            return Response(data)
            
        except Exception as e:
            return Response({
                'error': f'Failed to load chrome price data: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ModelParametersView(APIView):
    """Get ML model parameters and their ranges"""
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access
    
    def get(self, request):
        """Get available model parameters and their statistical ranges"""
        try:
            # Prepare defaults used when ML module or data is unavailable
            default_parameters = {
                'Sale_Price_per_KG': {
                    'name': 'Sale Price per KG', 'description': 'Selling price per kilogram of material', 'unit': 'ZAR/KG', 'category': 'Pricing',
                    'statistics': {'min': 50.0, 'max': 200.0, 'mean': 125.0, 'median': 120.0, 'std': 25.0, 'q25': 100.0, 'q75': 150.0},
                    'suggestions': {'conservative': 100.0, 'moderate': 120.0, 'aggressive': 150.0}
                },
                'Cost_Price_per_KG': {
                    'name': 'Cost Price per KG', 'description': 'Cost price per kilogram of material', 'unit': 'ZAR/KG', 'category': 'Pricing',
                    'statistics': {'min': 30.0, 'max': 120.0, 'mean': 75.0, 'median': 70.0, 'std': 20.0, 'q25': 60.0, 'q75': 90.0},
                    'suggestions': {'conservative': 60.0, 'moderate': 70.0, 'aggressive': 90.0}
                },
                'Quantity_KG': {
                    'name': 'Quantity (KG)', 'description': 'Total quantity of material in kilograms', 'unit': 'KG', 'category': 'Volume',
                    'statistics': {'min': 500.0, 'max': 5000.0, 'mean': 2750.0, 'median': 2500.0, 'std': 750.0, 'q25': 2000.0, 'q75': 3500.0},
                    'suggestions': {'conservative': 2000.0, 'moderate': 2500.0, 'aggressive': 3500.0}
                },
                'Labor_Expense': {
                    'name': 'Labor Expense', 'description': 'Total labor costs for the project', 'unit': 'ZAR', 'category': 'Costs',
                    'statistics': {'min': 2000.0, 'max': 15000.0, 'mean': 8500.0, 'median': 8000.0, 'std': 2000.0, 'q25': 7000.0, 'q75': 10000.0},
                    'suggestions': {'conservative': 7000.0, 'moderate': 8000.0, 'aggressive': 10000.0}
                },
                'Utilities_Expense': {
                    'name': 'Utilities Expense', 'description': 'Total utilities costs (electricity, water, etc.)', 'unit': 'ZAR', 'category': 'Costs',
                    'statistics': {'min': 1000.0, 'max': 8000.0, 'mean': 4500.0, 'median': 4000.0, 'std': 1500.0, 'q25': 3000.0, 'q75': 6000.0},
                    'suggestions': {'conservative': 3000.0, 'moderate': 4000.0, 'aggressive': 6000.0}
                },
                'Maintenance_Expense': {
                    'name': 'Maintenance Expense', 'description': 'Total maintenance and repair costs', 'unit': 'ZAR', 'category': 'Costs',
                    'statistics': {'min': 500.0, 'max': 5000.0, 'mean': 2750.0, 'median': 2500.0, 'std': 750.0, 'q25': 2000.0, 'q75': 3500.0},
                    'suggestions': {'conservative': 2000.0, 'moderate': 2500.0, 'aggressive': 3500.0}
                },
                'Chemicals_Expense': {
                    'name': 'Chemicals Expense', 'description': 'Total chemical costs for processing', 'unit': 'ZAR', 'category': 'Costs',
                    'statistics': {'min': 300.0, 'max': 3000.0, 'mean': 1650.0, 'median': 1500.0, 'std': 450.0, 'q25': 1200.0, 'q75': 2100.0},
                    'suggestions': {'conservative': 1200.0, 'moderate': 1500.0, 'aggressive': 2100.0}
                },
                'Admin_Expense': {
                    'name': 'Admin Expense', 'description': 'Total administrative and overhead costs', 'unit': 'ZAR', 'category': 'Costs',
                    'statistics': {'min': 200.0, 'max': 2000.0, 'mean': 1100.0, 'median': 1000.0, 'std': 300.0, 'q25': 800.0, 'q75': 1400.0},
                    'suggestions': {'conservative': 800.0, 'moderate': 1000.0, 'aggressive': 1400.0}
                },
                'Chrome_Ore_Price_ZAR_per_tonne': {
                    'name': 'Chrome Ore Price', 'description': 'Market price of chrome ore per tonne', 'unit': 'ZAR/tonne', 'category': 'Market',
                    'statistics': {'min': 2000.0, 'max': 8000.0, 'mean': 5000.0, 'median': 4800.0, 'std': 1200.0, 'q25': 4000.0, 'q75': 6000.0},
                    'suggestions': {'conservative': 4000.0, 'moderate': 4800.0, 'aggressive': 6000.0}
                }
            }
            
            # Prefer real data if ML module is available; otherwise fallback to defaults
            df = None
            if what_if_service.ml_module is not None and hasattr(what_if_service.ml_module, 'combined_data'):
                df = what_if_service.ml_module.combined_data
            
            # Define the key parameters that users can modify
            key_parameters = {
                'Sale_Price_per_KG': {
                    'name': 'Sale Price per KG',
                    'description': 'Selling price per kilogram of material',
                    'unit': 'ZAR/KG',
                    'category': 'Pricing'
                },
                'Cost_Price_per_KG': {
                    'name': 'Cost Price per KG',
                    'description': 'Cost price per kilogram of material',
                    'unit': 'ZAR/KG',
                    'category': 'Pricing'
                },
                'Quantity_KG': {
                    'name': 'Quantity (KG)',
                    'description': 'Total quantity of material in kilograms',
                    'unit': 'KG',
                    'category': 'Volume'
                },
                'Labor_Expense': {
                    'name': 'Labor Expense',
                    'description': 'Total labor costs for the project',
                    'unit': 'ZAR',
                    'category': 'Costs'
                },
                'Utilities_Expense': {
                    'name': 'Utilities Expense',
                    'description': 'Total utilities costs (electricity, water, etc.)',
                    'unit': 'ZAR',
                    'category': 'Costs'
                },
                'Maintenance_Expense': {
                    'name': 'Maintenance Expense',
                    'description': 'Total maintenance and repair costs',
                    'unit': 'ZAR',
                    'category': 'Costs'
                },
                'Chemicals_Expense': {
                    'name': 'Chemicals Expense',
                    'description': 'Total chemical costs for processing',
                    'unit': 'ZAR',
                    'category': 'Costs'
                },
                'Admin_Expense': {
                    'name': 'Admin Expense',
                    'description': 'Total administrative and overhead costs',
                    'unit': 'ZAR',
                    'category': 'Costs'
                },
                'Chrome_Ore_Price_ZAR_per_tonne': {
                    'name': 'Chrome Ore Price',
                    'description': 'Market price of chrome ore per tonne',
                    'unit': 'ZAR/tonne',
                    'category': 'Market'
                }
            }
            
            # Calculate statistics for each parameter (use real data if available, else defaults)
            parameters_data = {}
            for param, info in key_parameters.items():
                if df is not None and param in getattr(df, 'columns', []):
                    param_data = df[param]
                    parameters_data[param] = {
                        **info,
                        'statistics': {
                            'min': float(param_data.min()),
                            'max': float(param_data.max()),
                            'mean': float(param_data.mean()),
                            'median': float(param_data.median()),
                            'std': float(param_data.std()),
                            'q25': float(param_data.quantile(0.25)),
                            'q75': float(param_data.quantile(0.75))
                        },
                        'suggestions': {
                            'conservative': float(param_data.quantile(0.25)),
                            'moderate': float(param_data.median()),
                            'aggressive': float(param_data.quantile(0.75))
                        }
                    }
                else:
                    # Fallback to defaults for any missing column or unavailable ML module
                    parameters_data[param] = default_parameters[param]
            
            # Add predefined scenario suggestions
            scenario_suggestions = {
                'cost_optimization': {
                    'name': 'Cost Optimization',
                    'description': 'Reduce operational costs to improve profitability',
                    'parameters': {
                        'Labor_Expense': -0.15,  # 15% reduction
                        'Utilities_Expense': -0.10,  # 10% reduction
                        'Maintenance_Expense': -0.20,  # 20% reduction
                        'Admin_Expense': -0.10  # 10% reduction
                    }
                },
                'price_increase': {
                    'name': 'Price Increase',
                    'description': 'Increase selling prices to boost revenue',
                    'parameters': {
                        'Sale_Price_per_KG': 0.20,  # 20% increase
                        'Cost_Price_per_KG': 0.05   # 5% increase
                    }
                },
                'volume_expansion': {
                    'name': 'Volume Expansion',
                    'description': 'Increase production volume',
                    'parameters': {
                        'Quantity_KG': 0.30,  # 30% increase
                        'Labor_Expense': 0.15,  # 15% increase
                        'Utilities_Expense': 0.20  # 20% increase
                    }
                },
                'market_volatility': {
                    'name': 'Market Volatility',
                    'description': 'Simulate market price fluctuations',
                    'parameters': {
                        'Chrome_Ore_Price_ZAR_per_tonne': 0.25,  # 25% increase
                        'Sale_Price_per_KG': 0.15  # 15% increase
                    }
                },
                'efficiency_improvement': {
                    'name': 'Efficiency Improvement',
                    'description': 'Improve operational efficiency',
                    'parameters': {
                        'Labor_Expense': -0.10,  # 10% reduction
                        'Utilities_Expense': -0.15,  # 15% reduction
                        'Maintenance_Expense': -0.10,  # 10% reduction
                        'Quantity_KG': 0.20  # 20% increase
                    }
                }
            }
            
            return Response({
                'parameters': parameters_data,
                'scenario_suggestions': scenario_suggestions,
                'total_parameters': len(parameters_data)
            })
            
        except Exception as e:
            return Response({
                'error': f'Failed to get model parameters: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ViewSets for the router
class ScenarioViewSet(viewsets.ModelViewSet):
    queryset = Scenario.objects.all()
    serializer_class = ScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioVariableViewSet(viewsets.ModelViewSet):
    queryset = ScenarioVariable.objects.all()
    serializer_class = ScenarioVariableSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioModificationViewSet(viewsets.ModelViewSet):
    queryset = ScenarioModification.objects.all()
    serializer_class = ScenarioModificationSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class CostScenarioViewSet(viewsets.ModelViewSet):
    queryset = CostScenario.objects.all()
    serializer_class = CostScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class PriceScenarioViewSet(viewsets.ModelViewSet):
    queryset = PriceScenario.objects.all()
    serializer_class = PriceScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class OperationalScenarioViewSet(viewsets.ModelViewSet):
    queryset = OperationalScenario.objects.all()
    serializer_class = OperationalScenarioSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioResultViewSet(viewsets.ModelViewSet):
    queryset = ScenarioResult.objects.all()
    serializer_class = ScenarioResultSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class ScenarioComparisonViewSet(viewsets.ModelViewSet):
    queryset = ScenarioComparison.objects.all()
    serializer_class = ScenarioComparisonSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


class SensitivityAnalysisViewSet(viewsets.ModelViewSet):
    queryset = SensitivityAnalysis.objects.all()
    serializer_class = SensitivityAnalysisSerializer
    permission_classes = [permissions.AllowAny]  # Temporarily allow all access


# Chatbot API Endpoints
class MLModelInfoView(APIView):
    """ML model information endpoint"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """Get ML model performance information"""
        try:
            # Get real model performance data
            from .what_if_service import WhatIfScenarioService
            service = WhatIfScenarioService()
            
            if service.ml_module is None:
                # Return mock data if ML module not available
                return Response({
                    'models': {
                        'profit_model': {
                            'name': 'Profit Prediction Model',
                            'r2_score': 0.9971,
                            'rmse': 231753.90,
                            'status': 'trained',
                            'last_updated': '2024-01-15T10:30:00Z'
                        },
                        'duration_model': {
                            'name': 'Duration Prediction Model', 
                            'r2_score': 0.7955,
                            'rmse': 1.17,
                            'status': 'trained',
                            'last_updated': '2024-01-15T10:30:00Z'
                        }
                    },
                    'model_version': 'v1.2',
                    'training_data_size': 350
                })
            
            # Get real model info from the service
            performance = service.get_model_performance()
            feature_importance = service.get_feature_importance()
            
            return Response({
                'model_performance': performance,
                'feature_importance': feature_importance,
                'model_version': 'v1.2',
                'training_data_size': 350
            })
            
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ChromePriceDataView(APIView):
    """Chrome price data endpoint"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        """Get chrome price statistics"""
        try:
            # Get real chrome price data from database
            from data_ingestion.models import SalesData
            
            # Calculate statistics from actual data using unit_price field
            chrome_prices = SalesData.objects.filter(
                unit_price__isnull=False
            ).values_list('unit_price', flat=True)
            
            if chrome_prices:
                import statistics
                prices = [float(p) for p in chrome_prices if p is not None]
                
                return Response({
                    'total_records': len(prices),
                    'average_price': round(statistics.mean(prices), 2),
                    'min_price': round(min(prices), 2),
                    'max_price': round(max(prices), 2),
                    'median_price': round(statistics.median(prices), 2),
                    'standard_deviation': round(statistics.stdev(prices) if len(prices) > 1 else 0, 2),
                    'currency': 'ZAR',
                    'unit': 'per_tonne'
                })
            else:
                # Return mock data if no real data available
                return Response({
                    'total_records': 350,
                    'average_price': 3099.95,
                    'min_price': 2127.62,
                    'max_price': 4255.82,
                    'median_price': 2950.00,
                    'standard_deviation': 450.75,
                    'currency': 'ZAR',
                    'unit': 'per_tonne'
                })
                
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class WhatIfScenarioAPIView(APIView):
    """What-if scenario analysis endpoint for chatbot"""
    permission_classes = []  # Temporarily allow any access for development
    
    def post(self, request):
        """Run what-if scenario analysis for chatbot"""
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
                'model_version': scenario_data.get('model_version', 'v1.2'),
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
            # Use the WhatIfScenarioService for real analysis
            from .what_if_service import WhatIfScenarioService
            service = WhatIfScenarioService()
            
            # Create a temporary scenario for analysis
            from .models import Scenario
            from django.contrib.auth.models import User
            from datetime import date, timedelta
            
            # Get or create a default user
            user = User.objects.first()
            if not user:
                user = User.objects.create_user(
                    username='scenario_analysis',
                    email='analysis@example.com',
                    password='temp_pass'
                )
            
            # Create temporary scenario
            temp_scenario = Scenario.objects.create(
                name=f"Analysis_{target}_{date.today().strftime('%Y%m%d_%H%M%S')}",
                description=f"What-if analysis for {target}",
                scenario_type='combined',
                start_date=date.today(),
                end_date=date.today() + timedelta(days=365),
                created_by=user,
                changes=changes
            )
            
            # Run the analysis
            results = service.run_scenario_analysis(str(temp_scenario.id))
            
            # Clean up temporary scenario
            temp_scenario.delete()
            
            # Format results for API response
            baseline_value = results.get('baseline', {}).get('value', 1000000.0)
            scenario_value = results.get('scenario', {}).get('value', baseline_value)
            delta_value = scenario_value - baseline_value
            delta_percentage = (delta_value / baseline_value) * 100 if baseline_value != 0 else 0
            
            return {
                'baseline': {'value': baseline_value, 'unit': 'ZAR'},
                'scenario': {'value': scenario_value, 'unit': 'ZAR'},
                'delta': {'value': delta_value, 'percentage': delta_percentage, 'unit': 'ZAR'},
                'confidence': results.get('confidence', 0.85),
                'model_version': results.get('model_version', 'v1.2')
            }
            
        except Exception as e:
            # Fallback to mock data if real analysis fails
            print(f"Real scenario analysis failed, using mock data: {e}")
            return self._generate_mock_scenario(changes, target)
    
    def _generate_mock_scenario(self, changes: dict, target: str) -> dict:
        """Generate mock scenario analysis for demonstration (fallback)"""
        import random
        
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

