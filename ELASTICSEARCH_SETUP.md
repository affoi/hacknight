# Elasticsearch Configuration Guide

## 🔧 How to Configure Elasticsearch

### Step 1: Open the Configuration File

Open `securecommute-ai/elastic_logger.py` in your editor.

### Step 2: Update Configuration (Lines 16-19)

Find these lines near the top of the file:

```python
# Elasticsearch configuration
# TODO: Replace with your Elasticsearch Cloud credentials
ELASTICSEARCH_HOST = "http://localhost:9200"  # Replace with your public Elasticsearch URL
ELASTICSEARCH_API_KEY = None  # Replace with your API key (e.g., "your-api-key-here")
INDEX_NAME = "secure_commute_logs"
```

### Step 3: Replace with Your Credentials

#### Option A: Elasticsearch Cloud (Recommended)

If you're using Elasticsearch Cloud:

```python
ELASTICSEARCH_HOST = "https://your-deployment.es.us-central1.gcp.cloud.es.io:9243"
ELASTICSEARCH_API_KEY = "your-api-key-here"
INDEX_NAME = "secure_commute_logs"
```

**Example**:
```python
ELASTICSEARCH_HOST = "https://securecommute.es.us-central1.gcp.cloud.es.io:9243"
ELASTICSEARCH_API_KEY = "VnVhQ2ZHY0JDZGJrUW0tZTVoT206dWkybHAyYXhUTm1zeWFrdzl0dk5oZw=="
INDEX_NAME = "secure_commute_logs"
```

#### Option B: Local Elasticsearch

If you're running Elasticsearch locally:

```python
ELASTICSEARCH_HOST = "http://localhost:9200"
ELASTICSEARCH_API_KEY = None  # No API key needed for local
INDEX_NAME = "secure_commute_logs"
```

#### Option C: Self-Hosted Elasticsearch with Authentication

If you have a self-hosted Elasticsearch with authentication:

```python
ELASTICSEARCH_HOST = "https://your-elasticsearch-server.com:9200"
ELASTICSEARCH_API_KEY = "your-api-key"
INDEX_NAME = "secure_commute_logs"
```

## 🔑 How to Get Your Elasticsearch Credentials

### For Elasticsearch Cloud:

1. **Login to Elasticsearch Cloud**: https://cloud.elastic.co/
2. **Go to your deployment**
3. **Copy the Elasticsearch endpoint**:
   - Click on "Manage" → "Elasticsearch"
   - Copy the "Cloud ID" or "Elasticsearch endpoint"
4. **Create an API Key**:
   - Go to "Management" → "Stack Management" → "API Keys"
   - Click "Create API Key"
   - Give it a name (e.g., "SecureCommute Backend")
   - Copy the generated API key

### For Local Elasticsearch:

1. **Install Elasticsearch**: https://www.elastic.co/downloads/elasticsearch
2. **Start Elasticsearch**:
   ```bash
   # On Windows
   bin\elasticsearch.bat
   
   # On Mac/Linux
   bin/elasticsearch
   ```
3. **Use default settings**:
   ```python
   ELASTICSEARCH_HOST = "http://localhost:9200"
   ELASTICSEARCH_API_KEY = None
   ```

## 🧪 Test Your Configuration

After updating the configuration, test the connection:

### Method 1: Check Elasticsearch Status Endpoint

```bash
curl http://localhost:8000/elasticsearch/status
```

Expected response if connected:
```json
{
  "connected": true,
  "host": "https://your-deployment.es.io:9243",
  "index": "secure_commute_logs",
  "document_count": 0,
  "message": "Elasticsearch connected and operational"
}
```

Expected response if not connected:
```json
{
  "connected": false,
  "message": "Elasticsearch ping failed"
}
```

### Method 2: Make a Test Request

```bash
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{
    "source": "Yelahanka",
    "destination": "Indiranagar",
    "time": "8:30 AM",
    "priority": "budget"
  }'
```

Check the server logs - you should see:
```
INFO:elastic_logger:✓ Connected to Elasticsearch at https://...
INFO:elastic_logger:✓ Created Elasticsearch index: secure_commute_logs
```

## 📊 Verify Data in Kibana

1. **Open Kibana**: https://your-deployment.kb.us-central1.gcp.cloud.es.io
2. **Go to "Discover"**
3. **Create an index pattern**:
   - Index pattern: `secure_commute_logs`
   - Time field: `timestamp`
4. **View your data**: You should see commute analytics logs

## 🔒 Security Best Practices

### ⚠️ IMPORTANT: Never Commit Credentials to Git

Create a `.env` file for sensitive data:

1. **Create `.env` file**:
   ```bash
   # .env
   ELASTICSEARCH_HOST=https://your-deployment.es.io:9243
   ELASTICSEARCH_API_KEY=your-api-key-here
   ```

2. **Add to `.gitignore`**:
   ```bash
   echo ".env" >> .gitignore
   ```

3. **Update `elastic_logger.py` to use environment variables**:
   ```python
   import os
   from dotenv import load_dotenv
   
   load_dotenv()
   
   ELASTICSEARCH_HOST = os.getenv("ELASTICSEARCH_HOST", "http://localhost:9200")
   ELASTICSEARCH_API_KEY = os.getenv("ELASTICSEARCH_API_KEY", None)
   ```

4. **Install python-dotenv**:
   ```bash
   pip install python-dotenv
   ```

## 🚨 Troubleshooting

### Issue: "Connection refused"
**Solution**: Elasticsearch is not running. Start Elasticsearch or check your URL.

### Issue: "Authentication failed"
**Solution**: Check your API key is correct and has proper permissions.

### Issue: "Index creation failed"
**Solution**: Ensure your API key has `create_index` permission.

### Issue: "SSL certificate verification failed"
**Solution**: For self-signed certificates, you may need to disable SSL verification (not recommended for production):
```python
es_client = Elasticsearch(
    [ELASTICSEARCH_HOST],
    api_key=ELASTICSEARCH_API_KEY,
    verify_certs=False  # Only for development!
)
```

## ✅ Configuration Checklist

- [ ] Updated `ELASTICSEARCH_HOST` with your Elasticsearch URL
- [ ] Updated `ELASTICSEARCH_API_KEY` with your API key (if using cloud/auth)
- [ ] Tested connection using `/elasticsearch/status` endpoint
- [ ] Made a test request to `/recommend` endpoint
- [ ] Verified data appears in Kibana
- [ ] Added `.env` file to `.gitignore` (if using environment variables)

## 📝 Example Configurations

### Development (Local)
```python
ELASTICSEARCH_HOST = "http://localhost:9200"
ELASTICSEARCH_API_KEY = None
INDEX_NAME = "secure_commute_logs"
```

### Production (Elasticsearch Cloud)
```python
ELASTICSEARCH_HOST = "https://prod-deployment.es.us-east-1.aws.found.io:9243"
ELASTICSEARCH_API_KEY = os.getenv("ELASTICSEARCH_API_KEY")  # From environment variable
INDEX_NAME = "secure_commute_logs"
```

### Staging (Self-Hosted)
```python
ELASTICSEARCH_HOST = "https://staging-elastic.yourcompany.com:9200"
ELASTICSEARCH_API_KEY = os.getenv("ELASTICSEARCH_API_KEY")
INDEX_NAME = "secure_commute_logs_staging"
```

---

**Need help?** Check the Elasticsearch documentation: https://www.elastic.co/guide/en/elasticsearch/client/python-api/current/connecting.html
