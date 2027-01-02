# Auto Economy for Millennium Dawn: keeps the record of your games.
# The game writes everything into logs\game.log and starts that file anew each time it opens. This program copies the
# lines of the mod and of your country into the folder MD_Auto_Economy_Logs, one folder for each game, and makes
# tables and a summary from them. While the game runs it repeats this every few minutes and stops when the game closes.
# It reads logs\game.log and logs\error.log, writes only into MD_Auto_Economy_Logs and sends nothing anywhere.
param([string]$LogDir = '', [string]$OutDir = '', [string]$Lang = '', [int]$Minutes = 5, [switch]$Once)
$ErrorActionPreference = 'Stop'
$inv = [Globalization.CultureInfo]::InvariantCulture
$here = Get-Culture
$utf = New-Object Text.UTF8Encoding($true)
if (-not $Lang) { $Lang = (Get-UICulture).TwoLetterISOLanguageName }
function T($en, $pt) { if ($Lang -eq 'pt') { $pt } else { $en } }

# ---------------------------------------------------------------- where the game keeps its logs
if (-not $LogDir) {
    $try = @(Join-Path $PSScriptRoot '..\..\logs'); $docs = [Environment]::GetFolderPath('MyDocuments')
    if ($docs) { $try += Join-Path $docs 'Paradox Interactive\Hearts of Iron IV\logs' }
    foreach ($d in $try) { if (Test-Path -LiteralPath (Join-Path $d 'game.log')) { $LogDir = (Resolve-Path -LiteralPath $d).Path; break } }
}
if (-not $LogDir -or -not (Test-Path -LiteralPath (Join-Path $LogDir 'game.log'))) {
    Write-Host (T 'I could not find the file game.log. Play once with the mod, then open this again. The mod must be in Documents\Paradox Interactive\Hearts of Iron IV\mod.' 'Não encontrei o arquivo game.log. Jogue uma vez com o mod e abra isto de novo. O mod precisa estar em Documentos\Paradox Interactive\Hearts of Iron IV\mod.')
    exit 1
}
$game = Join-Path $LogDir 'game.log'
$errs = Join-Path $LogDir 'error.log'
$root = Split-Path -Parent $LogDir
if (-not $OutDir) { $OutDir = Join-Path $root 'MD_Auto_Economy_Logs' }
[void][IO.Directory]::CreateDirectory($OutDir)

