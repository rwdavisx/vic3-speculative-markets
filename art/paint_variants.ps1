# paint several candidate icons for one slot, in parallel, to raw/variants/<slot>_<n>.png: ./paint_variants.ps1 <slot> -Model <m>
# the descriptions are below; the chosen one is copied over raw/<slot>.png by hand
param([Parameter(Mandatory)][string]$Slot, [string]$Model = 'gpt-6.1-sol')
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force raw/variants | Out-Null
$descs = @(
    'a wooden construction crane hoisting a bulging canvas money sack stamped with a gold coin, a small stack of bricks at its foot; bold simple shapes that read clearly at 48 pixels',
    'three heavy interlocking iron chain links, the middle link polished gold, lying across a folded banknote; bold simple shapes that read clearly at 48 pixels',
    'a small stone bank building with columns, telegraph wires running from its roof to two wooden telegraph poles on either side; bold simple shapes that read clearly at 48 pixels',
    'a bundle of bond certificates tied with a red ribbon, a brass bricklayer''s trowel laid across the bundle; bold simple shapes that read clearly at 48 pixels',
    'a short section of railway track on wooden sleepers with a neat stack of gold coins resting on the rail; bold simple shapes that read clearly at 48 pixels'
)
$refs = 'raw/concept_leverage.png raw/concept_outstanding_credit.png raw/mod_loose.png'.Split(' ')
$jobs = for ($i = 0; $i -lt $descs.Count; $i++) {
    $out = "raw/variants/$($Slot)_$($i + 1).png"
    $ask = "Read style.md. Using your image generation tool, create ONE icon in exactly that style, matching the attached Victoria 3 icons in rendering, lighting and palette: $($descs[$i]). Transparent background. Save the final PNG as $out in this directory. Do not create any other files. Reply with only the saved path."
    Start-Job -ScriptBlock {
        param($dir, $out, $ask, $r, $Model)
        Set-Location $dir
        $null | codex exec -m $Model --skip-git-repo-check -s workspace-write -C . $ask -i @r *> "$out.log"
        if (Test-Path $out) { "done $out" } else { "FAILED $out" }
    } -ArgumentList $PSScriptRoot, $out, $ask, $refs, $Model
}
$jobs | Wait-Job -Timeout 1800 | Receive-Job
