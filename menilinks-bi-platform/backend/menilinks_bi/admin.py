"""
Main Django Admin Configuration
"""

# Import custom admin configuration first
from admin_config import *

# Import admin configurations from apps that have models and admin registrations
from accounts.admin import *
from customers.admin import *
from projects.admin import *
from sales.admin import *
from scenarios.admin import *
from churn_prediction.admin import *
from security.admin import *
from mfa.admin import *

# Note: The following apps have models but no admin registrations:
# - analytics (models exist but not registered - by design for data analysis)
# - reporting (models exist but not registered - by design for report generation)
# - alerts (models exist but not registered - by design for system notifications)
# - chatbot (models exist but not registered - by design for AI interactions)
# - dashboard (models exist but not registered - by design for dashboard functionality)
# - data_ingestion (models exist but not registered - by design for data processing)
# - ml_models (models exist but not registered - by design for ML operations)
# - database (no models found)