# ---------------------------------------------------------------- names of the numbers, for the tables
$names = @{
    gdp = 'GDP (billions)|PIB (bilhões)'; pc = 'GDP per person (thousands)|PIB por pessoa (mil)'; pop = 'People (millions)|População (milhões)'; prod = 'Productivity|Produtividade'
    debt = 'Debt (billions)|Dívida (bilhões)'; tre = 'Treasury (billions)|Tesouro (bilhões)'; rate = 'Weekly balance|Saldo semanal'; inc = 'Weekly income|Renda semanal'; exp = 'Weekly spending|Gasto semanal'
    int = 'Interest %|Juros %'; infl = 'Inflation|Inflação'; curr = 'Currency strength|Força da moeda'; pt = 'Population tax %|Imposto da população %'; ct = 'Corporate tax %|Imposto das empresas %'
    ptax = 'From population tax|Do imposto da população'; ctax = 'From corporate tax|Do imposto das empresas'; inv = 'Foreign investments|Investimentos no exterior'; invr = 'From investments|Dos investimentos'
    debtr = 'Interest paid|Juros pagos'; army = 'Army cost|Custo do exército'; navy = 'Navy cost|Custo da marinha'; air = 'Air force cost|Custo da força aérea'; cgp = 'Consumer goods|Bens de consumo'; cb = 'Central bank rate|Juros do banco central'
    civ = 'Civilian factories built|Fábricas civis construídas'; mil = 'Military factories built|Fábricas militares construídas'; dock = 'Dockyards built|Estaleiros construídos'; off = 'Offices|Escritórios'; agr = 'Farms|Fazendas'
    chip = 'Chip plants|Fábricas de chips'; comp = 'Composite plants|Fábricas de compósitos'; ref = 'Refineries|Refinarias'; net = 'Internet stations|Estações de internet'
    efos = 'Energy: fossil|Energia: fóssil'; enuc = 'Energy: nuclear|Energia: nuclear'; ehyd = 'Energy: water|Energia: água'; civn = 'Civilian factories|Fábricas civis'; avail = 'Free civilian factories|Fábricas civis livres'
    miln = 'Military factories|Fábricas militares'; dockn = 'Dockyards|Estaleiros'; free = 'Free building slots|Espaços livres'; open = 'Open orders|Encomendas abertas'; leased = 'Leased factories|Fábricas alugadas'
    esum = 'Energy made|Energia produzida'; euse = 'Energy used|Energia usada'; ebal = 'Energy balance|Saldo de energia'; oil = 'Oil|Petróleo'; fuel = 'Fuel (1 = full)|Combustível (1 = cheio)'
    stab = 'Stability|Estabilidade'; ws = 'War support|Apoio à guerra'; pp = 'Political Power|Poder político'; ppd = 'Political Power a day|Poder político por dia'; un = 'Unemployment|Desemprego'; work = 'Workers found|Trabalhadores encontrados'
    spd = 'Construction speed bonus|Bônus de construção'; cg = 'Consumer goods bonus|Bônus de bens de consumo'; grow = 'Productivity growth bonus|Bônus de produtividade'; dom = 'Independence %|Independência %'; armies = 'Divisions|Divisões'; slots = 'Research slots|Espaços de pesquisa'
    cyc = 'Economic cycle (0-5)|Ciclo econômico (0-5)'; cor = 'Corruption (1-10)|Corrupção (1-10)'; trade = 'Trade law (1-6)|Lei de comércio (1-6)'; law = 'Employment law (1-5)|Lei trabalhista (1-5)'; mine = 'Mining law (1-5)|Lei de mineração (1-5)'; care = 'Healthcare law (1-4)|Lei de saúde (1-4)'
    bur = 'Budget: bureaucracy|Orçamento: burocracia'; pol = 'Budget: police|Orçamento: polícia'; edu = 'Budget: education|Orçamento: educação'; hea = 'Budget: health|Orçamento: saúde'; soc = 'Budget: social|Orçamento: social'; milb = 'Budget: military|Orçamento: militar'
    ver = 'Mod number|Número do mod'; mode = 'Goal (0 balanced, 1 growth, 2 army)|Objetivo (0 equilíbrio, 1 crescimento, 2 exército)'; on = 'Switches|Botões'; state = 'State|Situação'; goal = 'Saving for move|Guardando para'; cost = 'Costs|Custo'
    trend = 'Growth trend %|Tendência de crescimento %'; danger = 'Debt danger|Perigo da dívida'; end = 'Plan ends|Fim do plano'; war = 'War planned|Guerra planejada'; keep = 'PP kept|PP guardado'; threat = 'World tension|Tensão mundial'; ai = 'Computer player|Jogador do computador'
}
$order = 'gdp pc pop prod debt tre rate inc exp int infl curr pt ct ptax ctax inv invr debtr army navy air cgp cb civ mil dock off agr chip comp ref net efos enuc ehyd civn avail miln dockn free open leased esum euse ebal oil fuel stab ws pp ppd un work spd cg grow dom armies slots cyc cor trade law mine care bur pol edu hea soc milb ver mode on state goal cost trend danger end war keep threat'.Split(' ')
$orderW = 'gdp tre rate debt int infl pp stab avail fuel open free goal danger mode state'.Split(' ')
$orderC = 'gdp pc prod debt int civ mil off stab pt ct state ai'.Split(' ')
function Title($k) { $a = $names[$k]; if (-not $a) { return $k }; $b = $a.Split('|'); T $b[0] $b[1] }

