# Sprint 4 — реалізація (теза 2)

Модулі в `src/`: `channel.py` (кодеки, втрати, маскування), `features.py` (MFCC), `sphinx_asr.py` (R2), `build_features.py` (ознаки для 21 умов), `rerun_r2.py` (R2 без залежності від порядку), `train_eval.py` (R1, LOSO, T0/T1). Тести — `tests/test_pipeline.py`.

Дані: FSDD коміт 26eb9aa (https://github.com/Jakobovski/free-spoken-digit-dataset), покласти в `data/fsdd/`; не включено.

```bash
pip install -r requirements.txt   # потрібен також ffmpeg
export PYTHONPATH=src
python src/build_features.py        # ознаки R1 (його вихід R2 замінюється наступним кроком)
python src/rerun_r2.py              # R2 зі скиданням стану декодера
python src/train_eval.py            # 60 навчань MLP
python -m pytest tests -q           # потребує results/raw з попередніх кроків
```
