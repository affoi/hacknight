# SecureCommute AI - Live Demo Script
# Run this to see all 5 priority modes in action

Write-Host "`n╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║        SecureCommute AI - Multi-Route Demo                ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

$route = @{
    source = "Yelahanka"
    destination = "Indiranagar"
    time = "8:30 AM"
}

$priorities = @("time", "budget", "comfort", "safety", "shortest_distance")

foreach ($priority in $priorities) {
    Write-Host "`n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Yellow
    Write-Host "  Priority: $($priority.ToUpper())" -ForegroundColor Green
    Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━" -ForegroundColor Yellow
    
    $route.priority = $priority
    $body = $route | ConvertTo-Json
    
    try {
        $response = Invoke-RestMethod -Uri http://localhost:8000/recommend -Method Post -Body $body -ContentType 'application/json'
        
        Write-Host "`n  PRIMARY ROUTE (Rank 1):" -ForegroundColor Cyan
        Write-Host "  ├─ Transport: $($response.recommended_route.transport_mode)" -ForegroundColor White
        Write-Host "  ├─ Route: $($response.recommended_route.route)" -ForegroundColor White
        Write-Host "  ├─ ETA: $($response.recommended_route.eta_minutes) minutes" -ForegroundColor White
        Write-Host "  ├─ Cost: ₹$($response.recommended_route.estimated_cost)" -ForegroundColor White
        Write-Host "  ├─ Distance: $($response.recommended_route.estimated_distance_km) km" -ForegroundColor White
        Write-Host "  ├─ Comfort: $($response.recommended_route.comfort_level)" -ForegroundColor White
        Write-Host "  └─ Transfers: $($response.recommended_route.transfers)" -ForegroundColor White
        
        Write-Host "`n  ALTERNATIVE ROUTES:" -ForegroundColor Cyan
        foreach ($alt in $response.alternative_routes) {
            Write-Host "  ├─ Rank $($alt.rank): $($alt.transport_mode) | ETA: $($alt.eta_minutes) min | Cost: ₹$($alt.estimated_cost) | Distance: $($alt.estimated_distance_km) km" -ForegroundColor Gray
        }
        
        Write-Host "`n  AI REASONING:" -ForegroundColor Cyan
        Write-Host "  $($response.reason)" -ForegroundColor White
        
        Write-Host "`n  CONDITIONS:" -ForegroundColor Cyan
        Write-Host "  ├─ Traffic: $($response.traffic)" -ForegroundColor White
        Write-Host "  ├─ Weather: $($response.weather)" -ForegroundColor White
        Write-Host "  ├─ Risk Level: $($response.risk_level)" -ForegroundColor White
        Write-Host "  ├─ Confidence: $($response.confidence_score)" -ForegroundColor White
        Write-Host "  └─ Safety: $($response.safety_status)" -ForegroundColor White
        
    } catch {
        Write-Host "  ✗ Error: $($_.Exception.Message)" -ForegroundColor Red
    }
    
    Start-Sleep -Milliseconds 500
}

Write-Host "`n╔════════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║                    Demo Complete!                         ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════════╝`n" -ForegroundColor Cyan

Write-Host "Try it yourself at: http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
