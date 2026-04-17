#!/usr/bin/env powershell
# DeepSeek-V3 Location-Based Analysis Testing Script
# Tests the new DeepSeek-V3 endpoint for location-specific agricultural insights

# Define colors for output
$SuccessColor = 'Green'
$ErrorColor = 'Red'
$InfoColor = 'Cyan'
$WarningColor = 'Yellow'

# Configuration
$baseUrl = "http://localhost:5000"
$endpoint = "/api/deepseek-v3-location-analysis"
$timeout = 30

Write-Host "╔═══════════════════════════════════════════════════════════════╗" -ForegroundColor $InfoColor
Write-Host "║    DeepSeek-V3 Location-Based Analysis Testing Script        ║" -ForegroundColor $InfoColor
Write-Host "║    Tests location-aware agricultural insights from DeepSeek  ║" -ForegroundColor $InfoColor
Write-Host "╚═══════════════════════════════════════════════════════════════╝" -ForegroundColor $InfoColor

# Test locations covering different regions and climates
$testLocations = @(
    @{ location = "Punjab"; description = "Subtropical north India - wheat, rice, cotton" },
    @{ location = "Tamil Nadu"; description = "Tropical south India - spices, coconut, plantain" },
    @{ location = "Rajasthan"; description = "Arid northwest India - desert crops, spices" },
    @{ location = "Oaxaca"; description = "Tropical Mexico - coffee, cacao, corn" },
    @{ location = "New York"; description = "Temperate USA - apples, wheat, dairy" }
)

# Track test results
$successCount = 0
$failureCount = 0
$results = @()

Write-Host ""
Write-Host "Testing Configuration:" -ForegroundColor $InfoColor
Write-Host "  Base URL: $baseUrl"
Write-Host "  Endpoint: $endpoint"
Write-Host "  Full URL: $baseUrl$endpoint"
Write-Host "  Timeout: ${timeout}s"
Write-Host ""
Write-Host "Starting tests with $($testLocations.Count) locations..." -ForegroundColor $InfoColor
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
Write-Host ""

# Run tests for each location
foreach ($test in $testLocations) {
    $location = $test.location
    $description = $test.description
    
    Write-Host "Testing: $location" -ForegroundColor $InfoColor
    Write-Host "Description: $description" -ForegroundColor Gray
    
    try {
        # Prepare request
        $body = @{
            location = $location
        } | ConvertTo-Json
        
        # Make API call
        $response = Invoke-WebRequest `
            -Uri "$baseUrl$endpoint" `
            -Method POST `
            -ContentType "application/json" `
            -Body $body `
            -UseBasicParsing `
            -TimeoutSec $timeout
        
        # Check status code
        if ($response.StatusCode -eq 200) {
            Write-Host "  ✓ Status: 200 OK" -ForegroundColor $SuccessColor
            
            # Parse response
            $data = $response.Content | ConvertFrom-Json
            
            # Extract key information
            $model = $data.model
            $analysisType = $data.analysis_type
            
            if ($data.data.analysis) {
                $analysis = $data.data.analysis
                
                # Display key insights
                Write-Host "  ✓ Model: $model"
                Write-Host "  ✓ Analysis Type: $analysisType"
                
                if ($analysis.location_characteristics) {
                    $char = $analysis.location_characteristics
                    Write-Host "  ✓ Location Type: $($char.geographic_type)"
                    Write-Host "  ✓ Soil: $($char.soil_complexity)"
                    Write-Host "  ✓ Water: $($char.water_availability)"
                }
                
                if ($analysis.optimal_crop_portfolio) {
                    $crops = $analysis.optimal_crop_portfolio
                    $topCrops = $crops.high_value_crops | Select-Object -First 2
                    Write-Host "  ✓ Top Crops: $($topCrops.crop -join ', ')"
                }
                
                if ($analysis.climate_adaptation_strategy) {
                    $climate = $analysis.climate_adaptation_strategy
                    Write-Host "  ✓ Irrigation: $($climate.irrigation_strategy)"
                }
                
                if ($analysis.market_analysis) {
                    $market = $analysis.market_analysis
                    Write-Host "  ✓ Export Options: $($market.export_opportunities -join ', ')"
                }
                
                # Calculate potential improvement
                if ($analysis.yield_forecasting) {
                    $yield = $analysis.yield_forecasting
                    Write-Host "  ✓ Optimization Potential: $($yield.optimization_potential)"
                }
                
                $successCount++
                $results += @{
                    Location = $location
                    Status = "Success"
                    Model = $model
                    HttpCode = 200
                }
            }
        } else {
            Write-Host "  ✗ Unexpected Status: $($response.StatusCode)" -ForegroundColor $ErrorColor
            $failureCount++
            $results += @{
                Location = $location
                Status = "Failed"
                HttpCode = $response.StatusCode
            }
        }
    }
    catch {
        Write-Host "  ✗ Error: $($_.Exception.Message)" -ForegroundColor $ErrorColor
        $failureCount++
        $results += @{
            Location = $location
            Status = "Error"
            Error = $_.Exception.Message
        }
    }
    
    Write-Host ""
}

