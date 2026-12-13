# Сохранить всё новое перед переустановкой Windows: Claude, остальное с C:, проекты с E:, Meetup C++ с UGREEN. Всё ложится на D:.
# С диска C: только читает, ничего на нём не меняет и не удаляет.
param([switch]$Test)
$ErrorActionPreference = 'Continue'
$user = $env:USERPROFILE
$app  = "$env:LOCALAPPDATA\Claude-Data\claude_pzs8sxrjxfjjc"
$D    = 'D:\Перенос системы\Claude последняя копия'
$old  = 'D:\Перенос системы\Копия C\Users\USER'
$bad  = New-Object System.Collections.ArrayList

if (-not $Test) {
  while ($p = Get-Process claude, Code -ErrorAction SilentlyContinue) {
    Write-Host ''
    Write-Host 'Claude или VS Code ещё открыты:' (($p | Select-Object -ExpandProperty Name -Unique) -join ', ') -ForegroundColor Yellow
    Write-Host 'Закройте VS Code. Claude: значок у часов -> правая кнопка -> Quit (Выход).'
    Read-Host 'Закрыли? Нажмите Enter'
  }
}
if (-not $Test) {
  $o = Get-Process Resolve, AfterFX, 'Adobe Premiere Pro', 'Adobe Media Encoder', Photoshop, Illustrator, 'Cinema 4D', ChatGPT, Obsidian -ErrorAction SilentlyContinue
  if ($o) { Write-Host 'Ещё открыты:' (($o | Select-Object -ExpandProperty Name -Unique) -join ', ') -ForegroundColor Yellow; Read-Host 'Сохраните работу, закройте их и нажмите Enter' }
}
if (-not (Test-Path 'D:\')) { Write-Host 'Нет диска D: - запустите снова, когда он появится.' -ForegroundColor Red; exit 1 }
New-Item -ItemType Directory -Force $D | Out-Null

function Copy-Tree($name, $from, $to, $extra) {
  Write-Host ('{0,-46}' -f $name) -NoNewline
  if (-not (Test-Path $from)) { Write-Host 'нет такой папки, пропускаю'; return }
  $log = "$D\журнал.log"
  $a = @($from, $to, '/E', '/XJ', '/R:1', '/W:1', '/MT:4', '/NP', '/NFL', '/NDL', "/UNILOG+:$log") + $extra
  & robocopy @a | Out-Null
  if ($LASTEXITCODE -ge 8) { Write-Host 'есть ошибки' -ForegroundColor Yellow; [void]$bad.Add($name) } else { Write-Host 'готово' -ForegroundColor Green }
}

Write-Host "`n1. Claude с диска C: на D:"
Copy-Tree 'Переписки, память, навыки (.claude)' "$user\.claude" "$D\.claude" @('/XF', '.credentials.json')
foreach ($f in '.claude.json', '.gitconfig') { if (Test-Path "$user\$f") { Copy-Item "$user\$f" "$D\$f" -Force } }
$skip = 'vm_bundles','claude-code','claude-code-vm','claude-code-spare','Cache','Code Cache','GPUCache','GrShaderCache','ShaderCache','Shared Dictionary','Crashpad','Network','GPUPersistentCache','fcache','sentry','logs' | ForEach-Object { "$app\$_" }
Copy-Tree 'Список сессий приложения Claude' $app "$D\Claude-Data" (@('/XD') + $skip + @('/XF', 'Cookies*', 'lockfile'))
Copy-Tree 'Настройки VS Code' "$env:APPDATA\Code\User" "$D\Code-User" @()
Copy-Tree 'Временные папки сессий' "$env:LOCALAPPDATA\Temp\claude" "$D\Temp-claude" @('/XD', 'bash-edit-diff', 'bundled-skills', 'node_modules', 'C--Users*', 'fswatch*')

Write-Host "`n2. Сверка с диском C:"
$n = 0; $lost = @()
Get-ChildItem "$user\.claude\projects" -Recurse -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
  $n++
  $rel = $_.FullName.Substring("$user\.claude".Length)
  $c = Get-Item -LiteralPath "$D\.claude$rel" -Force -ErrorAction SilentlyContinue
  if (-not $c -or ((-not $Test) -and $c.Length -ne $_.Length)) {
    $lost += $rel
    if (Test-Path -LiteralPath "$old\.claude$rel") { Copy-Item -LiteralPath "$old\.claude$rel" "$D\.claude$rel" -Force }
  }
}
$s = @(Get-ChildItem "$D\Claude-Data\claude-code-sessions" -Recurse -Filter 'local_*.json').Count
Write-Host "   файлов переписок и памяти: $n, не совпало: $($lost.Count); сессий в списке: $s"
if ($lost.Count) { [void]$bad.Add('переписки'); $lost | Select-Object -First 20 | ForEach-Object { Write-Host "   $_" } }

Write-Host "`n3. Остальное с диска C: (документы, Adobe, Cinema 4D, Resolve, плагины)"
$py = Get-Command python, py -ErrorAction SilentlyContinue | Select-Object -First 1
if ($py) {
  $a = @('-I', '-B', 'D:\Перенос системы\Скрипты\Обновить-копию-C.py'); if ($Test) { $a += '--test' }
  & $py.Source @a
  if ($LASTEXITCODE -ne 0) { [void]$bad.Add('файлы с диска C: (список выше)') }
} else { Write-Host '   не найден Python' -ForegroundColor Yellow; [void]$bad.Add('остальное с C: не обновлено, нет Python') }

Write-Host "`n4. Проекты на D:"
Copy-Tree 'Все проекты с E:' 'E:\Projects' 'D:\Копия E Projects 2026-12-14\Projects' @('/XD', 'node_modules')
$meet = '2026.12.03 MEETUP C++'
if (Test-Path "G:\$meet") { Copy-Tree 'Meetup C++ с UGREEN (только новое)' "G:\$meet" "D:\$meet" @('/XO') }
else { Write-Host '   UGREEN не подключён или уже очищен, пропускаю' }

Write-Host "`n5. Что не отправлено на GitHub"
$clean = $true
& git -C 'E:\Projects\Detective-game-BUNKER' worktree list --porcelain | Select-String '^worktree ' | ForEach-Object {
  $w = $_.Line.Substring(9)
  $ch = @(& git -C $w status --porcelain 2>$null).Count
  $up = @(& git -C $w log --oneline HEAD --not --remotes 2>$null).Count
  if ($ch -or $up) { $clean = $false; Write-Host "   $w : незакоммиченных файлов $ch, неотправленных коммитов $up" }
}
if ($clean) { Write-Host '   всё отправлено' } else { Write-Host '   (эти файлы лежат на E: и в копии проектов на D:)' }

$res = if ($bad.Count) { 'ЕСТЬ ЗАМЕЧАНИЯ: ' + ($bad -join '; ') + '. Журнал: ' + "$D\журнал.log" } else { 'ВСЁ СОХРАНЕНО на D:.' }
"$(Get-Date -Format 'dd.MM.yyyy HH:mm') $res (переписок $n, сессий $s)" | Out-File "$D\ИТОГ.txt" -Encoding utf8
$col = if ($bad.Count) { 'Yellow' } else { 'Green' }
Write-Host "`n$res`n" -ForegroundColor $col
