# Event Registry Validation Report

- **Total Registry Events:** 5
- **Verified Events:** 4
- **Unverified Events (Excluded from Backtests):** 1

## Verified vs Candidate Date Corrections

| event_id           | first_known_date   | announcement_date   | effective_start_date   | effective_end_date   | verification_status   | encoding_notes                                                                                                      |
|:-------------------|:-------------------|:--------------------|:-----------------------|:---------------------|:----------------------|:--------------------------------------------------------------------------------------------------------------------|
| EVT-2018-SEC232    | 2018-03-08         | 2018-03-08          | 2018-03-23             | 2019-12-31           | VERIFIED              | Corrected first_known_date from candidate 2018-03-01 to proclamation signing 2018-03-08.                            |
| EVT-2020-COVID     | 2020-01-30         | 2020-03-11          | 2020-03-11             | 2020-09-30           | VERIFIED              | Corrected first_known_date to WHO PHEIC (2020-01-30) and event_date to WHO pandemic (2020-03-11).                   |
| EVT-2021-LOGISTICS | 2021-06-01         |                     | 2021-06-01             | 2021-12-31           | UNVERIFIED            | Marked UNVERIFIED because 2021-08-01 is an approximate gradual peak; excluded from validated backtests.             |
| EVT-2022-ENERGY    | 2022-02-24         | 2022-02-24          | 2022-02-24             | 2022-12-31           | VERIFIED              | Discrete onset verified 2022-02-24.                                                                                 |
| EVT-2024-SEC301    | 2024-05-14         | 2024-05-14          | 2024-09-27             | 2026-12-31           | VERIFIED              | Corrected first_known_date from candidate 2024-04-01 to official USTR announcement 2024-05-14; effective Sept 2024. |

## Monthly Encoded Features Summary
- Active event months (verified only): **66** out of 418 months.