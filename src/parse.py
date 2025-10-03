from agentic_doc.parse import parse
from agentic_doc.config import ParseConfig

def landingai_parse(input_path, output_path, api_key):
    config = ParseConfig(api_key=api_key)
    with open(input_path, 'rb') as f:
        parsed_md = parse(f.read(), config=config)
    with open(output_path, 'w') as out:
        # Extract string from each ParsedDocument object
        if isinstance(parsed_md, list):
            out.write('\n\n'.join(
                getattr(chunk, 'content', str(chunk)) for chunk in parsed_md
            ))
        else:
            # Also try to extract .content if present
            out.write(getattr(parsed_md, 'content', str(parsed_md)))

if __name__ == "__main__":
    import sys, os
    if len(sys.argv) != 4:
        print("Usage: python src/landingai_parse.py <input_file> <output_md_file> <API_KEY>")
    else:
        landingai_parse(sys.argv[1], sys.argv[2], sys.argv[3])
