# Decisions

The choices we made for the data, and the ones the group still has to confirm. The values are set in src/config.py.

| # | Decision | Status |
|---|---|---|
| 1 | Population = the 30,903 valid respondents of the 2026 file, with a World / France switch. | done |
| 2 | AI user = answered AISelect and did not tick "I don't use AI tools". Non-user = answered and ticked it (non-user wins if both were ticked). People who skipped AISelect are in neither group. | done |
| 3 | A figure is computed on the respondents who answered that question and shows its n. Below n = 50 it is hidden (totals and each compared group). | done |
| 4 | Multi-select answers are split on ; and matched exactly, never as a substring. | done |
| 5 | "Context found too late" = Often + Very often. "Not sure" and "Not applicable" stay in the base, like in the official results: 35.5 % (n = 12,687). Without them it would be 36.8 % (n = 12,234). | to confirm in group |
| 6 | KnowledgeA: we report the median. Answers over 168 hours a week (more than a week) are removed; the rest goes up to 100 h, which the captions say. | done |
| 7 | AIToolCount over 50 and ToolCount over 200 are set to missing (impossible maximums seen in the takeover). | to confirm in group |
| 8 | YearsCode and WorkExp are capped at 60 years. | done |
| 9 | Experience groups are built on YearsCode (0-4, 5-9, 10-19, 20+ years) and not on WorkExp, because YearsCode also covers students and people who code outside work. | to confirm in group |
| 10 | KnowAgentDelegate: the 21 people who ticked "None of the above" together with tasks are kept. | to document in the axis |
| 11 | Counts always come from the data, never from the nonmissing column of the schema. | done |
| 12 | No 2025 comparison: the Knowledge block did not exist in 2025. | done |
| 13 | The four dashboard numbers use these exact answers: "Ask an AI agent" in Answers, "Often" + "Very often" in ContextFreq, "I trust it when I can easily verify the output" in AITrust, "Visit less for simple questions" in SOChange. They match the official results (69.9 %, 35.5 %, 48.0 %, 64.1 %). | done |
| 14 | Column names checked in the schema: OrgSize, AIUse, AITry, AIAdopt, KnowAgentTrust, KnowledgeSourceAI, AISat_1 to AISat_7 and PurchasePower all exist. AITUse, AITrv, AIAidopt and KnowledgeTrust were typos of the first architecture draft. | done |
| 15 | Wording of the message: "moved" suggests a change over time that a single survey can't show. Possible version: "AI did not fix the knowledge problem: developers still lack context, and now they also have to check what AI says." | open |
| 16 | The app only reads the columns it needs (listed in src/config.py, about 100 of 212). Each axis owner adds the columns of their axis there. | done |
