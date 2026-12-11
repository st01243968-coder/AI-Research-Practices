# Sprint 4 — відтворюваний код експерименту

Реалізація `../sprint-03/Experimental_Protocol_v1.md`: MLP з практичного ноутбука (кола трьох кольорів, Colab) і варіації умов E01–E11, експеримент RQ3 (T).

## Структура

```text
data/circles_96x96.zip   # 300 PNG 96×96 (3 класи × 100), SHA-256 у data/SHA256SUMS
configs/                 # main.json (E01–E11, 30 seed, Design A/B), pilot_config.json, rq3.json
src/                     # data.py, models.py, run_experiments.py, rq3_toy.py, manifest.py
tests/                   # pytest: дані, поділ, шум, параметри, seed, метрики
results/                 # pilot_results.csv, pilot_repeat.csv, pilot_rq3.csv, environment.json, manifest.json
requirements.txt
Implementation_Report_v1.md
```

## Відтворення

```bash
pip install -r requirements.txt
cd 01-research-practice/sprint-04
python -m pytest -q tests                                    # 14 тестів
python -m src.run_experiments --config configs/pilot_config.json --out results/pilot_results.csv --pilot
python -m src.run_experiments --config configs/main.json --out results/measurements_main.csv   # Sprint 5
python -m src.rq3_toy --config configs/rq3.json --out results/measurements_rq3.csv              # Sprint 5
python -m src.manifest                                       # SHA-256 усіх файлів
```

Числа відтворюються бітово лише в тому самому середовищі (див. `results/environment.json`): при зміні версії TensorFlow/Keras чи процесора значення можуть відрізнятися.

## Дані

Набір — кола на білому тлі, розданий студентам на практичному занятті. Персональних даних немає; ліцензію автор набору не визначив.
