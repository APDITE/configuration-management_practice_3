#!/bin/sh
# Демонстрация этапа 5: вектор длины 10 сравнивается с числом 90 (==).
# Для каждого примера выводится состояние памяти до сравнения (вектор
# записан, новый вектор пуст) и после него, затем XML-дампы исходного
# и нового векторов.
# Использование: ./scripts/test_task.sh [номер примера: 1, 2 или 3]

cd "$(dirname "$0")/.." || exit 1
mkdir -p out

values() {
    grep -o '>[0-9]*<' "$1" | tr -d '<>' | tr '\n' ' ' | sed 's/ $//'
}

dump() {
    ./run.sh asm -i "$1" -o "out/$2.bin" > /dev/null || exit 1
    ./run.sh vm -i "out/$2.bin" -o "out/$2.xml" -r "$3" > /dev/null || exit 1
    values "out/$2.xml"
}

for n in ${1:-1 2 3}; do
    program="programs/task_eq_vector_$n.yaml"
    source="out/task_${n}_source.yaml"
    sed '/^# Поэлементное сравнение/,$d' "$program" > "$source"
    echo "== Example $n ($program)"
    echo "Before comparison:"
    echo "  Source vector (1000..1009): $(dump "$source" "task_${n}_b1" 1000:1010)"
    echo "  New vector    (1020..1029): $(dump "$source" "task_${n}_b2" 1020:1030)"
    echo "After comparison with 90:"
    echo "  Source vector (1000..1009): $(dump "$program" "task_${n}_vector" 1000:1010)"
    echo "  New vector    (1020..1029): $(dump "$program" "task_${n}_result" 1020:1030)"
    echo
    echo "XML dump of the source vector (out/task_${n}_vector.xml):"
    cat "out/task_${n}_vector.xml"
    echo
    echo "XML dump of the new vector (out/task_${n}_result.xml):"
    cat "out/task_${n}_result.xml"
    echo
done
