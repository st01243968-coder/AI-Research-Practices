# Research Release v1.0 — README

**Версія:** 1.0 · **Статус:** комплект готовий до передачі науковому керівнику.

**Тема:** Teaching Image Pattern Recognition with a Simple Neural Network in Google Colab and Interactive Visualization Platforms: How Reliable Are Conclusions Drawn from a Single Run?  
**Автори:** Мельник Д. С., Швец В. А. (Державний університет інформаційно-комунікаційних технологій, Київ)

## Склад комплекту

| Файл | Призначення |
|---|---|
| `Short_Manuscript_v1.docx` | короткий рукопис (англійською) |
| `Conference_Abstract_v1.md` | тези |
| `Review_Request_v1.md` | звернення до керівника та таблиця опрацювання зауважень |
| `LICENSE` | права використання |
| `README.md` | цей опис |

## Research Package (поза цією текою, у `01-research-practice/`)

| Артефакт | Розташування |
|---|---|
| Проблема, пропозиція, огляд літератури | `sprint-01/`, `sprint-02/` (`Literature_Review_Matrix_Thesis_1.md`, `references_Thesis_1.bib`) |
| Експериментальний протокол | `sprint-03/Experimental_Protocol_Thesis_1_v1.md` |
| Код, конфігурації, дані, тести, `requirements.txt` | `sprint-04/code_thesis_1/` (`src/`, `configs/`, `data/circles_96x96.zip`, `tests/`) |
| Вимірювання, підсумкові таблиці, графіки, вердикти | `sprint-05/code_thesis_1/results/`, `sprint-05/Experimental_Results_v1.md` |
| Аудит відтворюваності | `sprint-06/Reproducibility_Report_Thesis_1_v1.md`, `sprint-06/code_thesis_1/results/audit_report*.json`, `sprint-06/code_thesis_1/src/audit.py` |
| Results and Discussion | `sprint-06/Results_and_Discussion_Thesis_1_v1.md` |
| Англомовні графіки рукопису | `sprint-07/research_release_thesis_1_v1/figures/` |
| Реєстр артефактів із SHA-256 | `sprint-07/research_release_thesis_1_v1/artifact_manifest.csv` |

## Порядок відтворення

```bash
cd 01-research-practice/sprint-04/code_thesis_1/
pip install -r requirements.txt
python -m pytest -q tests                      # 14 тестів
python -m src.run_experiments --config configs/main.json --out ../sprint-05/results/measurements_main.csv
python -m src.rq3_toy --config configs/rq3.json --out ../sprint-05/results/measurements_rq3.csv
cd ../sprint-05/code_thesis_1/
python -m src.run_analysis --main results/measurements_main.csv --rq3 results/measurements_rq3.csv --out results --lang uk
python -m src.curves --out results
cd ../sprint-06/code_thesis_1/
PYTHONPATH=. python -m src.audit --out <тека> --tmp <тека для тимчасових графіків>
```

Повний запуск експериментів триває ≈ 1,3 год на 2 ядрах CPU. Середовище: Python 3.13.18, TensorFlow-CPU 2.22.0, Keras 3.16.0 (`sprint-05/code_thesis_1/results/environment.json`).  
**Межі відтворення.** Аудит у тому самому середовищі: усі таблиці, вердикти, 4 графіки й 19 із 840 перенавчених запусків збіглися з допуском 10⁻⁹ (макс. відхилення 2,2·10⁻¹⁶; побітова ідентичність не підтверджена, тому формулювання «бітово» в `sprint-05/README.md` слід читати як «з точністю до ≈ 10⁻¹⁵»). Відтворення в Google Colab та в інших середовищах не перевірялось.

## Умови доступу, права

- **Дані:** `circles_96x96.zip` (300 зображень, 515 395 байт, SHA-256 `5d465e2fcf7814b4e45b0252a1b5fb38933ea963deef82da1504f143a9acd167`) розміщено в репозиторії. Персональних даних немає. Ліцензію набору автор має визначити .
- **Матеріали третіх сторін:** тексти джерел не включено; зроблено лише бібліографічні посилання. Результати занять (відповіді студентів, зображення зі звіту практики) до комплекту не включено.
- **Ліцензії:** текст і дані — CC BY 4.0, код — MIT (файл `LICENSE`).
- **Бібліографія:** `sprint-02/references_Thesis_1.bib` (для імпорту в Mendeley); джерела S1–S8 звірено за первинними сторінками.

## Чого комплект не містить

Даних про навчальні результати студентів (тестів, оцінок, анкет): ефективність навчання й роль інтерактивних платформ не оцінювались.
