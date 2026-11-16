# Gold SQL audit: rubric

You judge whether each **gold SQL** correctly answers its **question**, read together with its
**evidence** (the benchmark's own business note). You are not judging any model's answer.

For each case decide one label:

- `correct`: running the gold SQL returns what the question asks, consistent with the evidence.
  Harmless differences do not matter (column aliases, an extra ORDER BY, a different but equivalent join).
- `wrong`: the gold SQL returns something the question does not ask for. Typical reasons:
  - `wrong_column_or_table`: it reads a column or table other than the one the question names;
  - `counts_rows_not_entities`: the question asks how many people/things, the query counts rows that a
    join duplicates (COUNT(x) where COUNT(DISTINCT x) is needed, and the database really has duplicates);
  - `contradicts_evidence`: the evidence defines something one way and the gold SQL does it another way;
  - `unstated_filter`: it adds a condition that neither the question nor the evidence states;
  - `missing_condition`: it drops a condition the question states;
  - `wrong_aggregation_or_math`: wrong formula, integer division where a ratio is asked, wrong grouping;
  - `wrong_output_shape`: returns columns that are not asked for or misses requested columns;
  - `ties_or_limit`: LIMIT 1 picks an arbitrary row when several rows tie for the answer;
  - `other`.
- `debatable`: the question admits two reasonable readings and the gold SQL follows one of them.

Check, do not guess. Each case gives the SQLite file (`db_path`). Open it **read-only** and run queries
to verify, for example whether a join really duplicates rows or whether ties exist:

```
python -c "import sqlite3; c=sqlite3.connect('file:<db_path>?mode=ro', uri=True); print(c.execute('<sql>').fetchall()[:10])"
```

On this Windows machine `python` inside `.venv` is blocked by App Control. Use
`C:\Users\Sury\AppData\Roaming\uv\python\cpython-3.14-windows-x86_64-none\python.exe` (standard library
only is enough). Never write to a database.

Output one JSON object per line, one line per case, in the same order as the input:

```
{"case": "C001", "label": "correct|wrong|debatable", "issue": "<one reason code above, or none>", "reason": "<at most 30 words, concrete>"}
```

Judge each case on its own. Do not try to find out which benchmark a case comes from.
