# Test Elasticsearch Integration
Write-Host ""
Write-Host "=========================================================" -ForegroundColor Cyan
Write-Host "  SecureCommute AI - Elasticsearch Integration Test" -ForegroundColor Cyan
Write-Host "=========================================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Check Elasticsearch connection status
Write-Host "Step 1: Checking Elasticsearch connection..." -ForegroundColor Yellow
try {
    $status = Invoke-RestMethod -Uri http://localhost:8000/elasticsearch/status -Method Get
    Write-Host "Success - Elasticsearch Status:" -ForegroundColor Green
    Write-Host "  Connected: $($status.connected)" -ForegroundColor White
    Write-Host "  Host: $($status.host)" -ForegroundColor White
    Write-Host "  Index: $($status.index)" -ForegroundColor White
    Write-Host "  Document Count: $($status.document_count)" -ForegroundColor White
    Write-Host "  Message: $($status.message)" -ForegroundColor White
    Write-Host ""
    
    if (-not $status.connected) {
        Write-Host "Error - Elasticsearch is not connected" -ForegroundColor Red
        Write-Host "Please check your configuration in elastic_logger.py" -ForegroundColor Red
        Write-Host ""
        exit 1
    }
}
catch {
    Write-Host "Error checking Elasticsearch status" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host ""
    exit 1
}

# Step 2: Send a test commute request
Write-Host "Step 2: Sending test commute request..." -ForegroundColor Yellow
$testRequest = @{
    source = "Yelahanka"
    destination = "Indiranagar"
    time = "8:30 AM"
    priority = "budget"
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri http://localhost:8000/recommend -Method Post -Body $testRequest -ContentType 'application/json'
    Write-Host "Success - Recommendation generated!" -ForegroundColor Green
    Write-Host "  Transport Mode: $($response.recommended_route.transport_mode)" -ForegroundColor White
    Write-Host "  ETA: $($response.recommended_route.eta_minutes) minutes" -ForegroundColor White
    Write-Host "  Cost: Rs $($response.recommended_route.estimated_cost)" -ForegroundColor White
    Write-Host "  Safety: $($response.safety_status)" -ForegroundColor White
    Write-Host ""
}
catch {
    Write-Host "Error sending request" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host ""
    exit 1
}

# Step 3: Wait for logging
Write-Host "Step 3: Waiting for Elasticsearch logging..." -ForegroundColor Yellow
Start-Sleep -Seconds 2

# Step 4: Check updated document count
Write-Host "Step 4: Verifying data in Elasticsearch..." -ForegroundColor Yellow
try {
    $newStatus = Invoke-RestMethod -Uri http://localhost:8000/elasticsearch/status -Method Get
    Write-Host "Success - Updated Elasticsearch Status:" -ForegroundColor Green
    Write-Host "  Document Count: $($newStatus.document_count)" -ForegroundColor White
    
    if ($newStatus.document_count -gt $status.document_count) {
        Write-Host ""
        Write-Host "SUCCESS! Data was logged to Elasticsearch!" -ForegroundColor Green
        $newDocs = $newStatus.document_count - $status.document_count
        Write-Host "  New documents added: $newDocs" -ForegroundColor White
    }
    else {
        Write-Host ""
        Write-Host "Warning: Document count did not increase" -ForegroundColor Yellow
        Write-Host "  Logging might have failed or data not indexed yet" -ForegroundColor Yellow
    }
}
catch {
    Write-Host "Error checking updated status" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
}

Write-Host ""
Write-Host "=========================================================" -ForegroundColor Cyan
Write-Host "                    Test Complete!" -ForegroundColor Cyan
Write-Host "=========================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "1. Check your Kibana dashboard to see the logged data" -ForegroundColor White
Write-Host "2. Look for index: secure_commute_logs" -ForegroundColor White
Write-Host "3. Create visualizations for transport modes and costs" -ForegroundColor White
Write-Host ""
