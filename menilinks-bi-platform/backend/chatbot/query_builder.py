"""
Deterministic Query Builder for Menilinks BI Platform
Maps parsed NLQ intents to parameterized SQL/ORM queries
Ensures no raw SQL string concatenation for security
"""
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple, Union
from django.db import models, connection
from django.db.models import Q, Sum, Avg, Count, Max, Min, F, Case, When, Value
from django.db.models.functions import TruncMonth, TruncQuarter, TruncYear, Extract
from django.core.exceptions import ValidationError
from .nlq_parser import ParsedQuery, QueryType, TimeRange, MetricSpec, FilterSpec, GroupBySpec

logger = logging.getLogger(__name__)


class QueryBuilder:
    """Deterministic query builder that generates safe, parameterized queries"""
    
    def __init__(self):
        # Define available models and their field mappings - Updated to match actual database
        self.model_mappings = {
            'sales': {
                'model': 'sales.Sale',  # Will be imported dynamically
                'fields': {
                    'revenue': 'revenue',
                    'gross_profit': 'gross_profit',
                    'expenses': 'direct_cost',  # Map expenses to direct_cost since expenses is a relationship field
                    'direct_cost': 'direct_cost',
                    'cost_price_per_kg': 'cost_price_per_kg',
                    'quantity_kg': 'quantity_kg',
                    'sale_price_per_kg': 'sale_price_per_kg',
                    'sale_date': 'sale_date',
                    'customer': 'customer',
                    'material_status': 'material_status',
                    'sales_count': 'id',  # Use ID field for counting sales
                    'kg': 'quantity_kg',  # Map 'kg' to quantity_kg
                    'sales': 'revenue'  # Map 'sales' to revenue
                }
            },
            'customers': {
                'model': 'customers.Customer',
                'fields': {
                    'customer_count': 'id',
                    'customer_name': 'name',
                    'customer_type': 'customer_type',
                    'region': 'region'
                }
            },
            'projects': {
                'model': 'projects.Project',
                'fields': {
                    'project_count': 'id',
                    'duration': 'duration',
                    'completion_rate': 'completion_rate',
                    'project_type': 'project_type',
                    'status': 'status'
                }
            }
        }
        
        # Define aggregation functions
        self.aggregation_functions = {
            'sum': Sum,
            'average': Avg,
            'avg': Avg,
            'count': Count,
            'maximum': Max,
            'max': Max,
            'minimum': Min,
            'min': Min
        }
        
        # Define time period groupings
        self.time_groupings = {
            'daily': TruncMonth,  # Will be adjusted based on data
            'weekly': TruncMonth,
            'monthly': TruncMonth,
            'quarterly': TruncQuarter,
            'yearly': TruncYear
        }
    
    def build_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build a query based on parsed natural language query"""
        try:
            if parsed_query.query_type == QueryType.KPI_LOOKUP:
                return self._build_kpi_query(parsed_query)
            elif parsed_query.query_type == QueryType.TIME_SERIES:
                return self._build_time_series_query(parsed_query)
            elif parsed_query.query_type == QueryType.COMPARISON:
                return self._build_comparison_query(parsed_query)
            elif parsed_query.query_type == QueryType.AGGREGATION:
                return self._build_aggregation_query(parsed_query)
            elif parsed_query.query_type == QueryType.FILTER:
                return self._build_filter_query(parsed_query)
            elif parsed_query.query_type == QueryType.FORECAST:
                return self._build_forecast_query(parsed_query)
            elif parsed_query.query_type == QueryType.ANOMALY:
                return self._build_anomaly_query(parsed_query)
            elif parsed_query.query_type == QueryType.REPORT:
                return self._build_report_query(parsed_query)
            else:
                raise ValueError(f"Unsupported query type: {parsed_query.query_type}")
                
        except Exception as e:
            logger.error(f"Error building query: {e}")
            return {
                'error': str(e),
                'query_type': parsed_query.query_type.value,
                'confidence': 0.0
            }
    
    def _build_kpi_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build KPI lookup query"""
        if not parsed_query.metrics:
            return {'error': 'No metrics specified', 'confidence': 0.0}
        
        # Get the primary model (sales data)
        model_class = self._get_model_class('sales')
        queryset = model_class.objects.all()
        
        # Apply time filters
        if parsed_query.time_range:
            queryset = self._apply_time_filters(queryset, parsed_query.time_range)
        
        # Apply other filters
        if parsed_query.filters:
            queryset = self._apply_filters(queryset, parsed_query.filters)
        
        # Build aggregation for the primary metric
        primary_metric = parsed_query.metrics[0]
        
        # Get field name and use direct field access for gross_profit
        field_name = self._get_field_name('sales', primary_metric.name)
        
        if primary_metric.aggregation:
            agg_func = self.aggregation_functions.get(primary_metric.aggregation, Sum)
            result = queryset.aggregate(value=agg_func(field_name))
        else:
            # Default to sum for KPI queries
            result = queryset.aggregate(value=Sum(field_name))
        
        return {
            'query_type': 'kpi_lookup',
            'metric': primary_metric.name,
            'value': result['value'] or 0,
            'unit': 'ZAR',
            'confidence': parsed_query.confidence,
            'sql_query': str(queryset.query),
            'parameters': self._extract_query_parameters(queryset)
        }
    
    def _build_time_series_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build time series query"""
        if not parsed_query.metrics:
            return {'error': 'No metrics specified', 'confidence': 0.0}
        
        model_class = self._get_model_class('sales')
        queryset = model_class.objects.all()
        
        # Apply time filters
        if parsed_query.time_range:
            queryset = self._apply_time_filters(queryset, parsed_query.time_range)
        
        # Apply other filters
        if parsed_query.filters:
            queryset = self._apply_filters(queryset, parsed_query.filters)
        
        # Determine time grouping
        time_grouping = self._determine_time_grouping(parsed_query.time_range)
        
        # Build time series data
        primary_metric = parsed_query.metrics[0]
        field_name = self._get_field_name('sales', primary_metric.name)
        agg_func = self.aggregation_functions.get(primary_metric.aggregation, Sum)
        
        time_series_data = queryset.annotate(
            time_period=time_grouping('sale_date')
        ).values('time_period').annotate(
            value=agg_func(field_name)
        ).order_by('time_period')
        
        # Convert to list for JSON serialization
        data_points = []
        for item in time_series_data:
            data_points.append({
                'date': item['time_period'].isoformat() if item['time_period'] else None,
                'value': float(item['value'] or 0)
            })
        
        return {
            'query_type': 'time_series',
            'metric': primary_metric.name,
            'data_points': data_points,
            'time_grouping': time_grouping.__name__,
            'confidence': parsed_query.confidence,
            'sql_query': str(time_series_data.query),
            'parameters': self._extract_query_parameters(time_series_data)
        }
    
    def _build_comparison_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build comparison query"""
        if not parsed_query.metrics:
            return {'error': 'No metrics specified', 'confidence': 0.0}
        
        model_class = self._get_model_class('sales')
        
        # Build base queryset
        base_queryset = model_class.objects.all()
        if parsed_query.time_range:
            base_queryset = self._apply_time_filters(base_queryset, parsed_query.time_range)
        
        # Apply filters for each comparison group
        comparison_results = []
        
        # If we have comparison metrics, compare them
        metrics_to_compare = []
        if parsed_query.comparison_metrics and len(parsed_query.comparison_metrics) > 1:
            metrics_to_compare = parsed_query.comparison_metrics
        elif len(parsed_query.metrics) > 1:
            metrics_to_compare = parsed_query.metrics
        elif parsed_query.comparison_metrics:
            metrics_to_compare = parsed_query.comparison_metrics
        
        if metrics_to_compare:
            for metric in metrics_to_compare:
                field_name = self._get_field_name('sales', metric.name)
                agg_func = self.aggregation_functions.get(metric.aggregation or 'sum', Sum)
                result = base_queryset.aggregate(value=agg_func(field_name))
                
                comparison_results.append({
                    'group': metric.name.replace('_', ' ').title(),
                    'metric': metric.name,
                    'value': result['value'] or 0,
                    'unit': 'ZAR'
                })
        else:
            # Compare by different filter groups (e.g., regions)
            comparison_groups = self._extract_comparison_groups(parsed_query.filters)
            
            for group_name, group_filters in comparison_groups.items():
                group_queryset = base_queryset
                for filter_spec in group_filters:
                    group_queryset = self._apply_single_filter(group_queryset, filter_spec)
                
                primary_metric = parsed_query.metrics[0]
                field_name = self._get_field_name('sales', primary_metric.name)
                agg_func = self.aggregation_functions.get(primary_metric.aggregation, Sum)
                
                result = group_queryset.aggregate(value=agg_func(field_name))
                comparison_results.append({
                    'group': group_name,
                    'metric': primary_metric.name,
                    'value': result['value'] or 0,
                    'unit': 'ZAR'
                })
        
        return {
            'query_type': 'comparison',
            'comparisons': comparison_results,
            'confidence': parsed_query.confidence,
            'sql_query': str(base_queryset.query),
            'parameters': self._extract_query_parameters(base_queryset)
        }
    
    def _build_aggregation_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build aggregation query (e.g., top N, group by)"""
        if not parsed_query.metrics:
            return {'error': 'No metrics specified', 'confidence': 0.0}
        
        model_class = self._get_model_class('sales')
        queryset = model_class.objects.all()
        
        # Apply time filters
        if parsed_query.time_range:
            queryset = self._apply_time_filters(queryset, parsed_query.time_range)
        
        # Apply other filters
        if parsed_query.filters:
            queryset = self._apply_filters(queryset, parsed_query.filters)
        
        # Apply group by
        if parsed_query.group_by:
            group_by_fields = []
            for group_spec in parsed_query.group_by:
                field_name = self._get_field_name('sales', group_spec.field)
                group_by_fields.append(field_name)
            
            # Build aggregation
            primary_metric = parsed_query.metrics[0]
            field_name = self._get_field_name('sales', primary_metric.name)
            agg_func = self.aggregation_functions.get(primary_metric.aggregation, Sum)
            
            aggregated_data = queryset.values(*group_by_fields).annotate(
                value=agg_func(field_name)
            )
            
            # Apply ordering
            if parsed_query.order_by:
                if 'desc' in parsed_query.order_by:
                    aggregated_data = aggregated_data.order_by('-value')
                elif 'asc' in parsed_query.order_by:
                    aggregated_data = aggregated_data.order_by('value')
            
            # Apply limit
            if parsed_query.limit:
                aggregated_data = aggregated_data[:parsed_query.limit]
            
            # Convert to list
            results = []
            for item in aggregated_data:
                result_item = {
                    'value': float(item['value'] or 0),
                    'unit': 'ZAR'
                }
                # Add group by fields
                for field in group_by_fields:
                    result_item[field] = item[field]
                results.append(result_item)
            
            return {
                'query_type': 'aggregation',
                'metric': primary_metric.name,
                'group_by': [spec.field for spec in parsed_query.group_by],
                'results': results,
                'confidence': parsed_query.confidence,
                'sql_query': str(aggregated_data.query),
                'parameters': self._extract_query_parameters(aggregated_data)
            }
        else:
            # Simple aggregation without grouping
            primary_metric = parsed_query.metrics[0]
            field_name = self._get_field_name('sales', primary_metric.name)
            agg_func = self.aggregation_functions.get(primary_metric.aggregation, Sum)
            
            result = queryset.aggregate(value=agg_func(field_name))
            
            return {
                'query_type': 'aggregation',
                'metric': primary_metric.name,
                'value': result['value'] or 0,
                'unit': 'ZAR',
                'confidence': parsed_query.confidence,
                'sql_query': str(queryset.query),
                'parameters': self._extract_query_parameters(queryset)
            }
    
    def _build_filter_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build filter query"""
        if not parsed_query.metrics:
            return {'error': 'No metrics specified', 'confidence': 0.0}
        
        model_class = self._get_model_class('sales')
        queryset = model_class.objects.all()
        
        # Apply time filters
        if parsed_query.time_range:
            queryset = self._apply_time_filters(queryset, parsed_query.time_range)
        
        # Apply filters
        if parsed_query.filters:
            queryset = self._apply_filters(queryset, parsed_query.filters)
        
        # Build aggregation
        primary_metric = parsed_query.metrics[0]
        field_name = self._get_field_name('sales', primary_metric.name)
        agg_func = self.aggregation_functions.get(primary_metric.aggregation, Sum)
        
        result = queryset.aggregate(value=agg_func(field_name))
        
        return {
            'query_type': 'filter',
            'metric': primary_metric.name,
            'value': result['value'] or 0,
            'unit': 'ZAR',
            'filters_applied': len(parsed_query.filters),
            'confidence': parsed_query.confidence,
            'sql_query': str(queryset.query),
            'parameters': self._extract_query_parameters(queryset)
        }
    
    def _build_forecast_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build forecast query - delegates to ML service"""
        # This would integrate with the existing ML forecasting service
        return {
            'query_type': 'forecast',
            'message': 'Forecast queries are handled by the ML forecasting service',
            'confidence': parsed_query.confidence,
            'delegated_to': 'ml_forecasting_service'
        }
    
    def _build_anomaly_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build anomaly query - delegates to anomaly detection service"""
        # This would integrate with the existing anomaly detection service
        return {
            'query_type': 'anomaly',
            'message': 'Anomaly queries are handled by the anomaly detection service',
            'confidence': parsed_query.confidence,
            'delegated_to': 'anomaly_detection_service'
        }
    
    def _build_report_query(self, parsed_query: ParsedQuery) -> Dict[str, Any]:
        """Build report query - generates multiple sub-queries"""
        report_queries = []
        
        # Generate queries for each report section
        for section in parsed_query.report_sections:
            if section == 'executive_summary':
                # Get key KPIs
                kpi_query = self._build_kpi_query(parsed_query)
                report_queries.append({
                    'section': 'executive_summary',
                    'query': kpi_query
                })
            
            elif section == 'kpi_summary':
                # Get multiple KPIs
                kpis = ['revenue', 'net_profit', 'total_expense']
                for kpi in kpis:
                    kpi_parsed = ParsedQuery(
                        query_type=QueryType.KPI_LOOKUP,
                        metrics=[MetricSpec(name=kpi)],
                        time_range=parsed_query.time_range,
                        confidence=parsed_query.confidence
                    )
                    kpi_query = self._build_kpi_query(kpi_parsed)
                    report_queries.append({
                        'section': 'kpi_summary',
                        'kpi': kpi,
                        'query': kpi_query
                    })
            
            elif section == 'trend_analysis':
                # Get time series data
                trend_parsed = ParsedQuery(
                    query_type=QueryType.TIME_SERIES,
                    metrics=parsed_query.metrics,
                    time_range=parsed_query.time_range,
                    confidence=parsed_query.confidence
                )
                trend_query = self._build_time_series_query(trend_parsed)
                report_queries.append({
                    'section': 'trend_analysis',
                    'query': trend_query
                })
        
        return {
            'query_type': 'report',
            'report_sections': parsed_query.report_sections,
            'sub_queries': report_queries,
            'confidence': parsed_query.confidence
        }
    
    def _get_model_class(self, model_name: str):
        """Get Django model class dynamically"""
        try:
            if model_name == 'sales':
                from sales.models import Sale
                return Sale
            elif model_name == 'customers':
                from customers.models import Customer
                return Customer
            elif model_name == 'projects':
                from projects.models import Project
                return Project
            else:
                raise ValueError(f"Unknown model: {model_name}")
        except ImportError as e:
            logger.error(f"Could not import model {model_name}: {e}")
            # Fallback to a generic model or raise error
            raise ValueError(f"Model {model_name} not available")
    
    def _get_field_name(self, model_name: str, metric_name: str) -> str:
        """Get the actual database field name for a metric"""
        model_mapping = self.model_mappings.get(model_name, {})
        fields = model_mapping.get('fields', {})
        return fields.get(metric_name, metric_name)
    
    def _apply_time_filters(self, queryset, time_range: TimeRange):
        """Apply time-based filters to queryset"""
        if time_range.start_date and time_range.end_date:
            return queryset.filter(
                sale_date__gte=time_range.start_date,
                sale_date__lte=time_range.end_date
            )
        elif time_range.start_date:
            return queryset.filter(sale_date__gte=time_range.start_date)
        elif time_range.end_date:
            return queryset.filter(sale_date__lte=time_range.end_date)
        elif time_range.relative_period:
            return self._apply_relative_time_filter(queryset, time_range.relative_period)
        
        return queryset
    
    def _apply_relative_time_filter(self, queryset, relative_period: str):
        """Apply relative time period filters"""
        now = datetime.now()
        
        if relative_period == 'today':
            return queryset.filter(sale_date__date=now.date())
        elif relative_period == 'yesterday':
            yesterday = now - timedelta(days=1)
            return queryset.filter(sale_date__date=yesterday.date())
        elif relative_period == 'this_month':
            return queryset.filter(
                sale_date__year=now.year,
                sale_date__month=now.month
            )
        elif relative_period == 'last_month':
            last_month = now - timedelta(days=30)
            return queryset.filter(
                sale_date__year=last_month.year,
                sale_date__month=last_month.month
            )
        elif relative_period == 'this_quarter':
            quarter = (now.month - 1) // 3 + 1
            return queryset.filter(
                sale_date__year=now.year,
                sale_date__quarter=quarter
            )
        elif relative_period == 'last_quarter':
            last_quarter_date = now - timedelta(days=90)
            quarter = (last_quarter_date.month - 1) // 3 + 1
            return queryset.filter(
                sale_date__year=last_quarter_date.year,
                sale_date__quarter=quarter
            )
        elif relative_period == 'this_year':
            return queryset.filter(sale_date__year=now.year)
        elif relative_period == 'last_year':
            return queryset.filter(sale_date__year=now.year - 1)
        
        return queryset
    
    def _apply_filters(self, queryset, filters: List[FilterSpec]):
        """Apply filters to queryset"""
        for filter_spec in filters:
            queryset = self._apply_single_filter(queryset, filter_spec)
        return queryset
    
    def _apply_single_filter(self, queryset, filter_spec: FilterSpec):
        """Apply a single filter to queryset"""
        field_name = self._get_field_name('sales', filter_spec.field)
        
        if filter_spec.operator == 'eq':
            return queryset.filter(**{field_name: filter_spec.value})
        elif filter_spec.operator == 'gt':
            return queryset.filter(**{f"{field_name}__gt": filter_spec.value})
        elif filter_spec.operator == 'lt':
            return queryset.filter(**{f"{field_name}__lt": filter_spec.value})
        elif filter_spec.operator == 'gte':
            return queryset.filter(**{f"{field_name}__gte": filter_spec.value})
        elif filter_spec.operator == 'lte':
            return queryset.filter(**{f"{field_name}__lte": filter_spec.value})
        elif filter_spec.operator == 'in':
            return queryset.filter(**{f"{field_name}__in": filter_spec.value})
        elif filter_spec.operator == 'like':
            return queryset.filter(**{f"{field_name}__icontains": filter_spec.value})
        elif filter_spec.operator == 'between':
            start_val, end_val = filter_spec.value
            return queryset.filter(
                **{f"{field_name}__gte": start_val, f"{field_name}__lte": end_val}
            )
        
        return queryset
    
    def _determine_time_grouping(self, time_range: Optional[TimeRange]):
        """Determine appropriate time grouping based on time range"""
        if not time_range:
            return TruncMonth  # Default to monthly
        
        if time_range.start_date and time_range.end_date:
            time_diff = time_range.end_date - time_range.start_date
            if time_diff.days <= 30:
                return TruncMonth  # Monthly for short periods (up to 30 days)
            elif time_diff.days <= 365:
                return TruncMonth  # Monthly for medium periods
            else:
                return TruncQuarter  # Quarterly for long periods
        
        return TruncMonth  # Default
    
    def _extract_comparison_groups(self, filters: List[FilterSpec]) -> Dict[str, List[FilterSpec]]:
        """Extract comparison groups from filters"""
        # This is a simplified implementation
        # In practice, this would be more sophisticated
        groups = {}
        
        for filter_spec in filters:
            if filter_spec.field == 'region':
                # Skip region filters since Sale model doesn't have region field
                continue
            elif filter_spec.field == 'customer':
                group_name = f"customer_{filter_spec.value}"
                groups[group_name] = [filter_spec]
        
        return groups
    
    def _extract_query_parameters(self, queryset) -> Dict[str, Any]:
        """Extract parameters from Django queryset for audit logging"""
        try:
            # This is a simplified approach - in practice, you'd want more detailed parameter extraction
            return {
                'model': queryset.model.__name__,
                'filters_count': len(queryset.query.where.children) if hasattr(queryset.query, 'where') else 0,
                'annotations_count': len(queryset.query.annotations) if hasattr(queryset.query, 'annotations') else 0
            }
        except Exception as e:
            logger.error(f"Error extracting query parameters: {e}")
            return {'error': str(e)}
