# SecureCommute AI - Simple Demo
Write-Host "`nSecureCommute AI - Multi-Route Demo`n" -ForegroundColor Cyan

$priorities = @("time", "budget", "comfort", "safety", "shortest_distance")

foreach ($priority in $priorities) {
    Write-Host "Testing Priority: $priority" -ForegroundColor Yellow
    
    $body = @{
        source = "Yelahanka"
        destination = "Indiranagar"
        time = "8:30 AM"
        priority = $priority
    } | ConvertTo-Json
    
    $response = Invoke-RestMethod -Uri http://localhost:8000/recommend -Method Post -Body $body -ContentType 'application/json'
    
    Write-Host "  Primary: $($response.recommended_route.transport_mode)" -ForegroundColor Green
    Write-Host "  ETA: $($response.recommended_route.eta_minutes) min | Cost: Rs$($response.recommended_route.estimated_cost) | Distance: $($response.recommended_route.estimated_distance_km) km"
    Write-Host "  Alternatives: $($response.alternative_routes.Count) routes`n"
}

Write-Host "Demo Complete! Visit http://localhost:8000/docs for interactive testing`n" -ForegroundColor Cyan
