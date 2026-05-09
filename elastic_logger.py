"""
Elasticsearch Logger for SecureCommute AI

Logs commute analytics data to Elasticsearch for Kibana visualization.
Handles connection failures gracefully to avoid disrupting API responses.
"""

from elasticsearch import Elasticsearch
from datetime import datetime
import logging
from typing import Dict, Any, Optional

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Elasticsearch configuration
ELASTICSEARCH_HOST = "https://my-deployment-7f4a99.es.ap-south-1.aws.elastic-cloud.com"
ELASTICSEARCH_API_KEY = "NTJZM0RKNEJpRjdTbzR6NDdRNVY6Y3pBVVJLbVV6bENka0Z1dGdGeWdCQQ=="
INDEX_NAME = "secure_commute_logs"
