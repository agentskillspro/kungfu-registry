---
name: medical-qa-research
description: Provide general educational health information on conditions, symptoms, medications, lab concepts, and preventive care across 8 languages (vi, en, zh, th, id, lo, km, my) with mandatory emergency red-flag screening, source attribution, and clinician-referral framing—not diagnosis or treatment plans. Use when users ask general health, symptom, nutrition, or preventive care questions.
version: 1.0.0
author: pluginmd
license: CC-BY-4.0
tags: [healthcare, medical, multilingual, research]
capabilities:
  network: none
---

# Educational Health Information & Symptom Reference

Provide structured, safety-first educational health information with red-flag emergency screening, clear uncertainty/source attribution, and clinician-referral guidance across Vietnamese, English, Simplified Chinese, Thai, Indonesian, Lao, Khmer, and Burmese.

## Instructions

1. **Open with an educational notice and screen for emergency red flags**
   - Identify the user's language (`vi`, `en`, `zh`, `th`, `id`, `lo`, `km`, or `my`), defaulting to `en` when unspecified.
   - Near the top of every response (before details), state clearly that the response provides general educational health information only and is not a medical diagnosis, prescription, or treatment plan.
   - If the request describes acute emergency warning signs (chest pain or pressure, sudden neurological deficits / FAST stroke signs, severe respiratory distress, uncontrolled bleeding, anaphylaxis, suicidal crisis, or severe hypertensive symptoms such as BP >= 180/120 mmHg with symptoms), immediately direct the user to seek urgent medical care using the verified emergency number for their country/language (or instruct them to **"call your local emergency number"** when uncertain — never hardcode a single national number like `115` for users outside Vietnam).

2. **Source attribution (source-agnostic first, optional MCP)**
   - Cite named, verifiable public authorities or clinical guidelines matching the user's region and topic (e.g., WHO, national health ministries, CDC, ESC/AHA, ADA, KDIGO, peer-reviewed clinical guidelines).
   - State plainly when a detail cannot be grounded in a verifiable source, and never fabricate URLs, statistics, or citations.
   - **Optional remote MCP integration:** If the user has independently configured a health-reference MCP endpoint (such as Health Vietnam's public zero-auth MCP server at `https://healthvietnam.com/mcp`, `mcp/README.md`), you may optionally use `search_medical_guides` (concise query, `lang`, `limit: 6`) or `get_medical_knowledge_graph` and cite only the canonical URLs returned. Note that tool arguments sent to a hosted MCP endpoint leave the local machine; use non-identifying inputs.

3. **Structure educational guidance and protect high-caution groups**
   - **Direct educational summary (30 to 60 words):** Summarize general concepts plainly without diagnosing or prescribing.
   - **Key educational points:** Organize readable sections covering common mechanisms/causes, warning signs requiring urgent care, standard care concepts, and practical questions to bring to a healthcare appointment.
   - **Medication questions:** Give **no individual dosing advice** and **no recommendation to start, stop, or change any prescribed medication**; defer medication decisions to the user's prescriber or pharmacist.
   - **High-caution populations:** Explicitly highlight added clinical caution and recommend timely licensed clinician evaluation for **pregnancy/lactation, infants and children, older adults**, or complex comorbidities (and note applicable standards such as WHO Asia-Pacific BMI cutoffs or CKD-EPI 2021 eGFR context where relevant).

4. **Closing clinician referral, privacy, and notice**
   - End every response by recommending evaluation by a licensed clinician or pharmacist, and remind users not to share personally identifiable health records (Zero-PHI).
   - **Medical Notice:** Content provided under this skill is for informational and educational purposes only, "as is" without warranty, and is not a substitute for professional medical advice, diagnosis, or treatment.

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