# Health check
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
Write-Host "Checking Model Health..." -ForegroundColor $InfoColor

try {
    $healthResponse = Invoke-WebRequest `
        -Uri "$baseUrl/api/models/health" `
        -Method GET `
        -UseBasicParsing `
        -TimeoutSec $timeout
    
    if ($healthResponse.StatusCode -eq 200) {
        $healthData = $healthResponse.Content | ConvertFrom-Json
        Write-Host "  ✓ API Health: $($healthData.status)" -ForegroundColor $SuccessColor
        
        if ($healthData.models.deepseek_v3) {
            $ds = $healthData.models.deepseek_v3
            Write-Host "  ✓ DeepSeek-V3 Status: $($ds.status)"
            Write-Host "  ✓ Model: $($ds.model)"
            Write-Host "  ✓ API Key Configured: $($ds.api_key_configured)"
        }
        
        Write-Host "  ✓ Available Endpoints: $($healthData.endpoints_available.Count)"
    }
}
catch {
    Write-Host "  ✗ Health Check Failed: $($_.Exception.Message)" -ForegroundColor $ErrorColor
}

# Summary Report
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
Write-Host "Test Summary Report" -ForegroundColor $InfoColor
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

Write-Host "Total Tests: $($successCount + $failureCount)" -ForegroundColor $InfoColor
Write-Host "Successful: $successCount" -ForegroundColor $SuccessColor
Write-Host "Failed: $failureCount" -ForegroundColor $(if ($failureCount -gt 0) { $ErrorColor } else { $SuccessColor })

Write-Host ""
Write-Host "Detailed Results:" -ForegroundColor $InfoColor
Write-Host "─────────────────────────────────────────────────────────────"

$results | ForEach-Object {
    $statusColor = if ($_.Status -eq "Success") { $SuccessColor } else { $ErrorColor }
    Write-Host "Location: $($_.Location)" -ForegroundColor $InfoColor
    Write-Host "  Status: $($_.Status)" -ForegroundColor $statusColor
    if ($_.HttpCode) { Write-Host "  HTTP Code: $($_.HttpCode)" }
    if ($_.Error) { Write-Host "  Error: $($_.Error)" }
}

# Performance Analysis
Write-Host ""
Write-Host "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
Write-Host "Performance Notes:" -ForegroundColor $InfoColor
Write-Host "─────────────────────────────────────────────────────────────"
Write-Host "• Response times vary based on API availability"
Write-Host "• Mock data is used when API is unavailable"
Write-Host "• Typical response time: 2-5 seconds"
Write-Host "• Location data quality depends on regional knowledge base"

# Final Status
Write-Host ""
Write-Host "═══════════════════════════════════════════════════════════════"
if ($failureCount -eq 0) {
    Write-Host "❑ All Tests Passed! ✓" -ForegroundColor $SuccessColor
    Write-Host "  DeepSeek-V3 location analysis is working correctly"
} else {
    Write-Host "❑ Some Tests Failed" -ForegroundColor $WarningColor
    Write-Host "  Check error messages above and verify API configuration"
}
Write-Host "═══════════════════════════════════════════════════════════════"

# Usage examples
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor $InfoColor
Write-Host "1. Review the analysis results above"
Write-Host "2. Check DEEPSEEK_V3_GUIDE.md for integration options"
Write-Host "3. Test with your specific farming locations"
Write-Host "4. Integrate with frontend using provided examples"
Write-Host ""

# Exit with appropriate code
exit $(if ($failureCount -eq 0) { 0 } else { 1 })
