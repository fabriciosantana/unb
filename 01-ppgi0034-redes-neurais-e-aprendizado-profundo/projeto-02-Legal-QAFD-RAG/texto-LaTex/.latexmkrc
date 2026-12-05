# Execute latexmk a partir deste diretório para carregar esta configuração.
$pdf_mode = 1;
$out_dir = 'out';
$aux_dir = 'aux';

# Separa os auxiliares também com pdfLaTeX do TeX Live.
$emulate_aux = 1;
$pdflatex = 'pdflatex -interaction=nonstopmode -halt-on-error -file-line-error %O %S';

1;
