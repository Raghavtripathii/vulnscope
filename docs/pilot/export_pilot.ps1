# Exports the pilot results from the database. Run from the vulnscope folder.
# Reads pilot-private\participants.txt (one college email per line).
# Writes pilot-private\pilot_results.csv (anonymous IDs) and pilot-private\id_map.csv (PRIVATE).
$ErrorActionPreference = "Stop"

$exercises = @("sqli-py-login", "xss-js-comment", "secret-py-api-key", "auth-py-jwt-unverified")
$emails = Get-Content pilot-private\participants.txt | ForEach-Object { $_.Trim().ToLower() } | Where-Object { $_ } | Sort-Object -Unique
$list = ($exercises | ForEach-Object { "'$_'" }) -join ","

$query = "SELECT lower(u.email) AS email, a.exercise_id, COUNT(*) AS attempts, BOOL_OR(a.passed) AS solved, ROUND(EXTRACT(EPOCH FROM (MIN(a.created_at) FILTER (WHERE a.passed) - MIN(a.created_at)))) AS seconds_to_pass FROM exercise_attempts a JOIN users u ON u.id = a.user_id WHERE a.exercise_id IN ($list) GROUP BY lower(u.email), a.exercise_id"
$csv = docker compose exec -T db psql -U vulnscope -d vulnscope -c "\copy ($query) TO STDOUT WITH CSV HEADER"
$data = @($csv | ConvertFrom-Csv)

$map = @()
$results = @()
$n = 0
foreach ($e in $emails) {
    $n++
    $label = "P{0:D2}" -f $n
    $map += [pscustomobject]@{ id = $label; email = $e }
    foreach ($ex in $exercises) {
        $row = $data | Where-Object { $_.email -eq $e -and $_.exercise_id -eq $ex }
        $results += [pscustomobject]@{
            id = $label
            exercise = $ex
            attempted = [bool]$row
            attempts = $(if ($row) { [int]$row.attempts } else { 0 })
            solved = $(if ($row -and $row.solved -eq "t") { 1 } else { 0 })
            seconds_to_pass = $(if ($row -and $row.seconds_to_pass) { $row.seconds_to_pass } else { "" })
        }
    }
}

$map | Export-Csv pilot-private\id_map.csv -NoTypeInformation
$results | Export-Csv pilot-private\pilot_results.csv -NoTypeInformation

Write-Host ""
Write-Host "People on the list: $($emails.Count)"
Write-Host ""
Write-Host "Per person:"
$results | Group-Object id | ForEach-Object {
    [pscustomobject]@{
        id = $_.Name
        attempted = @($_.Group | Where-Object { $_.attempted }).Count
        solved = ($_.Group | Measure-Object solved -Sum).Sum
    }
} | Format-Table -AutoSize
Write-Host "Per exercise:"
$results | Group-Object exercise | ForEach-Object {
    [pscustomobject]@{
        exercise = $_.Name
        attempted = @($_.Group | Where-Object { $_.attempted }).Count
        solved = ($_.Group | Measure-Object solved -Sum).Sum
        of = $_.Count
    }
} | Format-Table -AutoSize