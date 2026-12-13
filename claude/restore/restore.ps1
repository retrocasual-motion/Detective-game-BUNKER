# Вернуть Claude, VS Code и настройки на чистую Windows. Запускать ОДИН раз, до начала работы.
param([string]$Home2 = $env:USERPROFILE, [switch]$Test)
$ErrorActionPreference = 'Continue'
$src = 'D:\Перенос системы\Claude последняя копия'
if (-not (Test-Path "$src\.claude")) { $src = 'G:\Перенос системы\Claude последняя копия' }
$old = Split-Path $src | Join-Path -ChildPath 'Копия C\Users\USER'
$keys = Split-Path $src | Join-Path -ChildPath 'Ключи и лицензии'
$app = "$Home2\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc"
$ok = $true
function Stop-Here($t) { Write-Host "`nСТОП: $t`n" -ForegroundColor Red; exit 1 }

Write-Host "`n1. Проверка"
if (-not $Test) {
  if ($env:USERPROFILE -ne 'C:\Users\USER') { Stop-Here "папка пользователя $env:USERPROFILE, а нужна C:\Users\USER. Создайте учётную запись с именем USER и войдите под ней." }
  if (-not (Test-Path 'E:\Projects\Detective-game-BUNKER\.git')) { Stop-Here 'нет E:\Projects\Detective-game-BUNKER. Верните букву E: диску MAIN.' }
  if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Stop-Here 'не установлен Git (шаг с программами).' }
  if (-not (Test-Path $app)) { Stop-Here 'сначала один раз откройте Claude, войдите в свой аккаунт и закройте его.' }
  while (Get-Process claude, Code -ErrorAction SilentlyContinue) {
    Write-Host '   Закройте VS Code и Claude (значок у часов -> правая кнопка -> Quit).' -ForegroundColor Yellow
    Read-Host '   Закрыли? Нажмите Enter'
  }
}
if (-not (Test-Path "$src\.claude")) { Stop-Here 'не найдена копия Claude ни на D:, ни на G:.' }
Write-Host "   копия: $src"

function Copy-Tree($name, $from, $to, $extra) {
  Write-Host ('   {0,-44}' -f $name) -NoNewline
  if (-not (Test-Path $from)) { Write-Host 'в копии нет, пропускаю'; return }
  $a = @($from, $to, '/E', '/XJ', '/R:1', '/W:1', '/MT:8', '/NP', '/NFL', '/NDL', '/NJH', '/NJS') + $extra
  & robocopy @a | Out-Null
  if ($LASTEXITCODE -ge 8) { Write-Host 'ошибка' -ForegroundColor Red; $script:ok = $false } else { Write-Host 'готово' -ForegroundColor Green }
}

Write-Host "`n2. Возврат"
Copy-Tree 'Переписки, память, навыки' "$src\.claude" "$Home2\.claude" @('/XF', '.credentials.json')
# чего нет в последней копии - из более ранней, только недостающее
Copy-Tree 'Недостающее из ранней копии' "$old\.claude" "$Home2\.claude" @('/XC', '/XN', '/XO', '/XF', '.credentials.json')
foreach ($f in '.claude.json', '.gitconfig') {
  if (Test-Path "$src\$f") {
    if (Test-Path "$Home2\$f") { Copy-Item "$Home2\$f" "$Home2\$f.new-windows" -Force }
    Copy-Item "$src\$f" "$Home2\$f" -Force
  }
}
foreach ($x in 'claude-code-sessions','local-agent-mode-sessions','side-session-notes','scheduled-task-grants','Claude Extensions','Claude Extensions Settings') {
  Copy-Tree "Приложение: $x" "$src\Claude-Data\$x" "$app\$x" @('/XF', '*.enc')
}
foreach ($f in 'claude_desktop_config.json','extensions-installations.json','git-worktrees.json','ccd-session-presets.json') {
  if (Test-Path "$src\Claude-Data\$f") {
    if (Test-Path "$app\$f") { Copy-Item "$app\$f" "$app\$f.new-windows" -Force }
    Copy-Item "$src\Claude-Data\$f" "$app\$f" -Force
  }
}
Copy-Tree 'Настройки VS Code' "$src\Code-User" "$Home2\AppData\Roaming\Code\User" @()
Copy-Tree 'Временные папки сессий' "$src\Temp-claude" "$Home2\AppData\Local\Temp\claude" @()

if (-not $Test) {
  Write-Host "`n3. Настройки Windows"
  # диски E: и D: остались от прежней Windows: без этого git откажется с ними работать
  & git config --global --replace-all safe.directory 'E:/Projects/*' '^E:/Projects/\*$'
  & git config --global core.longpaths true
  $k = "$keys\Переменные среды\KIE_API_KEY.txt"
  if (Test-Path $k) {
    $v = ((Get-Content $k -Raw).Trim() -replace '^\s*KIE_API_KEY\s*[=:]\s*', '').Trim('"', "'", ' ')
    if ($v -and $v -notmatch '\s') { [Environment]::SetEnvironmentVariable('KIE_API_KEY', $v, 'User'); Write-Host '   ключ KIE возвращён (на экран не выводится)' }
    else { Write-Host '   ключ KIE не распознан - скажите об этом Claude' -ForegroundColor Yellow }
  }
  Write-Host '   Windows спросит разрешение на длинные пути файлов - нажмите «Да».'
  try { Start-Process powershell -Verb RunAs -Wait -ArgumentList '-NoProfile -Command "Set-ItemProperty HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem LongPathsEnabled 1"' } catch { Write-Host '   пропущено, не критично' }
}

$s = @(Get-ChildItem "$app\claude-code-sessions" -Recurse -Filter 'local_*.json' -ErrorAction SilentlyContinue).Count
$j = @(Get-ChildItem "$Home2\.claude\projects" -Recurse -Filter '*.jsonl' -ErrorAction SilentlyContinue).Count
$m = @(Get-ChildItem "$Home2\.claude\projects\E--Projects-Detective-game-BUNKER\memory" -Filter '*.md' -ErrorAction SilentlyContinue).Count
Write-Host "`nИтог: сессий в списке $s, файлов переписок $j, записей памяти $m"
if ($ok -and $s -and $j -and $m) { Write-Host 'ГОТОВО. Можно открывать Claude.' -ForegroundColor Green } else { Write-Host 'НЕ ВСЁ ВЕРНУЛОСЬ. Сфотографируйте это окно и покажите Claude.' -ForegroundColor Yellow }
