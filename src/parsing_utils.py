import re

def parse_markdown_fields(md_text):
    claim_id = re.search(r"Claim ID: ?(.+)", md_text)
    queue = re.search(r"Queue chosen: ?(.+)", md_text)
    sev = re.search(r"Severity score: ?(.+)", md_text)
    amt = re.search(r"estimated_amount=([0-9.]+)", md_text)
    injury = re.search(r"injury=([^\s,;]+)", md_text)
    police = re.search(r"police_involved=([^\s,;]+)", md_text)
    return {
        "claim_id": claim_id.group(1).strip() if claim_id else "",
        "queue": queue.group(1).strip() if queue else "",
        "sev": sev.group(1).strip() if sev else "",
        "amt": amt.group(1).strip() if amt else "",
        "injury": injury.group(1).strip() if injury else "",
        "police": police.group(1).strip() if police else "",
    }
