# Ajusta o index.html do Streamlit no .venv para pt-BR (evita o Chrome pedir tradução).
# Rode de novo se reinstalar o Streamlit no venv.
$index = Join-Path $PSScriptRoot ".." ".venv" "Lib" "site-packages" "streamlit" "static" "index.html"
if (-not (Test-Path $index)) {
    Write-Error "index.html não encontrado. Ative o venv e instale o requirements.txt."
    exit 1
}
$texto = Get-Content -Raw -Encoding UTF8 $index
$texto = $texto -replace '<html lang="en">', '<html lang="pt-BR" translate="no">'
if ($texto -notmatch 'name="google" content="notranslate"') {
    $texto = $texto -replace '(<meta charset="UTF-8" />)', "`$1`n    <meta name=`"google`" content=`"notranslate`" />`n    <meta http-equiv=`"content-language`" content=`"pt-BR`" />"
}
Set-Content -Path $index -Value $texto -Encoding UTF8 -NoNewline
Write-Host "Idioma pt-BR aplicado em $index"