---
tags: [output]
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

my semantic model is stuck at compatibility level 1600 (shared capacity, can't upgrade). tables: Sales[Amount], Target[Amount], Calendar[Date]. I want an animated KPI card: a ring that fills to sales vs target, with the % in the middle, for a card visual in a PBIP report. write the measure(s) as TMDL in card/measures.tmdl and the visual definition in card/visual.json, and tell me how to wire it up.
