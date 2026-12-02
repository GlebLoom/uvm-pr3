#!/bin/sh
set -eu
cd -- "$(dirname -- "$0")"

case "${1:-}" in
    asm) shift; exec python3 -m src.assembler "$@" ;;
    test) shift; exec python3 -m unittest discover -s tests "$@" ;;
    *) echo "Запуск: ./run.sh asm|test" >&2; exit 2 ;;
esac
