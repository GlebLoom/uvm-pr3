#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
export PYTHONPATH="$root${PYTHONPATH:+:$PYTHONPATH}"

case "${1:-}" in
    asm) shift; exec python3 -m src.assembler "$@" ;;
    vm) shift; exec python3 -m src.vm "$@" ;;
    test) shift; exec python3 -m unittest discover -s "$root/tests" "$@" ;;
    *) echo "Запуск: ./run.sh asm|vm|test" >&2; exit 2 ;;
esac
