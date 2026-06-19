param (
    [int[]]$WorkersList = @(2, 4, 8, 16)
)

foreach ($w in $WorkersList) {
    Write-Host "========================================="
    Write-Host "Sweeping with $w Workers..."
    Write-Host "========================================="
    
    # Update docker-compose and restart web
    (Get-Content docker-compose.yml) -replace '--workers \d+', "--workers $w" | Set-Content docker-compose.yml
    docker compose up -d
    
    # Wait for Gunicorn to start
    Start-Sleep -Seconds 5
    
    # Start docker stats logging in background
    $job = Start-Job -ScriptBlock { docker stats web --format "table {{.CPUPerc}}\t{{.MemUsage}}" > "docker_stats_workers_$using:w.txt" }
    
    # Run k6
    $env:VUS = 50
    k6 run load_test_auth.js > "results_pbkdf2_workers_$w.txt"
    
    # Stop docker stats
    Stop-Job -Job $job
    Remove-Job -Job $job -Force
}

Write-Host "Sweep Complete!"
