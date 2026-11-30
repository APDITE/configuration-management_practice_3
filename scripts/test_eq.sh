#!/bin/sh
# Демонстрация этапа 4: операция "==" и сохранение результатов в память.

cd "$(dirname "$0")/.." || exit 1
mkdir -p out
./run.sh asm -i programs/eq_demo.yaml -o out/eq_demo.bin || exit 1
./run.sh vm -i out/eq_demo.bin -o out/eq_demo.xml -r 600:604 || exit 1
cat out/eq_demo.xml
