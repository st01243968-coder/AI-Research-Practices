# Sprint 5 — основні вимірювання та аналіз

Результати виконання `../sprint-03/Experimental_Protocol_v1.md` кодом `../sprint-04/`. Звіт: [`Experimental_Results_v1.md`](Experimental_Results_v1.md).

```text
results/measurements_main.csv   # 660 запусків E01–E11 (Design A/B × 30 seed)
results/measurements_rq3.csv    # 180 запусків T (RQ3)
results/*.csv, verdicts.json    # підсумкові таблиці та вердикти за критеріями протоколу
results/figures/                # графіки (укр. підписи)
src/                            # analysis.py, run_analysis.py, figures.py, curves.py, manifest.py
tests/test_analysis.py          # перевірка аналізу на синтетичних таблицях
```

## Відтворення

```bash
cd 01-research-practice/sprint-04
python -m src.run_experiments --config configs/main.json --out ../sprint-05/code_thesis_1/results/measurements_main.csv
python -m src.rq3_toy --config configs/rq3.json --out ../sprint-05/code_thesis_1/results/measurements_rq3.csv
cd ../sprint-05/code_thesis_1
python -m src.run_analysis --main results/measurements_main.csv --rq3 results/measurements_rq3.csv --out results --lang uk
python -m src.curves --out results
python -m pytest -q tests && python -m src.manifest
```

Повний запуск займає ≈ 1,3 год на 2 ядрах CPU. Числа бітово відтворюються лише в середовищі з `results/environment.json`.
