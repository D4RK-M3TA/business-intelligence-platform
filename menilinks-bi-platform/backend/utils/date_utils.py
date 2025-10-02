"""
Date utility module for consistent date cutoff handling
"""
from datetime import datetime, date

# Global cutoff date for all models and analytics
CUTOFF_DATE = datetime(2025, 6, 22).date()

def get_cutoff_date():
    """Get the cutoff date for data filtering"""
    return CUTOFF_DATE

def filter_data_by_cutoff(queryset, date_field='sale_date'):
    """Filter queryset to respect the cutoff date"""
    return queryset.filter(**{f'{date_field}__lte': CUTOFF_DATE})

def get_safe_end_date():
    """Get a safe end date for analytics (before cutoff)"""
    return min(date.today(), CUTOFF_DATE)

def validate_date_range(start_date, end_date):
    """Validate that date range doesn't exceed cutoff"""
    if end_date > CUTOFF_DATE:
        end_date = CUTOFF_DATE
    if start_date > CUTOFF_DATE:
        start_date = CUTOFF_DATE
    return start_date, end_date