# numbers as the game writes them: 1234.5  1,234.5  12.3K
function Num($s) {
    $x = ($s -replace '[\s\u00a0,%]', '')
    if ($x -notmatch '^(-?[0-9.]+)([KMB]?)$') { return $null }
    $f = 1; if ($Matches[2] -eq 'K') { $f = 1e3 } elseif ($Matches[2] -eq 'M') { $f = 1e6 } elseif ($Matches[2] -eq 'B') { $f = 1e9 }
    $v = 0.0
    if ([double]::TryParse($Matches[1], [Globalization.NumberStyles]::Float, $inv, [ref]$v)) { return $v * $f }
    return $null
}
# if the game writes numbers in the European way (2.188,177), the line is turned into the English way first
function English($l) {
    if ($l -match '=-?\d{1,3}(\.\d{3})+,\d' -or ($l.Contains(',') -and $l -notmatch '=-?[\d,]*\.\d')) { return $l.Replace('.', '').Replace(',', '.') }
    return $l
}
function Show($v, $d = 1) { if ($null -eq $v) { return '-' }; return ([double]$v).ToString("N$d", $here) }

# ---------------------------------------------------------------- reading game.log: only what is new since the last time
$script:pos = [long]0
$script:lines = New-Object 'Collections.Generic.List[string]'
$script:known = @{}      # name of a country -> tag
function Chunks([long]$from, [scriptblock]$do) {
    # whole lines only: the game may be in the middle of writing the last one
    $fs = New-Object IO.FileStream($game, [IO.FileMode]::Open, [IO.FileAccess]::Read, ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
    try {
        $size = 16MB; $buf = New-Object byte[] $size; $at = $from
        while ($true) {
            [void]$fs.Seek($at, [IO.SeekOrigin]::Begin)
            $n = 0
            while ($n -lt $size) { $r = $fs.Read($buf, $n, $size - $n); if ($r -le 0) { break }; $n += $r }
            if ($n -eq 0) { break }
            $e = [Array]::LastIndexOf($buf, [byte]10, $n - 1)
            if ($e -lt 0) { break }
            & $do ([Text.Encoding]::UTF8.GetString($buf, 0, $e + 1))
            $at += $e + 1
            if ($n -lt $size) { break }
        }
        return $at
    } finally { $fs.Dispose() }
}
function ReadNew {
    if ((Get-Item -LiteralPath $game).Length -lt $script:pos) { $script:pos = [long]0; $script:lines.Clear() }   # the game was opened again
    $before = $script:known.Count
    [void](Chunks $script:pos { param($t) foreach ($m in [regex]::Matches($t, 'MDAEREC;G;[^;\n]*;(\w+);[^\n]*;name=([^\r\n]+)')) { $script:known[$m.Groups[2].Value.Trim()] = $m.Groups[1].Value } })
    if ($script:known.Count -ne $before) { $script:pos = [long]0; $script:lines.Clear() }
    $pat = 'MDAEREC;|AUTO ECONOMY '
    if ($script:known.Count) { $pat += '|: (?:' + ((@($script:known.Keys) | ForEach-Object { [regex]::Escape($_) }) -join '|') + '): ' }
    $rx = New-Object regex("^[^\r\n]*?(?:$pat)[^\r\n]*", [Text.RegularExpressions.RegexOptions]::Multiline)
    $script:pos = Chunks $script:pos { param($t) foreach ($m in $rx.Matches($t)) { $script:lines.Add($m.Value) } }
}

# ---------------------------------------------------------------- which line belongs to which game
function Sort-Games {
    $G = [ordered]@{}; $cur = @{}; $wait = @{}; $last = ''
    $add = { param($k, $l) if (-not $G.Contains($k)) { $G[$k] = New-Object 'Collections.Generic.List[string]' }; $G[$k].Add($l) }
    $nx = $null
    if ($script:known.Count) { $nx = New-Object regex(': (' + ((@($script:known.Keys) | Sort-Object Length -Descending | ForEach-Object { [regex]::Escape($_) }) -join '|') + '): ') }
    foreach ($l in $script:lines) {
        $i = $l.IndexOf('MDAEREC;')
        if ($i -ge 0) {
            $p = $l.Substring($i).Split(';')
            if ($p.Count -lt 7) { continue }
            if ($p[1] -eq 'C') { if ($last) { & $add $last $l }; continue }
            $n = Num $p[2]; if ($null -eq $n -or $n -lt 1) { continue }
            $tag = $p[3]; $k = $tag + '_' + [int]$n; $cur[$tag] = $k; $last = $k
            if ($wait.ContainsKey($tag)) { foreach ($w in $wait[$tag]) { & $add $k $w }; $wait.Remove($tag) }
            & $add $k $l; continue
        }
        $tag = ''
        if ($l -match 'AUTO ECONOMY (?:REPORT )?(\w+):') { $tag = $Matches[1] }
        elseif ($nx) { $m = $nx.Match($l); if ($m.Success) { $tag = $script:known[$m.Groups[1].Value] } }
        if (-not $tag) { continue }
        if ($cur.ContainsKey($tag)) { & $add $cur[$tag] $l }
        else { if (-not $wait.ContainsKey($tag)) { $wait[$tag] = New-Object 'Collections.Generic.List[string]' }; $wait[$tag].Add($l) }
    }
    return $G
}
# the lines of this sitting: continues the file of the same sitting if there is one, else a new file
function Save-Sitting($dir, $L) {
    $old = @(Get-ChildItem -LiteralPath $dir -Filter 'sitting_*.txt' | Sort-Object Name)
    foreach ($f in $old) {
        $o = [IO.File]::ReadAllLines($f.FullName); $n = [Math]::Min($o.Count, $L.Count); $same = $n -gt 0
        for ($i = 0; $i -lt $n; $i++) { if ($o[$i] -cne $L[$i]) { $same = $false; break } }
        if ($same) { if ($L.Count -gt $o.Count) { [IO.File]::WriteAllLines($f.FullName, $L, $utf) }; return $f.BaseName.Substring(8) }
    }
    $k = ($old.Count + 1).ToString('000'); [IO.File]::WriteAllLines((Join-Path $dir "sitting_$k.txt"), $L, $utf); return $k
}

# ---------------------------------------------------------------- tables and summary of one game
function Csv($file, $head, $rows) {
    $s = $here.TextInfo.ListSeparator; $b = New-Object Text.StringBuilder
    [void]$b.AppendLine(($head | ForEach-Object { '"' + $_ + '"' }) -join $s)
    foreach ($r in $rows) { [void]$b.AppendLine((@($r) | ForEach-Object { if ($null -eq $_) { '' } elseif ($_ -is [string]) { '"' + $_ + '"' } else { ([double]$_).ToString('0.###', $here) } }) -join $s) }
    [IO.File]::WriteAllText($file, $b.ToString(), $utf)
}
function Report($dir, $key) {
    $M = @{}; $W = New-Object Collections.ArrayList; $C = @{}; $A = New-Object 'Collections.Generic.List[string]'; $info = @{}; $count = @{}; $goals = New-Object Collections.ArrayList; $lastGoal = $null
    $tag = $key.Split('_')[0]; $sit = @(Get-ChildItem -LiteralPath $dir -Filter 'sitting_*.txt' | Sort-Object Name)
    foreach ($f in $sit) {
        foreach ($l in [IO.File]::ReadAllLines($f.FullName)) {
            $i = $l.IndexOf('MDAEREC;')
            if ($i -lt 0) {
                $j = $l.IndexOf(']: '); $x = $l; if ($j -ge 0) { $x = $l.Substring($j + 3) }
                if ($x.Contains('AUTO ECONOMY REPORT')) { continue }
                $A.Add($x)
                if ($x -match 'AUTO ECONOMY \w+: (.*)$') { $y = ($Matches[1] -replace '-?[0-9][0-9.,]*', '#'); $count[$y] = 1 + $count[$y] }
                continue
            }
            $p = $l.Substring($i).Split(';'); $kind = $p[1]; if ($kind -ne 'G') { $p = (English $l.Substring($i)).Split(';') }; $y = Num ($p[4] -replace '\D', ''); $mo = Num $p[5]
            if ($kind -eq 'G') { foreach ($q in $p[7..($p.Count - 1)]) { $e = $q.IndexOf('='); if ($e -gt 0) { $info[$q.Substring(0, $e)] = $q.Substring($e + 1).Trim() } }; continue }
            if ($null -eq $y -or $null -eq $mo) { continue }
            $v = @{}; foreach ($q in $p[7..($p.Count - 1)]) { $e = $q.IndexOf('='); if ($e -gt 0) { $v[$q.Substring(0, $e)] = Num $q.Substring($e + 1) } }
            if ($kind -eq 'W') {
                [void]$W.Add(@($f.BaseName.Substring(8), $y, $mo, (Num $p[6])) + @($orderW | ForEach-Object { $v[$_] }))
                if ($null -ne $v.mode -and $v.mode -ne $lastGoal) { [void]$goals.Add(@($y, $mo, $v.mode)); $lastGoal = $v.mode }
            }
            elseif ($kind -eq 'C') { $C["$([int]$y) $($p[3])"] = @($y, $p[3]) + @($orderC | ForEach-Object { $v[$_] }) }
            else { $t = [int]($y * 100 + $mo); if (-not $M.ContainsKey($t)) { $M[$t] = @{} }; foreach ($q in $v.Keys) { $M[$t][$q] = $v[$q] } }   # an older save loaded again: the newest numbers count
        }
    }
    $T_ = @($M.Keys | Sort-Object)
    Csv (Join-Path $dir 'economy.csv') (@((T 'Year' 'Ano'), (T 'Month' 'Mês')) + @($order | ForEach-Object { Title $_ })) @($T_ | ForEach-Object { $x = $M[$_]; , (@([Math]::Floor($_ / 100), ($_ % 100)) + @($order | ForEach-Object { $x[$_] })) })
    Csv (Join-Path $dir 'weeks.csv') (@((T 'Sitting' 'Sessão'), (T 'Year' 'Ano'), (T 'Month' 'Mês'), (T 'Week of the mod' 'Semana do mod')) + @($orderW | ForEach-Object { Title $_ })) $W
    Csv (Join-Path $dir 'world.csv') (@((T 'Year' 'Ano'), (T 'Country' 'País')) + @($orderC | ForEach-Object { Title $_ })) @($C.Values | Sort-Object { $_[0] }, { - [double]$_[2] }, { $_[1] })
    [IO.File]::WriteAllLines((Join-Path $dir 'actions.txt'), $A, $utf)

    $goal = @((T 'balanced' 'equilíbrio'), (T 'fastest growth' 'crescimento'), (T 'army' 'exército')); $S = New-Object 'Collections.Generic.List[string]'
    $S.Add("$($info.name) ($tag)"); $S.Add((T 'Auto Economy' 'Economia Automática') + " $($info.version), " + (T 'game number' 'partida número') + " $($key.Split('_')[1])")
    if ($T_.Count) {
        $a0 = $M[$T_[0]]; $z = $M[$T_[-1]]; $g0 = $a0.gdp
        $S.Add((T 'Recorded' 'Gravado') + ": $([Math]::Floor($T_[0]/100))-$(($T_[0]%100).ToString('00')) -> $([Math]::Floor($T_[-1]/100))-$(($T_[-1]%100).ToString('00')), " + (T 'months' 'meses') + ": $($T_.Count), " + (T 'sittings' 'sessões') + ": $($sit.Count)"); $S.Add('')
        if ($g0 -gt 0) { $S.Add((T 'GDP' 'PIB') + ": $(Show $g0) -> $(Show $z.gdp) " + (T 'billions' 'bilhões') + ", $(Show ($z.gdp/$g0) 2)x") }
        $S.Add(''); $S.Add((T 'YEAR BY YEAR' 'ANO A ANO'))
        $f = '{0,-8}{1,12}{2,8}{3,10}{4,9}{5,9}{6,8}{7,7}{8,7}{9,7}{10,7}'
        $S.Add(($f -f (T 'Year' 'Ano'), (T 'GDP' 'PIB'), 'x', (T 'per head' 'p/pessoa'), (T 'debt %' 'dívida %'), (T 'infl. %' 'infl. %'), (T 'int. %' 'juros %'), (T 'civil' 'civis'), (T 'milit.' 'milit.'), (T 'stab.' 'estab.'), (T 'rank' 'lugar')))
        $seen = @{}
        foreach ($t in $T_) {
            $yy = [int][Math]::Floor($t / 100); if ($seen[$yy] -and $t -ne $T_[-1]) { continue }; $seen[$yy] = 1; $x = $M[$t]; if (-not ($x.gdp -gt 0)) { continue }
            $rank = '-'; $all = @($C.Values | Where-Object { $_[0] -eq $yy }); if ($all.Count) { $mine = @($all | Where-Object { $_[1] -eq $tag }); if ($mine.Count) { $rank = (1 + @($all | Where-Object { $_[2] -gt $mine[0][2] }).Count).ToString() } }
            $r = '-'; if ($g0 -gt 0) { $r = Show ($x.gdp / $g0) 2 }
            $lab = "$yy"; if ($t % 100 -ne 1) { $lab = "$yy-$(($t%100).ToString('00'))" }
            $S.Add(($f -f $lab, (Show $x.gdp 0), $r, (Show $x.pc), (Show (100 * $x.debt / $x.gdp) 0), (Show (100 * $x.infl)), (Show $x.int), (Show $x.civn 0), (Show $x.miln 0), (Show (100 * $x.stab) 0), $rank))
        }
        $S.Add(''); $S.Add((T 'GOAL' 'OBJETIVO')); foreach ($g in $goals) { $n = [int]$g[2]; $S.Add("  $($g[0])-$(([int]$g[1]).ToString('00')): " + $(if ($n -ge 0 -and $n -lt 3) { $goal[$n] } else { $n })) }
        $S.Add(''); $S.Add((T 'PROBLEMS (months)' 'PROBLEMAS (meses)'))
        $bits = @(@(1, (T 'at war' 'em guerra')), @(8, (T 'on the way to a financial collapse' 'a caminho do colapso financeiro')), @(16, (T 'bankrupt' 'falência')), @(64, (T 'protests' 'protestos')), @(128, (T 'revolt' 'revolta')), @(256, (T 'civil war' 'guerra civil')))
        foreach ($b in $bits) { $n = @($T_ | Where-Object { ([int]$M[$_].state -band $b[0]) -ne 0 }).Count; $S.Add("  $($b[1]): $n") }
        $S.Add("  $(T 'no fuel' 'sem combustível'): " + @($T_ | Where-Object { $null -ne $M[$_].fuel -and $M[$_].fuel -lt 0.01 }).Count)
        $S.Add("  $(T 'energy short' 'faltando energia'): " + @($T_ | Where-Object { $M[$_].ebal -lt 0 }).Count)
    }
    $S.Add(''); $S.Add((T 'WHAT THE MOD DID MOST' 'O QUE O MOD MAIS FEZ')); foreach ($c in @($count.GetEnumerator() | Sort-Object @{ Expression = 'Value'; Descending = $true }, @{ Expression = 'Key'; Descending = $false } | Select-Object -First 20)) { $S.Add(('{0,6}x {1}' -f $c.Value, $c.Key)) }
    $e = 0; foreach ($f in @(Get-ChildItem -LiteralPath $dir -Filter 'errors_*.txt')) { $e += [IO.File]::ReadAllLines($f.FullName).Count }
    $S.Add(''); $S.Add((T 'Error messages of the game about this mod' 'Mensagens de erro do jogo sobre este mod') + ": $e")
    [IO.File]::WriteAllLines((Join-Path $dir 'summary.txt'), $S, $utf)
    return $S
}

# ---------------------------------------------------------------- one round
function Save-All {
    ReadNew; $G = Sort-Games; $out = @()
    $bad = @()
    if (Test-Path -LiteralPath $errs) {
        $fs = New-Object IO.FileStream($errs, [IO.FileMode]::Open, [IO.FileAccess]::Read, ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete)); $sr = New-Object IO.StreamReader($fs, [Text.Encoding]::UTF8)
        try { $t = $sr.ReadToEnd() } finally { $sr.Dispose() }
        $u = [Environment]::UserName; $bad = @([regex]::Matches($t, '(?im)^[^\r\n]*(?:MDAE|MD_Auto_Economy)[^\r\n]*') | ForEach-Object { $x = $_.Value; if ($u) { $x = [regex]::Replace($x, '(?i)([\\/])' + [regex]::Escape($u) + '(?=[\\/])', '$1USER') }; $x })
    }
    foreach ($k in $G.Keys) {
        $dir = Join-Path $OutDir $k; [void][IO.Directory]::CreateDirectory($dir); $n = Save-Sitting $dir $G[$k]
        if ($bad.Count) { [IO.File]::WriteAllLines((Join-Path $dir "errors_$n.txt"), [string[]]$bad, $utf) }
        $s = Report $dir $k; $z = Join-Path $dir 'SEND_THIS.zip'
        Compress-Archive -LiteralPath @(Get-ChildItem -LiteralPath $dir -File | Where-Object { $_.Extension -ne '.zip' } | ForEach-Object { $_.FullName }) -DestinationPath $z -Force
        $out += , @($dir, $s)
    }
    return , $out
}
function Running { if ($Once) { return $false }; return [bool](Get-Process -Name 'hoi4' -ErrorAction SilentlyContinue) }
try { (Get-Process -Id $PID).PriorityClass = 'BelowNormal' } catch { }   # the game goes first
Write-Host (T 'Auto Economy: saving the record of your games...' 'Economia Automática: salvando o registro das suas partidas...')
while ($true) {
    $run = Running; $o = @(); $fail = ''
    try { $o = Save-All } catch { $fail = $_.Exception.Message }
    if ($fail) { Write-Host ((T 'This time it did not work: ' 'Desta vez não deu certo: ') + $fail) -ForegroundColor Yellow }
    elseif (-not $o.Count) { Write-Host (T 'No lines of Auto Economy in game.log yet. The first ones come after one week in the game.' 'Ainda não há linhas da Economia Automática no game.log. As primeiras aparecem depois de uma semana no jogo.') }
    else { foreach ($x in $o) { Write-Host ''; $x[1] | Select-Object -First 5 | ForEach-Object { Write-Host "  $_" }; Write-Host ((T '  Saved in: ' '  Salvo em: ') + $x[0]) -ForegroundColor Green } }
    if (-not $run) { break }
    Write-Host ((T 'The game is running. Leave this window open: it saves again every {0} minutes and once more when you close the game.' 'O jogo está aberto. Deixe esta janela aberta: ela salva de novo a cada {0} minutos e mais uma vez quando você fechar o jogo.') -f $Minutes) -ForegroundColor Cyan
    for ($i = 0; $i -lt $Minutes * 12; $i++) { Start-Sleep -Seconds 5; if (-not (Running)) { Start-Sleep -Seconds 3; break } }
}
# the whole log as well, packed, for questions that come up later
try {
    $d = Join-Path $OutDir 'whole_logs'; [void][IO.Directory]::CreateDirectory($d); $z = Join-Path $d ('log_' + (Get-Item -LiteralPath $game).LastWriteTime.ToString('yyyy-MM-dd_HHmm') + '.zip')
    if ($script:lines.Count -and -not (Test-Path -LiteralPath $z)) { Compress-Archive -LiteralPath @(@($game, $errs) | Where-Object { Test-Path -LiteralPath $_ }) -DestinationPath $z }
} catch { Write-Host ((T 'The whole log could not be packed: ' 'Não consegui compactar o log inteiro: ') + $_.Exception.Message) -ForegroundColor Yellow }
if ($fail) { exit 1 }
Write-Host ''; Write-Host (T 'Done. To get help, send the file SEND_THIS.zip of that game.' 'Pronto. Para pedir ajuda, mande o arquivo SEND_THIS.zip dessa partida.')
exit 0
