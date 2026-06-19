$proc = Start-Process "waitress-serve" -ArgumentList "--port=8000 healthcare_backend.wsgi:application" -PassThru -NoNewWindow
Start-Sleep -Seconds 5
foreach ($v in 5, 10, 25, 50) {
  Write-Host "Running Waitress $v VUs..."
  $env:VUS = $v
  k6 run load_test_auth.js > "results_waitress_$v.txt"
}
Stop-Process -Id $proc.Id -Force
