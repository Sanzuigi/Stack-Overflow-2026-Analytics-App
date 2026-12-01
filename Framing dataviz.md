# Framing

Our theme is AI. We use the Stack Overflow Developer Survey 2026.

## 1. Our sponsor

We chose the **DINUM**. It is the French state's digital team and it builds AI tools for the public administration.

What the sponsor needs to decide: where to put effort so that AI tools really help developers find and trust the knowledge they need at work. For example better documentation, what context we give to AI agents, and how people check AI answers.

We chose them because our subject is knowledge at work, and the DINUM has to give AI tools to a lot of teams while keeping the answers easy to check.

One thing to remember: the "Government" group in the survey comes from all over the world, not only France. So we can use it as a reference, but we will not say it shows French civil servants.

## 2. Our message

**AI did not fix the knowledge problem for developers. It moved it, from finding answers to giving context and checking what the AI says.**

The survey is a one-time survey and people answered because they wanted to. So we cannot say that AI caused something. We write "respondents say" and we only say that the data goes in the same direction as our message.

### How we will test our own message

Two questions were answered by AI users and by people who do not use AI: ContextFreq (how often you find important context too late) and KnowledgeA (hours per week spent looking for information).

We compare the two groups on these questions.
- If AI users find context too late as often as the others (or more often), our message holds.
- If AI users say it happens a lot less, our message is weaker and we will write it in the app.

## 3. Population

- Who: people who answered an online survey on their own (volunteers)
- Year: 2026 only
- Scope: everybody, with a switch World / France
- Total: 30,903 respondents. From France: 794.
- Minimum n: 50. Under 50 we hide the number.
- AI user: someone who answered AISelect and did not choose "I don’t use AI tools"

Under each figure we write who, which year and the n of that question. The n changes a lot between questions, so we never show only the total.

## 4. The five axes

## 4. The five axes

Axis | Question for the sponsor | Filters | Owner |
|---|---|---|---|---|
| 1 | The people | Who has the most trouble finding the knowledge they need? | role, experience, company size, industry, individual contributor or manager, World / France | Sirine |
| 2 | The sources | Where does work knowledge come from and which sources do people trust? | choose a source, switch between accurate / recent / traceable | Matthieu |
| 3 | AI as a source | Can we trust AI as a source and what do people check before using an answer? | heavy or light AI users, type of AI tool, experience | Mathis |
| 4 | The organisation | How do companies give, control and pay for AI? Who decides what the AI sees? | company size, industry, budget trend | Roy |
| 5 | The work itself | Is work really better with AI? Satisfaction, how easy it is, and which tasks AI helps | choose a task, AI users or non-users | Tanguy |

The columns used by each axis are listed in `docs/decisions.md`.
What we found in the takeover and what it changes:
- Axis 3: almost only AI users answered AITrust, AIComplex and AIWorkNext. So here we compare heavy users with light users, not users with non-users. Disruption was seen by both groups.
- Axis 5: AI Impact_is only for AI users. We can compare users and non-users on JobSat, JobEase and JobDifficulty, but we still need to check it for each one.
- Axis 2: a person only rates a source if they use it, so the n is not the same for every source.
- Axis 4: AIRetain is only for AI users. AIUse and KnowAgentTrust were seen by both groups.

In France we have around 450 to 680 respondents per question. So France is a switch for the whole page, and we do not add other filters on top without showing the n.

## 5. Main dashboard

We show four numbers. Each one is computed from the data and shows its n.
1. people who ask an AI agent to find answers 
2. people who often or very often find context too late 
3. people who trust AI only when they can check it
4. people who visit Stack Overflow less for simple questions

### Mockup of the main page

```
+--------------------------------------------------------------+
| AI did not fix the knowledge problem, it moved it            |
+----------------+----------------+----------------+-----------+
| Ask an AI      | Context found  | Trust AI only  | Visit SO  |
| agent          | too late       | if checked     | less      |
| xx %           | xx %           | xx %           | xx %      |
| n = ____       | n = ____       | n = ____       | n = ____  |
+----------------+----------------+----------------+-----------+
| Chart: where people look for answers                         |
+--------------------------------------------------------------+
| Volunteers · 2026 · n = ____ (France: n = ____)              |
| Not the share of all developers.                             |
+--------------------------------------------------------------+
Sidebar: World / France, role, experience, company size
```

### Mockup of an axis page

```
Title and question for the sponsor
Sidebar: common filters + filters of this axis
+--------------------------------------------------------------+
| Main chart (the reader chooses the source, task, group...)   |
| Caption: who · year · n                                      |
+--------------------------------------------------------------+
| Comparison between groups (n of each group shown)            |
| Numbers with n < 50 are hidden                               |
+--------------------------------------------------------------+
| What this shows and what it can not show                     |
+--------------------------------------------------------------+
```

## 6. Limits we will write in the app

- The respondents are volunteers. The numbers are about them, not about all developers.
- It is one survey at one moment. We can see links between answers, but not causes, and we can not see changes over time.
- Each question has its own n. Small groups are hidden.
- We do not compare with 2025 because the Knowledge block did not exist then.
