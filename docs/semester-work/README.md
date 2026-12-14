# Семестровая работа OPLA Security Lab

Тема: **«Применение eBPF/XDP для обнаружения и предотвращения сетевых атак»**.  
Автор: **Шалашов Захар Константинович**.

Комплект предназначен для подготовки семестровой работы, а не для заявления
полной эксплуатационной готовности стенда. Материалы основаны на текущем коде,
локальных тестах и сохранённых receipts. Внешние и live-результаты помечены
отдельно.

## Содержание

1. [Введение](introduction.md)
2. [Теоретические основы](theoretical-background.md)
3. [Сравнительный анализ](comparative-analysis.md)
4. [Архитектура](architecture.md)
5. [Программная реализация](implementation.md)
6. [Методика эксперимента](methodology.md)
7. [Фактические результаты](results.md)
8. [Ограничения](limitations.md)
9. [Руководство пользователя](user-guide.md)
10. [Лабораторная работа и ФОС](educational-application.md)
11. [Выводы](conclusion.md)
12. [Источники](references.md)
13. [Индекс доказательств](evidence-index.md)

Рабочий notebook для исследования выданных evidence: [opla-semester-analysis.ipynb](opla-semester-analysis.ipynb).
Он строит сводки и инфографику из исходных JSON/CSV, проверяет SHA-256 и не
выполняет live-операций.

Иллюстрации и редактируемые схемы находятся в [figures](figures/). Существующие
подробные документы проекта перечислены в [учебном входе](../LAB_ASSIGNMENT.md)
и [матрице приёмки](../MODULE_ACCEPTANCE_MATRIX.md).

## Быстрый маршрут

```bash
make check
make acceptance PROFILE=component
python3 tools/check-documentation.py
make thesis-export
make semester-export
```

Последние две команды являются локальными экспортами и не выполняют live-действия.
Секреты, токены, private keys и внешняя почта в комплект не включаются.

