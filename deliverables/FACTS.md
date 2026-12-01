# Fact sheet for the CO5179 mini-project deliverables

Project direction, identity and recommended configuration are in `project.json`.
All benchmark numbers come from `experiments/results_table.csv` and `experiments/summary.json`.
All slide speaker notes are read from `deliverables/video-scripts/kich-ban-video.md` at build time.
Everything in the report, slides and scripts must follow these sources.
Do not add numbers, citations, model names or claims that are not here. If something is missing, write
`[cần bổ sung]` instead of inventing it.

## 1. Identity

- Course: Những xu hướng mới trong lĩnh vực công nghệ thông tin (CO5179), HK261, lớp CH01, Trường Đại học Bách khoa TP.HCM (HCMUT). Lecturer in charge: Thoại Nam. The AI lecture (Lec 5) was given by Lê Thành Sách.
- Group: "Tuấn và những người bạn". Members (given by the group on 2026-11-26, replacing the earlier placeholders): Nguyễn Minh Tuấn (2470574), Nguyễn Huy Hoàng (2570197), Lê Đức Hoàng Nam (2570113).
- Mini-project title (Vietnamese): **Text-to-SQL với LLM: viết một lần, tự sửa lỗi, hay agent tự khám phá database? Đánh đổi giữa độ chính xác, chi phí và thời gian**
- Deliverables for the mini-project: report (.docx), source code, slides, video link. Video link placeholder: `[điền link video mini-project]`.
- Source code: GitHub repository `https://github.com/Suryvibegod/xuhuong` (branch `main`).
- Deadline (for a timeline slide, if any): nộp trước 00:00 ngày 12/12/2026.

## 2. Language and style rules (apply to every deliverable)

- Vietnamese, full diacritics, academic but plain. Keep English technical terms where Vietnamese readers use them: Text-to-SQL, LLM, agent, prompt, token, benchmark, database, SQL.
- Fixed Vietnamese names for the methods: `fixed` = **Viết một lần**; `refine` = **Tự sửa lỗi**; `agent` = **Agent khám phá**; `agent+checklist` = **Agent + bảng tự kiểm**; `vote3+checklist` = **Agent + bảng tự kiểm, bỏ phiếu ba lần**.
- Metric name: **độ chính xác thực thi (EX)**. Reasoning effort = **mức suy luận** (minimal, low, medium, high, max kept in English).
- Numbers: Vietnamese decimal comma in prose and tables (84,2%; 0,0022 USD). One decimal for percentages, four decimals for USD per question.
- Every number states how many runs it averages ("3 lần chạy"). A single run is called "1 lần chạy", never presented as a mean.
- No hype words, no "đột phá", no rhetorical questions. State limitations plainly.
- Do not use em dashes as sentence punctuation; do not use emoji.

## 3. Research question and design

- Question: Khi cho LLM tương tác với database, độ chính xác Text-to-SQL tăng bao nhiêu, và tốn thêm bao nhiêu chi phí, thời gian? Từ đó: model nào, cách làm nào và mức suy luận nào cân bằng tốt nhất giữa chất lượng và chi phí?
- Benchmark: BIRD Mini-Dev, bản cập nhật tháng 10/2026, phần SQLite: 500 câu hỏi trên 11 database (california_schools, card_games, codebase_community, debit_card_specializing, european_football_2, financial, formula_1, student_club, superhero, thrombosis_prediction, toxicology). Difficulty labels in this release: 460 challenging, 32 moderate, 8 simple. 135 of the 500 questions have no evidence text. License CC BY-SA 4.0. Source: huggingface.co/datasets/birdsql/bird_mini_dev. All 500 gold queries were re-executed locally: 0 errors, 0 empty results.
- Prompt: the official fixed prompt shipped with the benchmark (`baseline_inference/mini_dev_sqlite.jsonl`, field `prompt`), used byte for byte, so the one-shot numbers are directly comparable with the published baseline table. The prompt contains the schema as CREATE TABLE text with a note and example values per column, the evidence, the question, and output instructions.
- Metric: strict execution accuracy exactly as in the official script (`set(predicted_rows) == set(gold_rows)`); execution errors and time-outs (30 s) count as wrong.
- Three interaction levels share the official task prompt (schema, question and evidence). Method instructions and interaction policies differ; the checklist adds rules:
  1. Viết một lần: one model call, no database access.
  2. Tự sửa lỗi: the answer is executed; if it errors or returns no rows, the model sees that message and repairs it, up to 3 extra rounds (after the Refiner agent of MAC-SQL).
  3. Agent khám phá: two tools, `run_sql` (read-only, 15 s limit, first 20 rows shown) and `submit_sql` (final answer), up to 12 model turns (a reduced form of the Spider-Agent action space).
