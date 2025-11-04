# 启动A股分时数据挖掘应用
Write-Host "启动应用..."

# 设置PYTHONPATH
$env:PYTHONPATH = "$PWD\src"
Write-Host "PYTHONPATH: $env:PYTHONPATH"

# 运行应用
cd src
python astock_data_mining/main.py