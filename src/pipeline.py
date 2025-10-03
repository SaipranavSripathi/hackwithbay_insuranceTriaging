import pathway as pw
from llm import get_triage_json
from parsing_utils import parse_markdown_fields

@pw.udf
def decode_markdown(doc_bytes):
    return doc_bytes.decode("utf-8")

@pw.udf
def extract_fields(md_text):
    fields = parse_markdown_fields(md_text)
    # The returned tuple should directly match your unpacked columns below
    return (
        fields["claim_id"],
        fields["queue"],
        fields["sev"],
        fields["amt"],
        fields["injury"],
        fields["police"],
        md_text
    )

def main():
    print("Reading markdown files")
    md_files = pw.io.fs.read("./parsed_doc/", format="binary")
    docs_table = md_files.select(
        doc_id=md_files.id,  # using 'doc_id' to avoid confusion with reserved 'id'
        decoded=decode_markdown(md_files.data)
    )

    # Correctly unpack extract_fields tuple
    # fields_table = docs_table.select(
    #     doc_id=docs_table.doc_id,
    #     claim_id, queue, sev, amt, injury, police, md_snippet = extract_fields(docs_table.decoded)
    # )

    fields_table = docs_table.select(
        doc_id=docs_table.doc_id,
        claim_id=extract_fields(docs_table.decoded)[0],
        queue=extract_fields(docs_table.decoded)[1],
        sev=extract_fields(docs_table.decoded)[2],
        amt=extract_fields(docs_table.decoded)[3],
        injury=extract_fields(docs_table.decoded)[4],
        police=extract_fields(docs_table.decoded)[5],
        md_snippet=extract_fields(docs_table.decoded)[6]
    )

    print("Calling Gemini LLM for triage JSON")
    scored_table = fields_table.select(
        doc_id=fields_table.doc_id,
        claim_id=fields_table.claim_id,
        queue=fields_table.queue,
        sev=fields_table.sev,
        amt=fields_table.amt,
        injury=fields_table.injury,
        police=fields_table.police,
        md_snippet=fields_table.md_snippet,
        triage_json=get_triage_json(
            fields_table.claim_id,
            fields_table.queue,
            fields_table.sev,
            fields_table.amt,
            fields_table.injury,
            fields_table.police,
            fields_table.md_snippet
        )
    )

    pw.io.jsonlines.write(scored_table, "severity_scored_docs.jsonl")

if __name__ == "__main__":
    main()
    pw.run()