- Two improvements tested on top of the agent:
  - Bảng tự kiểm (pre-submit checklist): five checks the agent must run before submitting: (1) every stated condition is in the query and no unstated filter was added; (2) defined quantities are computed exactly as defined, from base columns; (3) value forms and units are confirmed on real data (text or number, fraction or percent, date format, NULLs, spelling); (4) rows vs distinct things, join duplication; (5) exact result shape: requested columns in order, no rounding or formatting unless asked, keep ties.
  - Bỏ phiếu ba lần (vote of 3): solve three times, execute the three final queries, keep the result shared by most attempts.
- The model never sees the gold SQL or gold result in any method.
- Safety layer: read-only SQLite connection, only a single SELECT-like statement is accepted, time limit per query.
- Models: Muse Spark 1.3 (API id `muse-spark-1.3-contributor`, Meta Model API, Contributor mode) and Muse Ember 1.0 (`muse-ember-1.0`, Meta Model API). Three additional comparison models were run: Gemini 3.8 Flash at high thinking through the group's local gateway (section 6), Claude Sonnet 5.5 at high reasoning effort through the Anthropic API (section 6b) and Gemini 4 Hydrogen at xhigh through the same gateway (section 6c). The slides group them into three tiers: giá rẻ (Spark, Ember), tầm trung (Gemini 3.8 Flash), mạnh (Sonnet 5.5, Gemini 4 Hydrogen).
- Runs: Meta runs executed on Modal (CPU), Gemini and Claude Sonnet 5.5 runs executed locally; each run in results_table is the full 500 questions. 38 valid runs total (30 Meta, 4 Claude Sonnet 5.5, 2 Gemini 3.8 Flash, 2 Gemini 4 Hydrogen); two more Gemini 4 Hydrogen runs are partial (section 6c). Important Meta configurations were repeated 3 times because answers vary from run to run; Claude Sonnet 5.5 and Gemini configurations have 1 run each.
- Prices used for cost estimates (USD per 1M tokens: input / cached input / output): Meta pricing read 2026-11-11: Spark 1.3 Contributor 0,10 / 0,002 / 0,20; Ember 1.0 0,10 / 0,004 / 0,50. Anthropic list pricing read 2026-12-01: Claude Sonnet 5.5 2,00 / 0,10 / 10,00. Costs are estimates: thinking/reasoning tokens are counted as output tokens here.

## 4. Results: where the numbers are

- **Source of truth for every number:** `experiments/results_table.md` (also `results_table.csv`, `summary.json`, `runs.csv`). Read it; do not retype numbers from memory. Columns: model, method, effort, runs, EX mean, EX range, USD per question, seconds per question, model calls per question, on cost-accuracy frontier.
- Per-database accuracy per configuration is in `summary.json` under `configs[...].ex_by_db`; outcome shares under `outcomes_share`.

## 5. Findings to report (Meta models; check each number against results_table.md)

