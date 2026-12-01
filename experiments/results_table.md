| Model | Method | Effort | Runs | EX mean % | EX range % | USD / question | s / question | Model calls / question | On cost-accuracy frontier |
|---|---|---|---|---|---|---|---|---|---|
| Muse Spark 1.3 | One shot | low | 1 | 59.6 | 59.6-59.6 | 0.0004 | 48 | 1.0 | yes |
| Muse Spark 1.3 | One shot | medium | 3 | 60.7 | 60.6-60.8 | 0.0007 | 28 | 1.0 | no |
| Muse Spark 1.3 | One shot | high | 1 | 61.8 | 61.8-61.8 | 0.0009 | 52 | 1.0 | no |
| Muse Spark 1.3 | Self-repair | medium | 1 | 65.2 | 65.2-65.2 | 0.0007 | 41 | 1.1 | yes |
| Muse Spark 1.3 | Agent | medium | 1 | 76.8 | 76.8-76.8 | 0.0020 | 115 | 8.3 | no |
| Muse Spark 1.3 | Agent + checklist | low | 1 | 75.6 | 75.6-75.6 | 0.0014 | 63 | 6.5 | no |
| Muse Ember 1.0 | One shot | low | 1 | 63.0 | 63.0-63.0 | 0.0007 | 3 | 1.0 | no |
| Muse Ember 1.0 | One shot | medium | 3 | 65.3 | 64.6-65.8 | 0.0009 | 4 | 1.0 | no |
| Muse Ember 1.0 | One shot | high | 3 | 67.2 | 66.0-68.8 | 0.0012 | 5 | 1.0 | no |
| Muse Ember 1.0 | Self-repair | medium | 3 | 71.1 | 69.4-73.4 | 0.0009 | 5 | 1.1 | yes |
| Muse Ember 1.0 | Agent | medium | 3 | 80.7 | 80.0-81.6 | 0.0024 | 17 | 7.2 | no |
| Muse Ember 1.0 | Agent | high | 1 | 80.8 | 80.8-80.8 | 0.0032 | 19 | 8.0 | no |
| Muse Ember 1.0 | Agent | max | 1 | 79.8 | 79.8-79.8 | 0.0039 | 21 | 8.4 | no |
| Muse Ember 1.0 | Agent + checklist | minimal | 1 | 76.8 | 76.8-76.8 | 0.0013 | 12 | 5.0 | yes |
| Muse Ember 1.0 | Agent + checklist | low | 2 | 84.2 | 83.2-85.2 | 0.0022 | 16 | 6.6 | yes |
| Muse Ember 1.0 | Agent + checklist | medium | 3 | 83.7 | 83.4-84.0 | 0.0025 | 18 | 7.4 | no |
| Muse Ember 1.0 | Agent + checklist, vote of 3 | medium | 1 | 84.2 | 84.2-84.2 | 0.0068 | 53 | 22.0 | no |
| Claude Sonnet 5.5 | One shot | high | 1 | 88.6 | 88.6-88.6 | 0.0152 | 11 | 1.0 | yes |
| Claude Sonnet 5.5 | Self-repair | high | 1 | 90.2 | 90.2-90.2 | 0.0153 | 11 | 1.0 | yes |
| Claude Sonnet 5.5 | Agent | high | 1 | 90.0 | 90.0-90.0 | 0.0336 | 30 | 2.8 | no |
| Claude Sonnet 5.5 | Agent + checklist | high | 1 | 90.6 | 90.6-90.6 | 0.0365 | 30 | 2.9 | yes |
| Gemini 3.8 Flash (high) | One shot | built in | 1 | 74.4 | 74.4-74.4 | n/a | 140 | 1.0 |  |
| Gemini 3.8 Flash (high) | Agent + checklist | built in | 1 | 81.8 | 81.8-81.8 | n/a | 188 | 11.5 |  |
| Gemini 4 Hydrogen (xhigh) | Agent | built in | 1 | 91.2 | 91.2-91.2 | n/a | 54 | 9.6 |  |
| Gemini 4 Hydrogen (xhigh) | Agent + checklist | built in | 1 | 91.4 | 91.4-91.4 | n/a | 56 | 9.8 |  |

Valid runs: 38. Runs excluded because the API failed for more than 1% of questions: 6.
Questions solved by at least one configuration in at least one run: 499 of 500.
