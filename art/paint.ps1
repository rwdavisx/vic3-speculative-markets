# paint icon slots or event pictures with Codex, in parallel: ./paint.ps1 <name> [<name> ...]   (PowerShell twin of paint.sh)
param([Parameter(Mandatory)][string[]]$Names, [string]$Model)
Set-Location $PSScriptRoot
$refs = @{ excess = 'refs/alert_expensive_goods.png refs/alert_market_over_capacity.png raw/crash_risk.png'
           rival = 'refs/investment_banks.png refs/rivalry.png raw/name_companies.png'
           name = 'raw/name_price.png raw/name_harbour.png raw/name_companies.png'
           so = 'refs/investment_charter.png refs/gdp.png refs/basic_construction.png refs/trade.png'
           picture ='refs/event_trade.png refs/investment_banks.png'
           backdrop = 'refs/event_trade.png raw/picture_charter_1.png raw/picture_charter_3.png'
           hall = 'refs/event_trade.png raw/backdrop_1.png raw/backdrop_8.png'
           credit = 'raw/concept_leverage.png raw/concept_outstanding_credit.png raw/mod_loose.png'
           lever = 'raw/lever_restrain.png raw/lever_encourage.png raw/lever_issue.png'
           charter = 'refs/inv_banking.png refs/inv_stock_exchanges.png'
           hallicon = 'refs/inv_banking.png refs/inv_stock_exchanges.png raw/ending_3.png'
           house = 'refs/company_hbc.png refs/company_krupp.png refs/company_eic.png refs/company_sumitomo.png'
           rate = 'refs/budget_set_very_low.png refs/budget_set_medium.png refs/budget_set_very_high.png raw/rate_normal.png' }
$jobs = foreach ($n in $Names) {
    if (Test-Path "raw/$n.png") { "skip $n"; continue }
    $desc = py -3 -c "import sys; sys.path.insert(0, '../tools'); import icons; print(icons.PICTURES.get('$n') or icons.BACKDROPS.get('$n') or icons.SLOTS['$n'][2])"
    if ($n -like 'house_*') {
        $ask = "Read style.md for its palette and painterly rendering only. Using your image generation tool, create ONE emblem for a 19th century stock exchange in the style of the attached Victoria 3 historical company icons: a flat, front-facing heraldic badge, seal or enamel sign with a crisp silhouette and a painted, slightly worn texture: $desc. No text, letters or numbers. Transparent background around the emblem. Save the final PNG as raw/$n.png in this directory. Do not create any other files. Reply with only the saved path."
    } elseif ($n -like 'picture_*') {
        $ask = "Read style.md for its palette and painterly rendering only. Using your image generation tool, create ONE Victoria 3 style event illustration: a full opaque painted scene, not an icon, no transparency, near-square (about 1240 by 1200), with the main subject in the left two thirds because the right edge fades out in game: $desc. No text, letters or numbers. Save the final PNG as raw/$n.png in this directory. Do not create any other files. Reply with only the saved path."
    } elseif ($n -like 'backdrop_*' -or $n -like 'hall_*') {
        $ask = "Read style.md for its palette and painterly rendering only. Using your image generation tool, create ONE Victoria 3 style event illustration matching the attached paintings: a full opaque painted scene, not an icon, no transparency, landscape 3:2 (about 1536 by 1024). The building is the subject, centred and seen whole from its square or street, with open sky across the top third (a round emblem is laid over the top centre in game) and people at its foot: $desc. No text, letters, numbers, signs, flags or national emblems anywhere. Save the final PNG as raw/$n.png in this directory. Do not create any other files. Reply with only the saved path."
    } else {
        $ask = "Read style.md. Using your image generation tool, create ONE icon in exactly that style, matching the attached Victoria 3 icons in rendering, lighting and palette: $desc. Transparent background. Save the final PNG as raw/$n.png in this directory. Do not create any other files. Reply with only the saved path."
    }
    $r = $refs[$n.Split('_')[0]].Split(' ') | Where-Object { Test-Path $_ }  # a family's first icon, once painted, guides the rest
    Start-Job -Name $n -ScriptBlock {
        param($dir, $n, $ask, $r, $Model)
        Set-Location $dir
        $m = if ($Model) { @('-m', $Model) } else { @() }
        $null | codex exec @m --skip-git-repo-check -s workspace-write -C . $ask -i @r *> "log_$n.txt"
        if (Test-Path "raw/$n.png") { "done $n" } else { "FAILED $n" }
    } -ArgumentList $PSScriptRoot, $n, $ask, $r, $Model
}
$jobs | Where-Object { $_ -is [string] }
$jobs | Where-Object { $_ -isnot [string] } | Wait-Job -Timeout 1800 | Receive-Job
