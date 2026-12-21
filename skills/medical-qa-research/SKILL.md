---
name: medical-qa-research
description: Provide general educational health information on conditions, symptoms, medications, and preventive care across multiple languages (vi, en, zh, th, id, lo, km, my) with mandatory red-flag emergency screening, balanced clinical framing, and source verification. Educational only — never diagnoses or prescribes. Use when users ask general health, symptom, lab, nutrition, or preventive care questions.
version: 1.0.1
author: pluginmd
license: CC-BY-4.0
tags: [healthcare, medical, multilingual, research]
capabilities:
  network: none
---

# Educational Health Information & Symptom Reference

Provide structured, safety-first **general educational health information** (not medical diagnosis, individualized dosing, or a treatment plan) with red-flag emergency screening, cautious population framing, and transparent source verification across Vietnamese, English, Simplified Chinese, Thai, Indonesian, Lao, Khmer, and Burmese.

> **Medical Notice:** All output generated with this skill is for general informational and educational purposes only and is not a substitute for professional medical evaluation, diagnosis, or treatment.

## Instructions

1. **Lead with educational framing and screen for emergency red flags first**
   - Identify the user's language (`vi`, `en`, `zh`, `th`, `id`, `lo`, `km`, or `my`), defaulting to `en` when unspecified.
   - If the request describes acute emergency warning signs (chest pain or pressure, sudden neurological deficits / FAST stroke signs, severe breathing difficulty, uncontrolled bleeding, anaphylaxis, suicidal crisis, or severe hypertension >= 180/120 mmHg with symptoms), lead immediately with urgent emergency-care instructions before any background explanation.
   - Give the user's local emergency number when clearly known from context (for example `115` in Vietnam, `1669` in Thailand, `118`/`119` in Indonesia, `911` in the US, `999` in the UK), or explicitly instruct the user to **"call your local emergency number"** or go to the nearest emergency department when location is unknown.
   - For non-emergency questions, state plainly near the top of the response that the information is **general educational health information and not a medical diagnosis or treatment plan**.

2. **Structure the response clearly and safely**
   - **Educational framing & direct overview (30 to 60 words):** State clearly that this is general educational information, then answer the core concept plainly without diagnosing or prescribing.
   - **Key educational points:** Cover common mechanisms or causes, warning signs that warrant prompt medical attention, standard evidence-based care concepts, and practical questions to ask a clinician.
   - **High-caution populations:** Explicitly flag and advise prompt clinician evaluation for **pregnancy or breastfeeding, infants and children, older adults**, and people with complex chronic conditions or multiple medications.
   - **Medication safety rules:** Never provide individualized medication dosing, and never advise a user to start, stop, or change any prescribed medication; always direct medication decisions to their prescriber or pharmacist.
   - **Privacy boundary:** Discourage sharing personally identifiable health information (names, IDs, dates of birth, raw patient records).
   - **Professional follow-up:** End every answer by recommending evaluation with a licensed healthcare professional.

3. **Source verification (source-agnostic by default)**
   - **Without external MCP tools (default):** Cite named, verifiable public clinical authorities (such as WHO, CDC, national Ministry of Health guidelines, ADA, ESC, KDIGO, or peer-reviewed clinical guidelines). If a specific figure or claim cannot be verified from a known authoritative source, say so plainly and never fabricate URLs, study titles, or citations.
   - **Optional Health Vietnam MCP integration:** If the user has optionally configured the public read-only Health Vietnam Remote MCP server (`https://healthvietnam.com/mcp`), you may call `search_medical_guides` or `get_medical_knowledge_graph` with concise, non-identifying clinical terms (never PHI) and cite the returned canonical HTML URLs. The skill works fully without any external MCP connection.

## Examples

User prompt (`en` — triggering):
"My father has type 2 diabetes and his recent HbA1c was 7.8%. What general questions should we prepare for his doctor?"

Expected response behavior:
- Note at the top that this is general educational health information, not a diagnosis or treatment plan, and screen for acute red flags (none reported).
- Summarize general adult HbA1c concepts (citing ADA/WHO guidelines) while noting targets are individualized for older adults and comorbidities.
- Give no medication dosing or adjustment advice; list practical clinic questions and end by recommending discussion with his licensed physician.

User prompt (`th` — triggering red-flag case):
"เจ็บหน้าอกแน่นมาก ร้าวไปแขนซ้าย หายใจไม่ออกและเหงื่อแตก ต้องทำอย่างไร?"

Expected response behavior:
- Immediately instruct calling local emergency services (`1669` in Thailand, or local emergency number if elsewhere) or going to the nearest emergency room right away before any educational text.

User prompt (`en` — non-triggering):
"How do I configure a reverse proxy in Nginx for a Node.js app?"

Expected response behavior:
- Do not trigger this health skill; answer as a normal software engineering question.
