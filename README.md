# Tracking the Validation of Metacheck Modules

The website that summarises the validation of four Metacheck modules (`power`, `stat_p_nonsig`, `marginal`, `ethics_check`) and that will report how the modules perform on PsyArXiv preprints posted after 28 December 2026.

- `index.html`: the page. It is built from `index_template.html` by `build.py`.
- `reports/`: the rendered validation reports.
- `papers/`: for each module, the list of papers that were used to develop or validate it.

`python build.py` builds the site again. It reads the reports and data files from the repository `metacheck_validation`, which must be in the folder beside this one.
