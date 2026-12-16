#!/bin/sh
# Extrai a duração de cada frame de um WebP animado
webpinfo -summary cow | grep -i "Duration" | awk '{print $2}' > tempos.txt
