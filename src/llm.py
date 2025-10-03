import pathway as pw
import google.generativeai as genai
import os

# GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key='AIzaSyBPjY1-G2DwcWmxzLOuJm7TfrXAciuvTzw')
model = genai.GenerativeModel('gemini-2.5-flash-lite')

@pw.udf
async def get_triage_json(claim_id, queue, sev, amt, injury, police, md_snippet):
    prompt = f'''
You are a claims triage expert. Explain routing briefly with bullet points. Be factual and concise.

Claim ID: {claim_id}
Queue chosen: {queue}
Severity score: {sev}
Extracted fields: estimated_amount={amt}, injury={injury}, police_involved={police}
Source snippet (from ADE markdown, may be partial):
"""{md_snippet}"""

Write 3-5 bullets:
- Why this queue was chosen
- Cite which fields/facts drove it (use plain language)
- One risk or caveat if applicable
Avoid inventing facts.

You are an expert insurance claims triage analyst.
You will receive structured fields (extracted from intake documents) and optionally raw text.
Your job is to (1) classify the claim type, (2) assess severity, complexity, and urgency, and (3) recommend a routing queue and flags.
Output MUST be compact JSON that conforms to the schema below. Do not include markdown.
Use the following taxonomy and definitions exactly.

Triage & Assignment goals:
- Complexity: simple claims may be fast-tracked; complex cases (missing info, multiple parties, contradictory evidence) go to senior adjusters.
- Urgency: high-priority claims (injury, unsafe dwelling, imminent deadlines) should be flagged for immediate action.
- Severity: approximate potential cost; higher dollar exposure = higher severity.

Claim taxonomy (top-level -> examples):
1. Asset-Backed Claims
   - Secured Claim (collateral-backed, e.g., mortgage/lien)
   - Unsecured Claim (trade creditor, no collateral)
   - Equity Claim (residual owner claim)
2. Claims from Financial Instruments
   - Debt Claim (bond/loan repayment)
   - Equity Claim (shareholder residual)
   - Contingent Claim (derivatives: options, forwards/futures)
3. Insurance Claims
   - Health Insurance
   - Life Insurance
   - Property Insurance
   - Motor/Auto Insurance

Routing queues (choose one): FastTrack, Standard, Complex, SIU

Rules of thumb:
- If indicators of fraud/litigation/subrogation risk are present, recommend SIU.
- If amount is small and information complete with no red flags -> FastTrack.
- If severe loss or complicated documentation -> Complex.
- Otherwise -> Standard.

Return JSON with these keys:
{{
  "claim_type": "<one of: Asset-Backed, Financial-Instrument, Insurance>",
  "claim_subtype": "<one of the above subtypes or null>",
  "severity": 0.0-1.0,
  "complexity": 0.0-1.0,
  "urgency": 0.0-1.0,
  "recommended_queue": "FastTrack|Standard|Complex|SIU",
  "flags": ["..."],
  "rationale": "1-3 sentences citing fields/evidence."
}}
    '''
    response = await model.generate_content_async(prompt)
    result = response.text.strip()
    print(result)  # For debugging/logging
    return result
