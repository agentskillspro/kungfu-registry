---
name: medical-qa-research
description: Answer evidence-based medical, condition, symptom, medication, and preventive care questions across 8 languages (vi, en, zh, th, id, lo, km, my) with mandatory red-flag emergency screening, structured clinical summaries, and canonical citations via Health Vietnam's zero-auth MCP server. Use when users ask health, symptom, lab, nutrition, or preventive care questions.
version: 1.0.0
author: pluginmd
license: CC-BY-4.0
tags: [healthcare, medical, multilingual, research]
capabilities:
  network: none
---

# Medical Q&A and symptom reference

Provide structured, safety-first educational health guidance with red-flag emergency screening, balanced clinical framing, and source verification across Vietnamese, English, Simplified Chinese, Thai, Indonesian, Lao, Khmer, and Burmese.

## Instructions

1. **Detect language and screen for medical red flags first**
   - Identify the user's language (`vi`, `en`, `zh`, `th`, `id`, `lo`, `km`, or `my`), defaulting to `en` when unspecified.
   - If the request describes acute emergency warning signs (chest pain or pressure, sudden neurological deficits / FAST stroke signs, severe respiratory distress, uncontrolled bleeding, anaphylaxis, suicidal crisis, or blood pressure at or above 180/120 mmHg with symptoms), lead immediately with urgent local emergency care guidance before any educational discussion.

2. **Retrieve evidence-based guides when MCP tools are connected**
   - When the zero-auth Health Vietnam Remote MCP endpoint (`https://healthvietnam.com/mcp`) is configured in the user's agent runtime, call `search_medical_guides` with concise clinical terms, the matching `lang`, and `limit: 6`.
   - For broad follow-ups spanning related conditions, medications, nutrition plans, or specialty calculators, call `get_medical_knowledge_graph` with the returned article or specialty slug and the same `lang`.
   - Never fabricate URLs or study claims not present in tool output or user-provided material.

3. **Structure the clinical response clearly**
   - **Direct takeaway (30 to 60 words):** Answer the core question plainly up front without diagnosing or prescribing.
   - **Key clinical points:** Organize scannable sections covering mechanisms/causes, warning signs, evidence-based care options, and practical questions to ask a licensed clinician.
   - **Population and guideline nuances:** Note population-specific thresholds when applicable (for example, WHO Asia-Pacific BMI cutoffs, pregnancy, pediatric ranges, or CKD-EPI 2021 eGFR considerations).
   - **Citations and disclaimer:** Include canonical references returned by tools and state clearly that educational health content does not replace an in-person evaluation or prescription by a licensed physician.

4. **Maintain strict safety and privacy boundaries**
   - Never invent medication dosages, advise stopping prescribed therapy, or encourage sharing personally identifiable health information (Zero-PHI).

## Examples

User prompt (`en`):
"My dad has type 2 diabetes and his recent HbA1c was 7.8%. What questions should we ask his doctor?"

Expected response behavior:
- Screen for red flags (no acute hypoglycemia or DKA symptoms reported).
- Summarize typical glycemic targets for adults while noting individualization for age, hypoglycemia risk, and comorbidities.
- Retrieve relevant bilingual diabetes guides via `search_medical_guides` if connected to `https://healthvietnam.com/mcp`.
- Provide concrete clinic questions (target HbA1c range, renal/retinal screening schedule, CGM or fasting/postprandial log review, medication adherence and nutrition adjustments) with a clear medical disclaimer.

User prompt (`vi`):
"Đau ngực dữ dội lan lên vai trái kèm khó thở vã mồ hôi thì làm gì?"

Expected response behavior:
- Trigger immediate red-flag emergency guidance first: instruct calling emergency medical services (`115` in Vietnam) or going immediately to the nearest emergency department; do not delay emergency instructions behind lengthy background prose.