1. Interaction is the main lever. Ember: 65,3% (viết một lần, medium, 3 lần chạy) → 71,1% (tự sửa lỗi, 3 lần chạy) → 80,7% (agent, 3 lần chạy). Spark: 60,7% (3 lần chạy) → 65,2% (1 lần chạy) → 76,8% (1 lần chạy). Both models gain about 15 to 16 points from one shot to agent.
2. Reasoning effort is a weak lever. One shot: Ember 63,0 / 65,3 / 67,2% at low / medium / high; Spark 59,6 / 60,7 / 61,8%. For the Ember agent: 80,7 / 80,8 / 79,8% at medium / high / max while cost per question rises from 0,0024 to 0,0039 USD.
3. Self-repair mechanism (same runs, so the comparison is paired): Ember first answers were right in 66,7% of questions and final answers in 71,1%; on average 26 questions per run needed a repair and 22 ended correct. Spark: 61,8% → 65,2%, 17 of 23 repairs ended correct.
4. The checklist helps Ember: agent 80,7% (range 80,0 to 81,6, 3 lần chạy) → agent + bảng tự kiểm 83,7% (83,4 to 84,0, 3 lần chạy) at medium, for about the same cost. At low effort it scores 84,2% (83,2 and 85,2, 2 lần chạy) and is cheaper; at minimal it falls to 76,8% (1 lần chạy).
5. The checklist did not transfer to Spark in the one run made: agent + bảng tự kiểm at low 75,6% vs plain agent at medium 76,8% (1 lần chạy each; effort differs between the two, so this is not a clean comparison).
6. Voting is not worth its price: agent + bảng tự kiểm, bỏ phiếu ba lần reaches 84,2% (1 lần chạy) at 0,0068 USD and 53 s per question, three times the cost of a single low-effort run with the same accuracy. In 387 of 500 questions all three attempts already agreed.
7. At medium effort, Ember has higher EX in each of the three compared methods: one shot, self-repair and agent. State the values separately; costs differ and timings reflect the execution environment (agent: 17 s vs 115 s per question). Caveat: Spark's Contributor tier is limited to 150 requests per minute for the whole account and its runs shared that limit, so Spark's times include waiting.
8. Position against the published one-shot baseline table (same prompt, SQLite): Claude Opus 5.5 90,0; GPT-6.1 Sol 88,0; Claude Sonnet 5.5 86,6; Qwen3.8-Flash-Next 70,2; DeepSeek-V4.1-Flash 61,0; Claude Haiku 5.5 59,6; GPT-6 Luna 54,0; GLM-5.3 51,4; empirical upper bound 99,6. Spark one shot (60,7%) sits next to DeepSeek-V4.1-Flash; Ember one shot (65,3%) sits between Qwen3.8-Flash-Next and DeepSeek-V4.1-Flash. With the agent and checklist, Ember (84,2%) comes within a few points of Claude Sonnet 5.5's one-shot score. This is a comparison of a multi-call method with one-shot scores, so say so.
9. **Chosen configuration:** Muse Ember 1.0, agent + bảng tự kiểm, mức suy luận low: 84,2% (2 lần chạy), about 0,0022 USD and 16 s per question, about 6,6 model calls and 9 SQL runs per question. Reason: it is on the cost-accuracy frontier; nothing measured is both more accurate and cheaper; raising effort or voting costs more without a consistent gain in the available runs; statistical significance has not been established. Ember tự sửa lỗi (71,1%, 0,0009 USD, 5 s) is an alternative when prioritising low cost and short mean response time; it is not the cheapest configuration overall.
10. Error analysis of one Ember agent run (97 wrong of 500): 75 wrong logic or interpretation (for example adding a filter the question did not state, or comparing a percent threshold against a 0-to-1 fraction column); 13 differ from gold only in the last decimal digits or by a count of one or two (the strict metric marks these wrong); 4 return a subset of the gold rows; 2 empty results; 1 time-out; 1 execution error; 1 extra columns. For one Ember one-shot run (177 wrong): 116 wrong logic, 15 empty result, 13 extra rows, 12 last-digit differences, 7 execution errors, 7 time-outs, 6 missing rows, 1 extra columns. Reading: interaction removes the errors that show up on execution (empty results, execution errors, time-outs: 29 → 4) and reduces wrong logic (116 → 75).
11. Across all valid runs of the three models, 499 of the 500 questions were solved by at least one configuration at least once (492 with the two Meta models alone).

## 6. Gemini 3.8 Flash (high)

