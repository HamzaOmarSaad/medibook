$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$mysqlService = Get-Service -Name "MySQL80" -ErrorAction SilentlyContinue
$mysqlExe = Join-Path $env:ProgramFiles "MySQL\MySQL Server 8.0\bin\mysql.exe"
$serviceNames = @("appointment", "doctor", "billing", "patient", "notification")
$serviceEnvFiles = @(
    $serviceNames | ForEach-Object {
        Join-Path (Join-Path $projectRoot "services\$_") ".env"
    }
)

if (-not $mysqlService -or $mysqlService.Status -ne "Running") {
    throw "MySQL80 must be installed and running before database setup."
}
if (-not (Test-Path -LiteralPath $mysqlExe)) {
    throw "mysql.exe was not found at the default MySQL 8.0 installation path."
}
foreach ($envFile in $serviceEnvFiles) {
    if ((Test-Path -LiteralPath $envFile) -and (Get-Item -LiteralPath $envFile).Length -gt 0) {
        throw "A service .env file already contains settings. Refusing to overwrite: $envFile"
    }
}

$secureRootPassword = Read-Host "Enter the MySQL root password" -AsSecureString
$passwordPointer = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secureRootPassword)
$rootPassword = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($passwordPointer)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($passwordPointer)

if ([string]::IsNullOrWhiteSpace($rootPassword)) {
    throw "A MySQL root password is required."
}

function Invoke-MySqlText {
    param(
        [Parameter(Mandatory = $true)][string]$Sql,
        [string]$User = "root",
        [string]$Database = ""
    )

    $startInfo = [System.Diagnostics.ProcessStartInfo]::new()
    $startInfo.FileName = $mysqlExe
    $startInfo.Arguments = "--protocol=TCP --host=127.0.0.1 --user=$User --default-character-set=utf8mb4 --batch --skip-column-names"
    if ($Database) {
        $startInfo.Arguments += " --database=$Database"
    }
    $startInfo.UseShellExecute = $false
    $startInfo.RedirectStandardInput = $true
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true

    $process = [System.Diagnostics.Process]::Start($startInfo)
    $process.StandardInput.Write($Sql)
    $process.StandardInput.Close()
    $output = $process.StandardOutput.ReadToEnd()
    $errorOutput = $process.StandardError.ReadToEnd()
    $process.WaitForExit()
    if ($process.ExitCode -ne 0) {
        throw "MySQL command failed: $errorOutput"
    }
    return $output.Trim()
}

$appPasswordBytes = New-Object byte[] 32
$randomGenerator = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$randomGenerator.GetBytes($appPasswordBytes)
$randomGenerator.Dispose()
$appPassword = [Convert]::ToBase64String($appPasswordBytes).TrimEnd("=").Replace("+", "-").Replace("/", "_")
[Array]::Clear($appPasswordBytes, 0, $appPasswordBytes.Length)

$env:MYSQL_PWD = $rootPassword
try {
    $version = Invoke-MySqlText -Sql "SELECT VERSION();"
    if (-not $version.StartsWith("8.0.")) {
        throw "MySQL 8.0 is required. Detected version: $version"
    }

    $existingDatabase = Invoke-MySqlText -Sql "SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA WHERE SCHEMA_NAME = 'clinic_system';"
    if ($existingDatabase) {
        throw "clinic_system already exists. Refusing to overwrite existing data."
    }

    foreach ($envFile in $serviceEnvFiles) {
        [System.IO.File]::WriteAllText(
            $envFile,
            "CLINIC_DB_PASSWORD=$appPassword`n",
            [System.Text.UTF8Encoding]::new($false)
        )
    }

    $schemaSql = [System.IO.File]::ReadAllText((Join-Path $projectRoot "database\schema.sql"))
    Invoke-MySqlText -Sql $schemaSql | Out-Null

    $sampleSql = [System.IO.File]::ReadAllText((Join-Path $projectRoot "database\sample_data.sql"))
    $placeholder = "IDENTIFIED BY 'choose_a_password'"
    if (-not $sampleSql.Contains($placeholder)) {
        throw "The clinic_user password placeholder was not found in sample_data.sql."
    }
    $sampleSql = $sampleSql.Replace($placeholder, "IDENTIFIED BY '$appPassword'")
    Invoke-MySqlText -Sql $sampleSql | Out-Null

    $env:MYSQL_PWD = $appPassword
    $counts = Invoke-MySqlText `
        -Sql "SELECT (SELECT COUNT(*) FROM doctors), (SELECT COUNT(*) FROM slots), (SELECT COUNT(*) FROM insurance_plans);" `
        -User "clinic_user" `
        -Database "clinic_system"
    if ($counts -ne "5`t20`t3") {
        throw "Database verification returned unexpected sample counts: $counts"
    }

    Write-Output "MySQL $version is ready. clinic_system contains 5 doctors, 20 slots, and 3 insurance plans. clinic_user is configured."
    Write-Output "The local database password is stored in each service's .env and excluded from Git."
}
finally {
    Remove-Item Env:MYSQL_PWD -ErrorAction SilentlyContinue
    $rootPassword = $null
    $appPassword = $null
}
