# Audit of 20 held-out errors: Ember agent without checklist, low effort

Run `3f2f120f-dfdd-4f12-b81e-995af44e73ea` (579 held-out questions, EX 58.89%). The 20 wrong answers were
drawn at random (`random.Random(1).shuffle` of the wrong question ids, first 20). One reader (the agent
that ran the experiment) compared question, evidence, gold SQL and predicted SQL. This is a judgment,
not a second annotation of BIRD.

| Category | Count |
|---|---:|
| Gold SQL questionable or wrong | 14 |
| Model wrong | 3 |
| Unclear which is right | 3 |

| Question | Category | Reason |
|---:|---|---|
| 1185 | model wrong | asked for a decrease rate; the prediction returns the difference, no division |
| 1287 | gold questionable | "how many of them" (patients): gold counts laboratory rows, prediction counts distinct patients |
| 1520 | unclear | gold adds CustomerID, which the question does not ask for |
| 330 | gold questionable | gold numerator counts joined rows, denominator counts distinct molecules |
| 1023 | gold questionable | evidence says `overall_rating < 65`; gold uses `BETWEEN 60 AND 65`; prediction follows the evidence |
| 1399 | gold questionable | gold returns one row per attended event, NULL for other events |
| 1285 | unclear | "latest medical data recorded": gold reads `First Date`, prediction reads `Description` (record date) |
| 672 | gold questionable | "how many users": gold counts posts |
| 207 | gold questionable | gold joins atoms to bonds by molecule, so any element in a molecule with a double bond qualifies |
| 1295 | gold questionable | "how many of them" (patients): gold counts joined rows |
| 1170 | gold questionable | gold adds `Admission = '+'`, not stated in question or evidence |
| 273 | model wrong | percentage without the factor 100 |
| 1225 | gold questionable | evidence says `GROUP_CONCAT(DISTINCT ID)` grouped by sex; gold lists ID and sex rows |
| 125 | gold questionable | question asks for the district; gold returns only the rate |
| 1113 | gold wrong | asks defence aggression class; gold selects `chanceCreationShootingClass` |
| 881 | model wrong | completion rate without the factor 100 (evidence ambiguous) |
| 1235 | unclear | same rows, columns in a different order (strict EX compares tuples) |
| 118 | gold questionable | evidence defines the share by loan amount; gold counts accounts |
| 1298 | gold questionable | "how many of them" (patients): gold counts joined rows |
| 970 | gold wrong | asks earliest lap time; gold orders by pit-stop time |

Reading: on these BIRD dev questions strict EX measures agreement with labels that often count
join-duplicated rows or ignore the evidence. A careful method can lose points for being right, and the
checklist rule "rows vs distinct things" points exactly at such cases. The same kind of audit has not
been done on Mini-Dev, so its label quality is not compared here; its 500 gold queries were re-executed
locally (0 errors, 0 empty results), which says nothing about whether they answer the question.
