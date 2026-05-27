Set-Location $PSScriptRoot\..\backend
$env:PYTHONPATH = "."
py -3 -m grpc_tools.protoc -I proto --python_out=app/grpc_gen --grpc_python_out=app/grpc_gen proto/alert_gateway.proto

$grpcFile = "app\grpc_gen\alert_gateway_pb2_grpc.py"
$raw = Get-Content -Raw -Encoding UTF8 $grpcFile
$fixed = $raw -replace '(?m)^import alert_gateway_pb2 as alert__gateway__pb2\s*$', 'from . import alert_gateway_pb2 as alert__gateway__pb2'
if ($fixed -ne $raw) {
    Set-Content -NoNewline -Encoding UTF8 $grpcFile $fixed
    Write-Host "已修正包内相对导入: $grpcFile"
} else {
    Write-Host "未找到需替换的顶层 import（可能已是相对导入）"
}
