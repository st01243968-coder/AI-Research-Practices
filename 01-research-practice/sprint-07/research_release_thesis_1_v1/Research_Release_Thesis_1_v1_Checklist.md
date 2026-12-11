# Research Release v1.0 — Checklist and Review Gate

**Project / researcher:** Надійність висновків студентів з одиничних запусків у навчальному Colab-ноутбуці / Мельник Д. С. (керівник: Швец В. А.)  
**GitHub fork and immutable commit:** https://github.com/st01243968-coder/AI-Research-Practices, гілка `sprint7` (останній commit гілки)  
**Package version:** 1.0  
**Review status:** опубліковано на Zenodo

Позначки: `[x]` перевірено й виконано; `[ ]` виконується після передачі комплекту керівнику.

## A. Scientific consistency

- [x] Research Problem, RQ, H1 and Conclusions agree. (Рукопис, Results and Discussion і Protocol використовують ті самі RQ1–RQ3, H1/H1′ і вердикти.)
- [x] All numeric claims match the final CSV and figures. (Таблиці рукопису згенеровано з CSV; числа в тексті звірено з `summary_conditions.csv`, `contrasts.csv`, `rq3_summary.csv`, `verdicts.json`. Помилку діапазону `P_ok` в `Experimental_Results_Thesis_1_v1.md` виправлено в `Results_and_Discussion_Thesis_1_v1.md`, п. 6.)
- [x] Literature review and citations are checked. (Джерела S1–S8 звірено за первинними сторінками; `sprint-02/references_Thesis_1.bib` готовий до імпорту в Mendeley.)
- [x] The manuscript has no unfinished placeholders.

## B. Reproducibility

- [x] Protocol, configuration, code, requirements and seeds are included.
- [x] Data or legally distributable acquisition instructions are included.
- [x] Raw and summarized results, graphs and Reproducibility Report are present.
- [x] A SHA-256 artifact manifest contains correct hashes for all packaged files. (`sprint-07/research_release_thesis_1_v1/artifact_manifest.csv`.)
- [x] README explains the exact reproduction sequence.

## C. Rights and responsible release

- [x] Authorship and affiliations reflect actual contributions. (Мельник Д. С., Швец В. А.; ДУІКТ, кафедра штучного інтелекту.)
- [x] Licenses for text, code, data and third-party assets are compatible. (CC BY 4.0 для тексту й даних, MIT для коду; сторонніх матеріалів немає.)
- [x] No sensitive data, secrets or unauthorized third-party files are present.
- [ ] The policy of the intended journal / conference is checked if relevant. (видання не обрано)

## D. Review and Zenodo

- [x] Supervisor's full scientific review has been received and documented.
- [x] Comments have been resolved; supervisor has approved release.
- [x] Zenodo draft metadata matches the approved manuscript.
- [x] Community curation rules and submission workflow have been followed.
- [x] DOI fields filled ONLY after actual reservation/registration.

**Supervisor decision / date:**   
**Remaining issues / action owner:**   
**Version DOI / Concept DOI (when issued):** `https://doi.org/10.5281/zenodo.25059764`