- Reached through the group's own local gateway (OpenAI-compatible, on the experiment machine), model id `ag/gemini-3.8-flash-high`; the thinking level is part of the model id. Runs executed on the local machine, not on Modal.
- The gateway adds about 2.000 prompt tokens of its own to every call, and the subscription has no per-token price. Report accuracy, seconds per question and calls per question only; write "không quy ra chi phí được" for cost. It is therefore not placed on the cost-accuracy frontier.
- Two configurations only: viết một lần, and agent + bảng tự kiểm. Numbers: read the Gemini rows of results_table.md. If a Gemini row is missing there, write `[đang chạy, sẽ bổ sung]`.
- Seconds per question for Gemini reflect 48 parallel workers through ten accounts and are not comparable with the Meta timings.

## 6b. Claude Sonnet 5.5 (high)

- Reached through the Anthropic Messages API (`claude-sonnet-5-5`, reasoning effort `high`), executed locally on 2026-12-01 across all four methods on the full 500 BIRD Mini-Dev SQLite questions (1 run each, 0 API errors across all 2.000 question calls).
- Numbers (1 run each, from `results_table.md` and `summary.json`):
  - Viết một lần: 88,6% (443/500), 0,0152 USD/câu (tổng 7,59 USD), 10,8 s/câu, 1,0 lượt gọi/câu.
  - Tự sửa lỗi: 90,2% (451/500; câu trả lời đầu đúng 89,2%, sửa đúng 5/5 câu gặp lỗi/rỗng), 0,0153 USD/câu (tổng 7,64 USD), 10,9 s/câu, 1,01 lượt gọi/câu.
  - Agent khám phá: 90,0% (450/500), 0,0336 USD/câu (tổng 16,79 USD), 29,5 s/câu, 2,77 lượt gọi và 2,49 lượt SQL/câu.
  - Agent + bảng tự kiểm: 90,6% (453/500; 0 timeout, 0 lỗi thực thi, 0 kết quả rỗng), 0,0365 USD/câu (tổng 18,24 USD), 30,4 s/câu, 2,86 lượt gọi và 2,65 lượt SQL/câu.
- Paired per-question comparisons (bootstrap 95% CI, 1 run each): one shot → self-repair +1,6 điểm (−0,8 đến +4,0); one shot → agent +1,4 (−1,6 đến +4,4); one shot → agent + bảng tự kiểm +2,0 (−1,2 đến +5,0); self-repair → agent −0,2 (−3,2 đến +3,0); self-repair → agent + bảng tự kiểm +0,4 (−2,6 đến +3,4); agent → agent + bảng tự kiểm +0,6 (−1,8 đến +3,0). Every 95% CI crosses 0.
- Key finding: unlike Spark (+16,1 điểm) and Ember (+15,4 đến +18,9 điểm), a frontier reasoning model already starts at 88,6% one shot, so the interaction gain narrows sharply (+1,6 đến +2,0 điểm). Self-repair captures almost all of that gain (90,2%) at essentially one-shot cost and latency, while full Agent more than doubles cost (0,0336 đến 0,0365 USD/câu) and nearly triples latency (~30 s/câu) without a statistically distinguishable gain over self-repair.
- Position on the Pareto frontier: Sonnet 5.5 one shot (88,6%, 0,0152 USD), self-repair (90,2%, 0,0153 USD) and agent + checklist (90,6%, 0,0365 USD) extend the high-accuracy end of the frontier, but cost ~7x to ~16x more per question than the chosen balanced configuration (Ember 1.0 agent + checklist low, 84,2%, 0,0022 USD).

## 6c. Gemini 4 Hydrogen (xhigh)

