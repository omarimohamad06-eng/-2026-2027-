#!/bin/bash
# Version « impression » : toutes les lettres converties en tracés vectoriels (aucune police dans le PDF),
# pour éviter les « ? » sur les imprimantes/photocopieuses. Usage : bash build/print_version.sh (depuis u3_ch3/)
set -e
gs -q -dNOPAUSE -dBATCH -dSAFER -sDEVICE=pdfwrite -dNoOutputFonts -dCompatibilityLevel=1.4 \
   -dPDFSETTINGS=/printer -dAutoRotatePages=/None \
   -sOutputFile=2BAC_SVT_U3_Chapitre_3_Documents_IMPRESSION.pdf 2BAC_SVT_U3_Chapitre_3_Documents.pdf
pdffonts 2BAC_SVT_U3_Chapitre_3_Documents_IMPRESSION.pdf | tail -n +3 | wc -l | xargs echo "polices restantes :"
