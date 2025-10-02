"""
Enhanced Natural Language Query (NLQ) Parser for Menilinks BI Platform
Converts plain-English questions into structured query parameters
"""
import re
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class QueryType(Enum):
    """Supported query types"""
    KPI_LOOKUP = "kpi_lookup"
    TIME_SERIES = "time_series"
    COMPARISON = "comparison"
    AGGREGATION = "aggregation"
    FILTER = "filter"
    FORECAST = "forecast"
    ANOMALY = "anomaly"
    REPORT = "report"


class TimePeriod(Enum):
    """Time period types"""
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    QUARTERLY = "quarterly"
    YEARLY = "yearly"
    CUSTOM = "custom"


@dataclass
class TimeRange:
    """Time range specification"""
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    period: Optional[TimePeriod] = None
    relative_period: Optional[str] = None  # e.g., "last_quarter", "this_year"


@dataclass
class MetricSpec:
    """Metric specification"""
    name: str
    aggregation: Optional[str] = None  # sum, avg, count, min, max
    alias: Optional[str] = None


@dataclass
class FilterSpec:
    """Filter specification"""
    field: str
    operator: str  # eq, gt, lt, in, like, between
    value: Any
    logical_operator: str = "AND"  # AND, OR


@dataclass
class GroupBySpec:
    """Group by specification"""
    field: str
    alias: Optional[str] = None
    time_grouping: Optional[str] = None  # 'day', 'month', 'quarter', 'year'


@dataclass
class ParsedQuery:
    """Parsed natural language query"""
    query_type: QueryType
    metrics: List[MetricSpec]
    time_range: Optional[TimeRange] = None
    filters: List[FilterSpec] = None
    group_by: List[GroupBySpec] = None
    order_by: List[str] = None
    limit: Optional[int] = None
    comparison_metrics: List[MetricSpec] = None
    report_sections: List[str] = None
    confidence: float = 0.0
    raw_query: str = ""