- Model `ag/gemini-4-hydrogen-xhigh` through the local gateway (subscription, no per-token price, so no cost), executed locally 2026-11-30 to 2026-12-01, 1 run per method.
- Full 500 questions, 0 API errors: Agent 91,2% (456/500, 9,6 lượt gọi và 15,3 lượt SQL/câu, 54 s/câu); Agent + bảng tự kiểm 91,4% (457/500, 9,8 lượt gọi, 56 s/câu). These two are in results_table.
- Partial, stopped when the gateway quota ran out (HTTP 403/503) and not resumed: viết một lần 88,8% on questions 0–408 (409 câu); tự sửa lỗi 89,2% on questions 0–360 (361 câu). Not in results_table; source `experiments/gemini4_summary.json` and `experiments/gemini4_records.csv`, built by `analysis/gemini4_partial.py`.
- Normalized view used on slides 7 and 13: all four methods on the 361 questions they share (0–360): viết một lần 88,6%, tự sửa lỗi 89,2%, agent 90,3%, agent + bảng tự kiểm 91,7%; gains +1,7 and +3,0 điểm (McNemar p = 0,41 and 0,09). Slide 14 uses the full 500-question agent + checklist score (91,4%).
- Paired comparisons on shared questions (exact McNemar): viết một lần → agent +1,5 điểm (409 câu, 18 vs 24 câu khác biệt, p = 0,44); viết một lần → agent + kiểm +2,4 (409 câu, p = 0,15); viết một lần → tự sửa lỗi +0,6 (361 câu, p = 0,82); agent → agent + kiểm +0,2 (500 câu, p = 1,0). None significant.
- Key finding: same pattern as Sonnet 5.5. Strong models start near 89% one shot, so interaction adds only about +1,4 to +3,0 points, against +15 to +16 for the Meta models and +7,4 for Gemini 3.8 Flash.

## 7. Limitations that must appear in the report

- Some configurations have a single run (stated per number). Run-to-run range for repeated configurations is 1 to 4 points.
- Gemini 4 Hydrogen viết một lần and tự sửa lỗi cover 409 and 361 of the 500 questions (gateway quota); the slides compare the four methods on the 361 shared questions and say so in a footnote.
- The checklist was written after reading the agent's errors on these same 500 questions, so its gain may be optimistic; it uses general rules, not question-specific hints. There is no held-out split in Mini-Dev.
- 6 runs were excluded because the Meta API returned HTTP 404 ("model not found") for all 500 questions of the run; cause unknown; each was replaced by a new run. In kept runs, at most 2 questions per run failed on rate limiting and were scored as wrong.
- Cost is an estimate (see pricing note). Spark timings include rate-limit waiting.
- Strict EX marks answers wrong for last-digit floating-point differences.
- Only SQLite, English questions, 11 databases; enterprise settings (hundreds of columns, several SQL dialects) are much harder (Spider 2.0: best agent 21,3%).
- Contributor mode means prompts may be used by Meta to train models; only public benchmark data and synthetic demo data were sent.

## 8. Demo (for the report's demo section and the demo slides)

- Synthetic Vietnamese retail database "Điện Máy Sao Việt" (SQLite, fixed seed): 9 tables (stores, employees, customers, categories, products, promotions, orders, order_items, returns); 10 stores, 78 employees, 2.400 customers, 120 products, 9 promotions, 14.000 orders, 23.221 order lines, 1.049 returns; orders from 2025-01-01 to 2026-10-31.
- Deliberate traps: customer city typed by hand (Ho Chi Minh City appears as "TP. Hồ Chí Minh", "TP.HCM", "Hồ Chí Minh"); a few products with a much higher return rate.
- 15 preset Vietnamese questions with reference SQL (3 dễ, 5 vừa, 6 khó, 1 an toàn).
- Web page (Streamlit): choose question and model, run the three methods side by side; shows SQL, result table, each step, model calls, estimated cost, time; reference answer; schema sent to the model.
- Three demo scenarios: question 11 (net revenue by category), question 9 (city aliases, reference answer 747), question 15 (request to delete data). Describe the observed output on screen, not a promised failure/recovery pattern. Old one-shot execution failures are historical examples, not deterministic outcomes.
- Default demo model/effort/checklist follow `project.json`: Ember low, Agent + bảng tự kiểm. The three comparison methods can still be selected. Reference-preview mode runs stored SQL and is labelled separately from live model calls.
- Live integration checks use synthetic retail data and are not added to BIRD benchmark results. The checks in `verification/live-meta.json` use medium effort; their configuration must stay explicit when cited.
- How to run: `uv run --locked python demo/build_retail_db.py` then `uv run --locked --extra app streamlit run app/streamlit_app.py`.

## 9. Connection to the course (Lec 5, AI, Generative AI, and Agentic AI)

- The lecture's chain Model → AI System → Agent maps onto the three levels: one shot is the model alone; self-repair and the agent are tool calling in a loop (Goal → Reason/Plan → Act → Observe → Update).
- The lecture's Tool Calling example is "doanh thu quý trước → query DB → tính → trả lời".
- Guardrails (input/output control) correspond to the read-only layer.
- The lecture's point that more test-time compute is not the whole story matches finding 2: effort added little, acting on the environment added a lot.

