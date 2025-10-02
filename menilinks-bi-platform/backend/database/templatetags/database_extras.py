from django import template
from django.template.defaultfilters import floatformat

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Get item from dictionary by key"""
    return dictionary.get(key, '')

@register.filter
def get_page_range(current_page, total_pages):
    """Get a range of page numbers around the current page"""
    current_page = int(current_page)
    total_pages = int(total_pages)
    
    # Show up to 5 pages around current page
    start = max(1, current_page - 2)
    end = min(total_pages, current_page + 2)
    
    # Adjust if we're near the beginning or end
    if end - start < 4:
        if start == 1:
            end = min(total_pages, start + 4)
        else:
            start = max(1, end - 4)
    
    return range(start, end + 1)



