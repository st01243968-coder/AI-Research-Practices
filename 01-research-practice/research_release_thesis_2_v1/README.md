# Research Release v1.0 — README

**Версія:** 1.0 · **Статус:** комплект готовий до передачі науковому керівнику.

**Тема:** How Much Does the Network Hurt Speech Recognition in IP Telephony? A Pre-Specified Simulation of Codecs and Packet Loss with Two Digit Recognizers  
**Автори:** Мельник Д. С., Швец В. А. (Державний університет інформаційно-комунікаційних технологій, Київ)

## Склад комплекту

| Файл | Призначення |
|---|---|
| `Short_Manuscript_v1.docx` | короткий рукопис (англійською) |
| `Conference_Abstract_v1.md` | тези |
| `Review_Request_v1.md` | звернення до керівника та таблиця опрацювання зауважень |
| `LICENSE` | права використання |
| `README.md` | цей опис |

## Research Package (поза цією текою)

| Артефакт | Розташування |
|---|---|
| Проблема, пропозиція, огляд літератури | `Sprint_01/`, `Sprint_02/` (`Literature_Review_Matrix_Thesis_2.md`, `references_Thesis_2.bib`) |
| Протокол (до основного запуску) | `Sprint_03/Protocol_Thesis_2.md`, `Sprint_03/Experimental_Protocol_Thesis_2_v1.md` |
| Код, тести | `Sprint_04/code_thesis_2/src/`, `Sprint_04/code_thesis_2/tests/` |
| Вимірювання, таблиці, графіки, вердикти | `Sprint_05/code_thesis_2/results/` |
| Аудит відтворюваності | `Sprint_06/Reproducibility_Report_Thesis_2_v1.md`, `Sprint_06/code_thesis_2/results/` |
| Англомовні графіки, реєстр артефактів | `Sprint_07/research_release_thesis_2_v1/figures/`, `Sprint_07/research_release_thesis_2_v1/artifact_manifest.csv` |

## Порядок відтворення
Див. `Sprint_04/code_thesis_2/README.md` і `Sprint_05/code_thesis_2/README.md`. Середовище — `Sprint_05/code_thesis_2/results/environment.json`. Повний запуск (кодеки, 21 умова, 60 навчань, R2) триває близько 1,5–2 год на 2 ядрах CPU.  
**Межі відтворення.** Перевірено у тому самому середовищі: ознаки для вибірки записів, виходи R2, два повторних навчання R1, таблиці. Інші середовища не перевірялись.

## Умови доступу, права
- **Дані:** FSDD (коміт 26eb9aa, CC BY-SA 4.0) не включено; персональних даних, крім голосів набору, немає.
- **Ліцензії:** текст — CC BY 4.0, код — MIT (файл `LICENSE`); покадрові результати слід поширювати на умовах CC BY-SA 4.0.
- **Бібліографія:** `Sprint_02/references_Thesis_2.bib`.

## Чого комплект не містить
Реальних дзвінків, безперервного мовлення, української мови.
