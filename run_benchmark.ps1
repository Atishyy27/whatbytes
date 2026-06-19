$proc = Start-Process "python" -ArgumentList "manage.py runserver 8000" -PassThru -NoNewWindow
Start-Sleep -Seconds 5
foreach ($v in 5, 10, 25, 50) {
  Write-Host "Running $v VUs..."
  $env:VUS = $v
  k6 run load_test_auth.js > "results_runserver_$v.txt"
}
Stop-Process -Id $proc.Id -Force
