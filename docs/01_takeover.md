# Step 1: Take over

Overview of our initial analysis of the 2026 survey, documentation and results.

The source code and plots are available in the notebook [notebooks/01_takeover_2026.ipynb](../notebooks/01_takeover_2026.ipynb).

## The survey

Data from the Stack Overflow Developer Survey 2026. Available at StackExchange/Survey/packages/archive/2026. Two files: survey_results_public.csv (the answers, about 120 MB using Git LFS) and survey_results_schema.csv (the questions). These are not committed but downloaded by the project.

The survey period was from 23 June to 5 August 2026. Stack Overflow collected 39,266 responses, of which 30,903 are considered valid (only those are included in the public file). The survey was taken in 169 countries. No weighting.

Participants were recruited via stackoverflow.com, the Stack Overflow blog and a mailing list that participants subscribed to. Therefore, these are voluntary participants and mainly members of the Stack Overflow community (e.g. 86 % are men (n = 21,149)). That's why we always refer to "x % of the respondents who answered" and not "x % of developers".

The license for the data is ODbL 1.0 and for the content DbCL 1.0.

The official results are presented in five chapters: Work, AI, Technology, Community and Knowledge. The latter is new this year and is the basis for our topic.

In order to be sure that we interpret the data in the same way as Stack Overflow does, we recalculated some of the official statistics. E.g. "I trust it when I can easily verify the output" in AITrust yields 48.0 % of 14,304, which matches the official result. Hence, the official website uses "people who answered the question" as the denominator, and we follow suit.

## Encoding of answers

Single-choice questions are encoded as one string per cell. Multi-select questions are encoded as one string containing the options separated by ;, which we then split and match against the exact option (not a substring, since some options include other ones). Matrix questions are encoded as separate columns for each row (e.g. KnowledgeAcc_1 to _15 or AIImpact_1 to _7).

A missing value indicates that the respondent did not answer the question or was not presented with it. It does not indicate "none". If there was a specific "none" option in the questionnaire, it shows up as an answer, e.g. "None of the above" in AIToken.

## Who was asked what

This section is very important since it defines the basis of all calculations.

The response rate decreases during the questionnaire. For the first questions, there were responses from everyone (30,903), about 17k for the AI block and about 12k to 14k for the Knowledge block. 65.5 % of those who responded said they felt the questionnaire was too long. Therefore, we have more engaged people answering the latter parts of the questionnaire, which we will mention in the dashboard.

There are also dependencies between questions:

| What we found | What it means for us |
|---|---|
| The variables KnowledgeAcc_k, KnowledgeTime_k and KnowledgeSource_k are only present for the sources chosen in KnowledgeQ. No exception was observed. | The population base of the rating is the population using this source. |
| Fewer than 100 out of the 3,003 non-AI users answered AITrust, AIComplex, AISentiment, AIWorkNext, AIImpact_*, AISat_* and AIRetain. | These questions will be considered as "AI users only". |
| Also, around 1,500 to 2,000 non-users answered Disruption, KnowAgentTrust, KnowledgeSourceAI, AIUse, AITry, AIAdopt, AIToken, ContextFreq, KnowledgeA and JobSat. | For these questions, we can make a comparison between AI users and non-users. |
| JobSatComplacent was presented only to those who had given a value of 7 or 8 in JobSat, corresponding to the "complacent" category in the official results. | The base of this question is those who answered 7 or 8. |
| JobSat was answered mostly by employed people (14,973) and freelancers (3,260). | Job-related questions refer to people who work. |

## Data quality

Some variables require some processing prior to being used in the application:

- The variables AIToolCount (up to 10^15) and ToolCount (up to 10,000) contain clearly incorrect values. They will be capped and medians will be displayed.
- The variable KnowledgeA (number of hours per week dedicated to searching for information) has a median of 8, a 99th percentile of 40 and a max of 100. The median will be used and the caption will indicate the capping.
- The variables YearsCode and WorkExp reach 100, so we will cap them at 60 before building experience categories.
- The schema file is not properly UTF-8 encoded, so we load it with encoding="utf-8-sig", encoding_errors="replace".
- The nonmissing field in the schema file may differ slightly from the real data, such as 10,926 vs 10,877 for AIDaily. We will always take the count from the actual data.

## Groups of interest for a French sponsor

| Group | Number of answers on our main questions |
|---|---|
| France | around 450 to 680 |
| Government (industry) | around 450 to 730 |
| Banking + Fintech | around 1,240 to 1,970 |

That is sufficient to be able to filter by one of those groups, but not to combine with other filters. Therefore, we decided to hide the results if they were computed from fewer than 50 people.

## And 2025?

There is no Knowledge chapter and no question about context, delegation or management of AI in the 2025 survey. Thus, we will not make any comparison with 2025 on this topic.