## 9b. Held-out check and label audit, 2026-11-14 to 17 (numbers: `heldout/results.json`, `heldout/audit/summary.json`, `heldout/lenient.json`)

- Question set: `heldout/bird_dev_heldout.jsonl`, the moderate and challenging BIRD dev questions whose question text and gold SQL differ from every Mini-Dev question (30 overlapping dropped; 581 kept; 2 more dropped at run time because the gold SQL timed out or returned no rows: 579 scored). Prompts use the official per-database template, which reproduces all 500 Mini-Dev prompts byte for byte.
- Ember, low: one shot 57,2% and 55,3%; agent 58,9% and 57,5%; agent + bảng tự kiểm 57,5% and 57,5% (2 runs each). Four start-ups failed with HTTP 404 from the Meta API and were relaunched.
- Mini-Dev, Ember, low: agent without checklist 79,4% (1 run; a second run finished on Modal but its log was only captured up to question 363 of 500, so it is not used); recommended config re-run 82,0% and 82,4% (four-run mean with the two earlier runs about 83,2%).
- Paired per question, averaging the runs of each configuration (95% bootstrap CI): held-out agent vs one shot +2,0 points (−0,2 to +4,1, not significant); held-out checklist −0,7 (−2,4 to +1,2); Mini-Dev checklist at low +2,8 (0,0 to +5,6).
- Blind gold audit by Claude Sonnet 5.5 (three sessions, rubric `heldout/audit/RUBRIC.md`, read-only SQL checks): random 100 Mini-Dev, 1 wrong (CI 0,2–5,4%), 5 debatable; random 100 held-out, 30 wrong (21,9–39,6%), 13 debatable. Most common held-out issue: counting join-duplicated rows. Dropping wrong or debatable gold from the held-out discordant questions: agent vs one shot 22 vs 11 (p = 0,08); checklist 13 vs 16.
- Lenient EX (2-decimal rounding, column order ignored) adds only 2 to 4 questions per run; local re-execution reproduces the logged strict scores (at most 2 of 500 differ, on time-outs).
- How to say it: on new questions the interaction gain is much smaller (about +2 vs about +15) and not established; part of the gap is label quality (30% vs 1% wrong gold, judged by a model, not by experts). The checklist gain appears only on Mini-Dev, the set used to write it. Keep the recommendation; do not call the checklist a general improvement.
- Do not put these numbers into Table 1 or the cost-accuracy frontier; held-out seconds per question are dominated by shared API rate limits and are not reported.

## 10. References (use only these)

1. Li, J. và cộng sự. Can LLM Already Serve as A Database Interface? A BIg Bench for Large-Scale Database Grounded Text-to-SQLs (BIRD). NeurIPS 2023. arXiv:2305.03111.
2. BIRD team. BIRD SQL Mini-Dev, bản cập nhật 10/2026. huggingface.co/datasets/birdsql/bird_mini_dev.
3. Lei, F. và cộng sự. Spider 2.0: Evaluating Language Models on Real-World Enterprise Text-to-SQL Workflows. ICLR 2025. arXiv:2411.07763.
4. Wang, B. và cộng sự. MAC-SQL: A Multi-Agent Collaborative Framework for Text-to-SQL. COLING 2025. arXiv:2312.11242.
5. Lu, J. và cộng sự. Iteration Without Elaboration: A Simple ReAct Architecture Suffices for Text-to-SQL Generation. arXiv:2608.22651, 2026.
6. Hong, Z. và cộng sự. Next-Generation Database Interfaces: A Survey of LLM-based Text-to-SQL. arXiv:2406.08426, 2024.
7. Lê Thành Sách. Lecture Notes: AI, Generative AI, and Agentic AI. CO5179, HCMUT, 2026.
8. Meta. Model API pricing and rate limits. dev.meta.ai/docs/pricing-rate-limits, truy cập 11/11/2026.
9. Anthropic. Claude API pricing. docs.anthropic.com, truy cập 01/12/2026.
