# run_dv_coverage.ps1 - Chay ModelSim Code/FSM/Toggle Coverage & Fault Injection Proof
# Dung ModelSim 10.6d tai C:\modeltech64_10.6d\win64\
# Chay: powershell -ExecutionPolicy Bypass -File ic/sim/run_dv_coverage.ps1

$ErrorActionPreference = "Stop"
$SIM_DIR  = $PSScriptRoot
$MSIM_BIN = "C:\modeltech64_10.6d\win64"
$VLIB     = Join-Path $MSIM_BIN "vlib.exe"
$VLOG     = Join-Path $MSIM_BIN "vlog.exe"
$VSIM     = Join-Path $MSIM_BIN "vsim.exe"
$VCOVER   = Join-Path $MSIM_BIN "vcover.exe"

foreach ($exe in @($VLIB, $VLOG, $VSIM, $VCOVER)) {
    if (-not (Test-Path $exe)) { throw "Khong tim thay ModelSim binary: $exe" }
}

Push-Location $SIM_DIR
try {
    $REP_DIR = Join-Path $SIM_DIR "reports"
    $WORK    = Join-Path $SIM_DIR "work_cov"
    $TMP_FI  = Join-Path $REP_DIR ".tmp_fi"
    New-Item -ItemType Directory -Path $REP_DIR -Force | Out-Null
    if (Test-Path $WORK)   { Remove-Item $WORK -Recurse -Force }
    if (Test-Path $TMP_FI) { Remove-Item $TMP_FI -Recurse -Force }
    New-Item -ItemType Directory -Path $TMP_FI -Force | Out-Null

    Write-Host "=== [1/5] BIEN DICH +LINT +COVER=BCESFT ===" -ForegroundColor Cyan
    & $VLIB work_cov | Out-Null
    $lintOut = & $VLOG -work work_cov -lint +cover=bcesft +incdir+../rtl ../rtl/pid_ctrl.v ../rtl/spi_pid_wrapper.v ../tb/tb_pid_ctrl.v ../tb/tb_spi_pid_wrapper.v 2>&1
    $lintOut | Out-File -FilePath (Join-Path $REP_DIR "compile_lint.log") -Encoding utf8
    $lintOut | ForEach-Object { Write-Host $_ }
    if ($LASTEXITCODE -ne 0) { throw "vlog failed with exit code $LASTEXITCODE" }

    Write-Host "`n=== [2/5] MO PHONG tb_pid_ctrl (16.000 MAU) + COVERAGE ===" -ForegroundColor Cyan
    $simPid = & $VSIM -c -coverage -voptargs="+acc" work_cov.tb_pid_ctrl "+VEC=../tb/vectors.txt" -do "coverage save -onexit reports/pid_ctrl.ucdb; run -all; quit -f" 2>&1
    $simPid | Out-File -FilePath (Join-Path $REP_DIR "sim_pid_ctrl.log") -Encoding utf8
    $simPid | Where-Object { $_ -match "kich ban|PASS|FAIL|LECH|Errors:" } | ForEach-Object { Write-Host $_ }

    Write-Host "`n=== [3/5] MO PHONG tb_spi_pid_wrapper (500 MAU) + COVERAGE ===" -ForegroundColor Cyan
    $simSpi = & $VSIM -c -coverage -voptargs="+acc" work_cov.tb_spi_pid_wrapper "+VEC=../tb/vectors.txt" "+N=500" -do "coverage save -onexit reports/spi_wrapper.ucdb; run -all; quit -f" 2>&1
    $simSpi | Out-File -FilePath (Join-Path $REP_DIR "sim_spi_wrapper.log") -Encoding utf8
    $simSpi | Where-Object { $_ -match "PASS|FAIL|LECH|Errors:" } | ForEach-Object { Write-Host $_ }

    Write-Host "`n=== [4/5] TONG HOP BAO CAO COVERAGE (vcover) ===" -ForegroundColor Cyan
    & $VCOVER merge (Join-Path $REP_DIR "merged.ucdb") (Join-Path $REP_DIR "pid_ctrl.ucdb") (Join-Path $REP_DIR "spi_wrapper.ucdb") | Out-Null
    & $VCOVER report -summary -byfile (Join-Path $REP_DIR "pid_ctrl.ucdb")    | Out-File (Join-Path $REP_DIR "cov_pid_ctrl_summary.txt") -Encoding utf8
    & $VCOVER report -details -code bcesft (Join-Path $REP_DIR "pid_ctrl.ucdb") | Out-File (Join-Path $REP_DIR "cov_pid_ctrl_details.txt") -Encoding utf8
    & $VCOVER report -summary -byfile (Join-Path $REP_DIR "spi_wrapper.ucdb") | Out-File (Join-Path $REP_DIR "cov_spi_wrapper_summary.txt") -Encoding utf8
    & $VCOVER report -summary -byfile (Join-Path $REP_DIR "merged.ucdb")      | Out-File (Join-Path $REP_DIR "cov_merged_summary.txt") -Encoding utf8
    & $VCOVER report -details -code bcesft (Join-Path $REP_DIR "merged.ucdb") | Out-File (Join-Path $REP_DIR "cov_merged_details.txt") -Encoding utf8
    Get-Content (Join-Path $REP_DIR "cov_merged_summary.txt")

    Write-Host "`n=== [5/5] KIEM CHUNG FAULT INJECTION (3 KICH BAN TIEM LOI) ===" -ForegroundColor Cyan
    $origLines = Get-Content "..\tb\vectors.txt"

    function New-FaultFile([int]$LineIdx, [int]$ColIdx, [int]$Delta, [string]$OutPath) {
        $copy = $origLines.Clone()
        $parts = ($copy[$LineIdx].Trim() -split "\s+")
        $parts[$ColIdx] = [string]([int]$parts[$ColIdx] + $Delta)
        $copy[$LineIdx] = ($parts -join " ")
        [System.IO.File]::WriteAllLines($OutPath, $copy)
    }

    # FI-1: 1-LSB m1 error on sample #1 (col 12)
    $fi1 = Join-Path $TMP_FI "vec_fi1.txt"
    New-FaultFile -LineIdx 1 -ColIdx 12 -Delta 1 -OutPath $fi1
    $outFi1 = & $VSIM -c work_cov.tb_pid_ctrl "+VEC=reports/.tmp_fi/vec_fi1.txt" -do "run -all; quit -f" 2>&1

    # FI-2: 1-LSB mix_yaw error on sample #5000 (col 11)
    $fi2 = Join-Path $TMP_FI "vec_fi2.txt"
    New-FaultFile -LineIdx 5000 -ColIdx 11 -Delta 1 -OutPath $fi2
    $outFi2 = & $VSIM -c work_cov.tb_pid_ctrl "+VEC=reports/.tmp_fi/vec_fi2.txt" -do "run -all; quit -f" 2>&1

    # FI-3: 1-LSB m4 error via SPI MISO on sample #10 (col 15)
    $fi3 = Join-Path $TMP_FI "vec_fi3.txt"
    New-FaultFile -LineIdx 10 -ColIdx 15 -Delta -1 -OutPath $fi3
    $outFi3 = & $VSIM -c work_cov.tb_spi_pid_wrapper "+VEC=reports/.tmp_fi/vec_fi3.txt" "+N=50" -do "run -all; quit -f" 2>&1

    $fiLog = @()
    $fiLog += "=== FI-1: 1-LSB m1 fault on sample #1 (tb_pid_ctrl) ==="
    $fiLog += ($outFi1 | Where-Object { $_ -match "LECH|kich ban|PASS|FAIL" })
    $fiLog += "`n=== FI-2: 1-LSB mix_yaw fault on sample #5000 (tb_pid_ctrl) ==="
    $fiLog += ($outFi2 | Where-Object { $_ -match "LECH|kich ban|PASS|FAIL" })
    $fiLog += "`n=== FI-3: 1-LSB m4 fault via 192-bit SPI MISO on sample #10 (tb_spi_pid_wrapper) ==="
    $fiLog += ($outFi3 | Where-Object { $_ -match "LECH|PASS|FAIL" })
    $fiLog | Out-File -FilePath (Join-Path $REP_DIR "fault_injection.log") -Encoding utf8
    $fiLog | ForEach-Object { Write-Host $_ }

    Remove-Item $TMP_FI -Recurse -Force -ErrorAction SilentlyContinue
    Remove-Item $WORK   -Recurse -Force -ErrorAction SilentlyContinue
    Write-Host "`nHOAN TAT TOAN BO DV COVERAGE & FAULT INJECTION!" -ForegroundColor Green
}
finally {
    Pop-Location
}