class NLQParser:
    """Enhanced Natural Language Query Parser"""
    
    def __init__(self):
        # Define available metrics and their aliases - Updated to match actual database fields
        self.metrics = {
            'revenue': ['revenue', 'sales', 'income', 'earnings', 'revenu', 'sale'],
            'gross_profit': ['gross profit', 'profit', 'net profit', 'net income', 'earnings', 'gros profit', 'gross_profit'],
            'expenses': ['expense', 'cost', 'costs', 'expenses', 'total expense', 'expences', 'expence'],
            'direct_cost': ['direct cost', 'labor', 'labor cost', 'labor expense', 'wages', 'salary'],
            'cost_price_per_kg': ['cost price', 'material cost', 'materials', 'raw materials', 'cost per kg', 'price per kg'],
            'quantity_kg': ['quantity', 'qty', 'amount', 'volume', 'units', 'kg', 'kilograms', 'qantity', 'quantities'],
            'sale_price_per_kg': ['price', 'sale price', 'unit price', 'cost per unit', 'price per kg', 'sale_price', 'average price', 'averge price'],
            'customer': ['customers', 'customer count', 'number of customers', 'custmers', 'client', 'clients'],
            'material_status': ['material status', 'status', 'project status'],
            'sale_date': ['date', 'sale date', 'transaction date'],
            'sales_count': ['sales count', 'number of sales', 'count of sales', 'sales', 'transactions']
        }
        
        # Define time period patterns
        self.time_patterns = {
            'today': {'relative': 'today'},
            'yesterday': {'relative': 'yesterday'},
            'this_week': {'relative': 'this_week'},
            'last_week': {'relative': 'last_week'},
            'this_month': {'relative': 'this_month'},
            'last_month': {'relative': 'last_month'},
            'this_quarter': {'relative': 'this_quarter'},
            'last_quarter': {'relative': 'last_quarter'},
            'this_year': {'relative': 'this_year'},
            'last_year': {'relative': 'last_year'},
            'ytd': {'relative': 'year_to_date'},
            'qtd': {'relative': 'quarter_to_date'},
            'mtd': {'relative': 'month_to_date'},
        }
        
        # Define aggregation patterns
        self.aggregation_patterns = {
            'sum': ['total', 'sum', 'total of', 'sum of', 'combined'],
            'average': ['average', 'avg', 'mean', 'typical'],
            'count': ['count', 'number of', 'how many', 'total number'],
            'maximum': ['maximum', 'max', 'highest', 'peak', 'top'],
            'minimum': ['minimum', 'min', 'lowest', 'bottom'],
            'median': ['median', 'middle', '50th percentile']
        }
        
        # Define comparison patterns
        self.comparison_patterns = {
            'vs': ['vs', 'versus', 'compared to', 'against', 'compared with'],
            'and': ['and', '&', 'plus'],
            'or': ['or', 'either', 'alternatively']
        }
        
        # Define region/location patterns
        self.location_patterns = {
            'north': ['north', 'northern'],
            'south': ['south', 'southern'],
            'east': ['east', 'eastern'],
            'west': ['west', 'western'],
            'all': ['all', 'total', 'overall', 'combined']
        }
        
        # Define product patterns
        self.product_patterns = {
            'chrome': ['chrome', 'chromex', 'chrome x'],
            'iron': ['iron', 'iron ore'],
            'coal': ['coal', 'coal mining'],
            'gold': ['gold', 'gold mining'],
            'diamond': ['diamond', 'diamonds']
        }
        
        # Define customer patterns
        self.customer_patterns = {
            'top_customers': ['top customers', 'best customers', 'largest customers'],
            'new_customers': ['new customers', 'recent customers'],
            'churn_customers': ['churn', 'lost customers', 'churned customers']
        }
    
    def parse(self, query: str) -> ParsedQuery:
        """Parse natural language query into structured parameters"""
        # Apply typo correction first
        corrected_query = self._correct_typos(query)
        query_lower = corrected_query.lower().strip()
        
        try:
            # Detect query type
            query_type = self._detect_query_type(query_lower)
            
            # Extract metrics
            metrics = self._extract_metrics(query_lower)
            
            # Extract time range
            time_range = self._extract_time_range(query_lower)
            
            # Extract filters
            filters = self._extract_filters(query_lower)
            
            # Extract group by
            group_by = self._extract_group_by(query_lower)
            
            # Extract order by and limit
            order_by = self._extract_order_by(query_lower)
            limit = self._extract_limit(query_lower)
            
            # Extract comparison metrics for comparison queries
            comparison_metrics = None
            if query_type == QueryType.COMPARISON:
                comparison_metrics = self._extract_comparison_metrics(query_lower)
            
            # Extract report sections for report queries
            report_sections = None
            if query_type == QueryType.REPORT:
                report_sections = self._extract_report_sections(query_lower)
            
            # Calculate confidence based on successful extractions
            confidence = self._calculate_confidence(
                query_type, metrics, time_range, filters, group_by
            )
            
            return ParsedQuery(
                query_type=query_type,
                metrics=metrics,
                time_range=time_range,
                filters=filters or [],
                group_by=group_by or [],
                order_by=order_by or [],
                limit=limit,
                comparison_metrics=comparison_metrics,
                report_sections=report_sections,
                confidence=confidence,
                raw_query=query
            )
            
        except Exception as e:
            logger.error(f"Error parsing query '{query}': {e}")
            return ParsedQuery(
                query_type=QueryType.KPI_LOOKUP,
                metrics=[],
                confidence=0.0,
                raw_query=query
            )
    
    def _detect_query_type(self, query: str) -> QueryType:
        """Detect the type of query from natural language"""
        # Report generation patterns
        if any(phrase in query for phrase in [
            'generate report', 'create report', 'pdf report', 'download report',
            'comprehensive report', 'summary report', 'quarterly report',
            'monthly report', 'annual report'
        ]):
            return QueryType.REPORT
        
        # Forecast patterns
        if any(phrase in query for phrase in [
            'forecast', 'predict', 'projection', 'future', 'next', 'upcoming',
            'what will', 'how much will', 'expected'
        ]):
            return QueryType.FORECAST
        
        # Anomaly patterns
        if any(phrase in query for phrase in [
            'anomaly', 'outlier', 'unusual', 'strange', 'weird', 'abnormal',
            'explain anomaly', 'detect anomaly'
        ]):
            return QueryType.ANOMALY
        
        # Time series patterns (check before comparison to prioritize time-based queries)
        if any(phrase in query for phrase in [
            'trend', 'over time', 'monthly', 'quarterly', 'yearly', 'daily',
            'weekly', 'time series', 'chart', 'graph', 'plot'
        ]):
            return QueryType.TIME_SERIES
        
        # Check for year patterns that should be time series (e.g., "Revenue 2024", "Sales 2023")
        if re.search(r'\b(20\d{2})\b', query) and any(metric in query.lower() for metric in ['revenue', 'sales', 'profit', 'expenses', 'quantity']):
            return QueryType.TIME_SERIES
        
        # Comparison patterns (check before time series to prioritize comparisons)
        if any(phrase in query for phrase in [
            'compare', 'vs', 'versus', 'against', 'compared to', 'difference',
            'higher than', 'lower than', 'more than', 'less than'
        ]):
            return QueryType.COMPARISON
        
        # Check for time period patterns that should be time series (e.g., "this year", "last quarter")
        if any(phrase in query.lower() for phrase in ['this year', 'last year', 'this quarter', 'last quarter', 'this month', 'last month']) and any(metric in query.lower() for metric in ['revenue', 'sales', 'profit', 'expenses', 'quantity']):
            return QueryType.TIME_SERIES
        
        # Aggregation patterns (but not if it's a time-based query)
        if any(phrase in query for phrase in [
            'top', 'bottom', 'highest', 'lowest', 'best', 'worst',
            'total', 'sum', 'average', 'count', 'group by'
        ]) and not any(phrase in query.lower() for phrase in ['this year', 'last year', 'this quarter', 'last quarter', 'this month', 'last month']):
            return QueryType.AGGREGATION
        
        # Filter patterns
        if any(phrase in query for phrase in [
            'for', 'where', 'filter', 'only', 'excluding', 'including',
            'between', 'from', 'to'
        ]):
            return QueryType.FILTER
        
        # Default to KPI lookup
        return QueryType.KPI_LOOKUP
    
    def _extract_metrics(self, query: str) -> List[MetricSpec]:
        """Extract metrics from the query"""
        metrics = []
        
        # First extract group_by to avoid conflicts
        group_by_fields = self._extract_group_by(query)
        group_by_field_names = [gb.field for gb in group_by_fields]
        
        for metric_name, aliases in self.metrics.items():
            for alias in aliases:
                if alias in query:
                    # Skip if this metric conflicts with group_by fields
                    if metric_name in group_by_field_names:
                        continue
                    
                    # Extract aggregation if present
                    aggregation = self._extract_aggregation_for_metric(query, alias)
                    
                    metrics.append(MetricSpec(
                        name=metric_name,
                        aggregation=aggregation,
                        alias=alias
                    ))
                    break  # Only add each metric once
        
        # If no metrics found, try to extract from context
        if not metrics:
            metrics = self._extract_metrics_from_context(query)
        
        return metrics
    
    def _correct_typos(self, query: str) -> str:
        """Correct common typos in the query"""
        # Common typo corrections
        typo_corrections = {
            'rvenue': 'revenue',
            'revenu': 'revenue',
            'revnue': 'revenue',
            'revene': 'revenue',
            'reveneu': 'revenue',
            'profitt': 'profit',
            'proffit': 'profit',
            'proft': 'profit',
            'profi': 'profit',
            'expenss': 'expenses',
            'expense': 'expenses',
            'expens': 'expenses',
            'quantit': 'quantity',
            'quantiy': 'quantity',
            'quantty': 'quantity',
            'customr': 'customer',
            'custmer': 'customer',
            'custome': 'customer',
            'custmers': 'customers',
            'customers': 'customer',
            'montly': 'monthly',
            'monthy': 'monthly',
            'montly': 'monthly',
            'quaterly': 'quarterly',
            'quartery': 'quarterly',
            'yearly': 'yearly'
        }
        
        corrected_query = query.lower()
        for typo, correction in typo_corrections.items():
            # Use word boundaries to avoid partial replacements
            import re
            corrected_query = re.sub(r'\b' + re.escape(typo) + r'\b', correction, corrected_query)
        
        return corrected_query
    
    def _extract_aggregation_for_metric(self, query: str, metric_alias: str) -> Optional[str]:
        """Extract aggregation type for a specific metric"""
        # Look for aggregation words near the metric
        words = query.split()
        metric_index = -1
        
        for i, word in enumerate(words):
            if metric_alias in word:
                metric_index = i
                break
        
        if metric_index == -1:
            return None
        
        # Check words before and after the metric
        context_words = []
        if metric_index > 0:
            context_words.extend(words[max(0, metric_index-3):metric_index])
        if metric_index < len(words) - 1:
            context_words.extend(words[metric_index+1:min(len(words), metric_index+4)])
        
        for agg_type, patterns in self.aggregation_patterns.items():
            for pattern in patterns:
                if any(pattern in word for word in context_words):
                    return agg_type
        
        return None
    
    def _extract_metrics_from_context(self, query: str) -> List[MetricSpec]:
        """Extract metrics from context when not explicitly mentioned"""
        # Default metrics based on query context - Updated to match actual fields
        if 'revenue' in query:
            return [MetricSpec(name='revenue')]
        elif 'profit' in query:
            return [MetricSpec(name='gross_profit')]
        elif 'cost' in query or 'expense' in query:
            return [MetricSpec(name='expenses')]
        elif 'customer' in query:
            return [MetricSpec(name='customer')]
        elif 'quantity' in query or 'kg' in query:
            return [MetricSpec(name='quantity_kg')]
        
        return [MetricSpec(name='revenue')]  # Default fallback to revenue
    
    def _extract_time_range(self, query: str) -> Optional[TimeRange]:
        """Extract time range from the query"""
        # Check for specific date patterns
        date_patterns = [
            r'(\d{4})-(\d{1,2})-(\d{1,2})',  # YYYY-MM-DD
            r'(\d{1,2})/(\d{1,2})/(\d{4})',  # MM/DD/YYYY
            r'(\d{1,2})-(\d{1,2})-(\d{4})',  # MM-DD-YYYY
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, query)
            if match:
                try:
                    if pattern.startswith(r'(\d{4})'):  # YYYY-MM-DD
                        year, month, day = match.groups()
                        date = datetime(int(year), int(month), int(day))
                    else:  # MM/DD/YYYY or MM-DD-YYYY
                        month, day, year = match.groups()
                        date = datetime(int(year), int(month), int(day))
                    
                    return TimeRange(start_date=date, end_date=date)
                except ValueError:
                    continue
        
        # Check for relative time patterns
        for period_key, period_info in self.time_patterns.items():
            # Convert underscore to space for matching
            period_phrase = period_key.replace('_', ' ')
            if period_phrase in query:
                return TimeRange(relative_period=period_info['relative'])
        
        # Check for month/year patterns
        months = {
            'january': 1, 'february': 2, 'march': 3, 'april': 4,
            'may': 5, 'june': 6, 'july': 7, 'august': 8,
            'september': 9, 'october': 10, 'november': 11, 'december': 12
        }
        
        current_year = datetime.now().year
        
        for month_name, month_num in months.items():
            if month_name in query:
                # Look for year
                year_match = re.search(r'(\d{4})', query)
                year = int(year_match.group(1)) if year_match else current_year
                
                start_date = datetime(year, month_num, 1)
                if month_num == 12:
                    end_date = datetime(year + 1, 1, 1) - timedelta(days=1)
                else:
                    end_date = datetime(year, month_num + 1, 1) - timedelta(days=1)
                
                return TimeRange(start_date=start_date, end_date=end_date)
        
        # Check for year patterns
        year_match = re.search(r'(\d{4})', query)
        if year_match:
            year = int(year_match.group(1))
            start_date = datetime(year, 1, 1)
            end_date = datetime(year, 12, 31)
            return TimeRange(start_date=start_date, end_date=end_date)
        
        # Check for "last X" patterns
        last_patterns = {
            'last 3 months': {'months': 3},
            'last 6 months': {'months': 6},
            'last year': {'years': 1},
            'last quarter': {'months': 3},
        }
        
        for pattern, delta in last_patterns.items():
            if pattern in query:
                end_date = datetime.now()
                if 'months' in delta:
                    start_date = end_date - timedelta(days=delta['months'] * 30)
                elif 'years' in delta:
                    start_date = end_date - timedelta(days=delta['years'] * 365)
                
                return TimeRange(start_date=start_date, end_date=end_date)
        
        return None
    
    def _extract_filters(self, query: str) -> List[FilterSpec]:
        """Extract filters from the query"""
        filters = []
        
        # Region filters - disabled since Sale model doesn't have region field
        # for region, aliases in self.location_patterns.items():
        #     for alias in aliases:
        #         if alias in query:
        #             filters.append(FilterSpec(
        #                 field='region',
        #                 operator='eq',
        #                 value=region.title()
        #             ))
        #             break
        
        # Product filters
        for product, aliases in self.product_patterns.items():
            for alias in aliases:
                if alias in query:
                    filters.append(FilterSpec(
                        field='product',
                        operator='eq',
                        value=product.title()
                    ))
                    break
        
        # Customer filters
        for customer_type, aliases in self.customer_patterns.items():
            for alias in aliases:
                if alias in query:
                    filters.append(FilterSpec(
                        field='customer_type',
                        operator='eq',
                        value=customer_type
                    ))
                    break
        
        # Numeric filters
        numeric_patterns = [
            (r'greater than (\d+)', 'gt'),
            (r'more than (\d+)', 'gt'),
            (r'higher than (\d+)', 'gt'),
            (r'less than (\d+)', 'lt'),
            (r'lower than (\d+)', 'lt'),
            (r'below (\d+)', 'lt'),
            (r'above (\d+)', 'gt'),
            (r'between (\d+) and (\d+)', 'between'),
        ]
        
        for pattern, operator in numeric_patterns:
            match = re.search(pattern, query)
            if match:
                if operator == 'between':
                    filters.append(FilterSpec(
                        field='value',
                        operator='between',
                        value=(int(match.group(1)), int(match.group(2)))
                    ))
                else:
                    filters.append(FilterSpec(
                        field='value',
                        operator=operator,
                        value=int(match.group(1))
                    ))
        
        return filters
    
    def _extract_group_by(self, query: str) -> List[GroupBySpec]:
        """Extract group by specifications from the query"""
        group_by = []
        
        # Check for time-based grouping first (prioritize time keywords)
        time_keywords = ['monthly', 'quarterly', 'yearly', 'daily', 'weekly', 'by month', 'by quarter', 'by year']
        if any(keyword in query.lower() for keyword in time_keywords):
            # Determine time grouping based on keywords
            if any(word in query.lower() for word in ['monthly', 'by month']):
                group_by.append(GroupBySpec(field='sale_date', time_grouping='month'))
            elif any(word in query.lower() for word in ['quarterly', 'by quarter']):
                group_by.append(GroupBySpec(field='sale_date', time_grouping='quarter'))
            elif any(word in query.lower() for word in ['yearly', 'by year']):
                group_by.append(GroupBySpec(field='sale_date', time_grouping='year'))
            elif any(word in query.lower() for word in ['daily', 'by day']):
                group_by.append(GroupBySpec(field='sale_date', time_grouping='day'))
            else:
                # Default to monthly for time-based queries
                group_by.append(GroupBySpec(field='sale_date', time_grouping='month'))
            return group_by
        
        # Check for year patterns that should trigger time grouping (e.g., "Revenue 2024")
        if re.search(r'\b(20\d{2})\b', query) and any(metric in query.lower() for metric in ['revenue', 'sales', 'profit', 'expenses', 'quantity']):
            # Default to monthly grouping for year-based queries
            group_by.append(GroupBySpec(field='sale_date', time_grouping='month'))
            return group_by
        
        # Check for time period patterns that should trigger time grouping (e.g., "this year", "last quarter")
        time_periods = ['this year', 'last year', 'this quarter', 'last quarter', 'this month', 'last month']
        if any(period in query.lower() for period in time_periods) and any(metric in query.lower() for metric in ['revenue', 'sales', 'profit', 'expenses', 'quantity']):
            # Default to monthly grouping for time period queries
            group_by.append(GroupBySpec(field='sale_date', time_grouping='month'))
            return group_by
        
        # Check for explicit group by phrases
        if 'group by' in query or 'grouped by' in query:
            # Extract field after "group by"
            group_match = re.search(r'group(?:ed)? by (\w+)', query)
            if group_match:
                field = group_match.group(1)
                group_by.append(GroupBySpec(field=field))
        
        # Check for implicit grouping (e.g., "by region", "by month", "customers by revenue")
        # First check for "X by Y" patterns (e.g., "customers by revenue")
        customers_by_pattern = re.search(r'(\w+) by (\w+)', query, re.IGNORECASE)
        if customers_by_pattern:
            field = customers_by_pattern.group(1)  # "customers"
            metric = customers_by_pattern.group(2)  # "revenue"
            
            # Map common field names
            field_mapping = {
                'region': 'customer',  # Map region to customer since no region field exists
                'month': 'sale_date',
                'year': 'sale_date',
                'quarter': 'sale_date',
                'customer': 'customer',  # Fix: use 'customer' not 'customer_id'
                'customers': 'customer',  # Handle plural
                'product': 'product_type',
                'project': 'project_id'
            }
            
            mapped_field = field_mapping.get(field, field)
            group_by.append(GroupBySpec(field=mapped_field))
        else:
            # Check for other patterns only if "X by Y" pattern not found
            by_patterns = [
                (r'by (\w+)', 'field'),
                (r'per (\w+)', 'field'),
                (r'for each (\w+)', 'field'),
            ]
            
            for pattern, _ in by_patterns:
                matches = re.findall(pattern, query, re.IGNORECASE)
                for match in matches:
                    field = match
                    
                    # Map common field names
                    field_mapping = {
                        'region': 'customer',  # Map region to customer since no region field exists
                        'month': 'sale_date',
                        'year': 'sale_date',
                        'quarter': 'sale_date',
                        'customer': 'customer',  # Fix: use 'customer' not 'customer_id'
                        'customers': 'customer',  # Handle plural
                        'product': 'product_type',
                        'project': 'project_id'
                    }
                    
                    mapped_field = field_mapping.get(field, field)
                    group_by.append(GroupBySpec(field=mapped_field))
        
        return group_by
    
    def _extract_order_by(self, query: str) -> List[str]:
        """Extract order by specifications from the query"""
        order_by = []
        
        # Check for explicit ordering
        if 'order by' in query:
            order_match = re.search(r'order by (\w+)', query)
            if order_match:
                order_by.append(order_match.group(1))
        
        # Check for implicit ordering (e.g., "top", "highest", "lowest")
        if any(word in query for word in ['top', 'highest', 'best', 'maximum']):
            order_by.append('desc')
        elif any(word in query for word in ['bottom', 'lowest', 'worst', 'minimum']):
            order_by.append('asc')
        
        return order_by
    
    def _extract_limit(self, query: str) -> Optional[int]:
        """Extract limit from the query"""
        # Check for "top N" patterns
        top_match = re.search(r'top (\d+)', query)
        if top_match:
            return int(top_match.group(1))
        
        # Check for "first N" patterns
        first_match = re.search(r'first (\d+)', query)
        if first_match:
            return int(first_match.group(1))
        
        # Check for "last N" patterns
        last_match = re.search(r'last (\d+)', query)
        if last_match:
            return int(last_match.group(1))
        
        return None
    
    def _extract_comparison_metrics(self, query: str) -> List[MetricSpec]:
        """Extract comparison metrics for comparison queries"""
        comparison_metrics = []
        
        # Look for comparison patterns like "revenue vs expenses", "profit vs cost", etc.
        comparison_patterns = [
            r'(\w+)\s+vs\s+(\w+)',
            r'(\w+)\s+versus\s+(\w+)',
            r'(\w+)\s+compared\s+to\s+(\w+)',
            r'(\w+)\s+and\s+(\w+)',
            r'compare\s+(\w+)\s+and\s+(\w+)',
            r'compare\s+(\w+)\s+vs\s+(\w+)'
        ]
        
        for pattern in comparison_patterns:
            matches = re.findall(pattern, query, re.IGNORECASE)
            for match in matches:
                metric1, metric2 = match
                # Extract metrics from both parts
                metrics1 = self._extract_metrics_from_context(metric1)
                metrics2 = self._extract_metrics_from_context(metric2)
                comparison_metrics.extend(metrics1)
                comparison_metrics.extend(metrics2)
        
        # If no comparison patterns found, try to extract multiple metrics from the query
        if not comparison_metrics:
            # Look for multiple metric keywords in the query
            found_metrics = []
            for metric_name, aliases in self.metrics.items():
                for alias in aliases:
                    if alias in query.lower():
                        found_metrics.append(MetricSpec(
                            name=metric_name,
                            aggregation='sum',
                            alias=alias
                        ))
            
            # If we found multiple metrics, use them for comparison
            if len(found_metrics) > 1:
                comparison_metrics = found_metrics[:2]  # Take first two for comparison
            else:
                # Fallback to primary metrics
                comparison_metrics = self._extract_metrics(query)
        
        # Remove duplicates based on metric name
        seen_names = set()
        unique_metrics = []
        for metric in comparison_metrics:
            if metric.name not in seen_names:
                seen_names.add(metric.name)
                unique_metrics.append(metric)
        
        return unique_metrics
    
    def _extract_report_sections(self, query: str) -> List[str]:
        """Extract report sections for report generation queries"""
        sections = []
        
        # Common report sections
        if any(word in query for word in ['summary', 'overview', 'executive']):
            sections.append('executive_summary')
        
        if any(word in query for word in ['kpi', 'metrics', 'key performance']):
            sections.append('kpi_summary')
        
        if any(word in query for word in ['trend', 'chart', 'graph']):
            sections.append('trend_analysis')
        
        if any(word in query for word in ['customer', 'top customers']):
            sections.append('customer_analysis')
        
        if any(word in query for word in ['forecast', 'prediction']):
            sections.append('forecast')
        
        if any(word in query for word in ['anomaly', 'outlier']):
            sections.append('anomaly_analysis')
        
        # Default sections if none specified
        if not sections:
            sections = ['executive_summary', 'kpi_summary', 'trend_analysis']
        
        return sections
    
    def _calculate_confidence(self, query_type: QueryType, metrics: List[MetricSpec], 
                            time_range: Optional[TimeRange], filters: List[FilterSpec],
                            group_by: List[GroupBySpec]) -> float:
        """Calculate confidence score for the parsed query"""
        confidence = 0.0
        
        # Base confidence for successful parsing
        confidence += 0.3
        
        # Confidence boost for having metrics
        if metrics:
            confidence += 0.2
        
        # Confidence boost for having time range
        if time_range:
            confidence += 0.2
        
        # Confidence boost for having filters
        if filters:
            confidence += 0.1
        
        # Confidence boost for having group by
        if group_by:
            confidence += 0.1
        
        # Confidence boost for specific query types
        if query_type in [QueryType.TIME_SERIES, QueryType.COMPARISON]:
            confidence += 0.1
        
        # Ensure confidence is never NaN and is within valid range
        confidence = max(0.0, min(confidence, 1.0))
        if confidence != confidence:  # Check for NaN
            confidence = 0.5  # Default confidence if NaN
        
        return confidence
