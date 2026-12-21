# Bibliography

| File | Contents |
| --- | --- |
| `records.csv` | Every record from the database searches (29 October 2025) and citation searching, with its screening outcome |
| `corpus.bib` | BibTeX entries for the studies assessed at full text |

`records.csv` has one row per record per database, with the bibliographic facts (DOI, title, authors, year, venue) and these columns:

| Column | Meaning |
| --- | --- |
| `source` | `scopus`, `webofscience`, `ieee`, `acm` or `citation-searching` |
| `screening` | `excluded-title-abstract`, `included`, `excluded-full-text` or `not-retrieved` |
| `reason` | The `#exclude/...` tag of a full-text exclusion, defined in `../charting/codebook.md` |
| `citekey` | Key of a record that passed title/abstract screening; matches `name` in `Table.csv` and the entry keys in `corpus.bib` |

A record found in several databases has a row for each, all with the same outcome.
Duplicates were removed in Rayyan, so matching rows across databases by DOI or title gives a slightly different count from Rayyan's.
