#!/bin/sh
# Recuperação de um PNG com o cabeçalho (magic bytes) apagado
file blank
hexdump -C -n 32 blank
printf '\x89\x50\x4e\x47' | dd of=blank bs=1 seek=0 count=4 conv=notrunc
