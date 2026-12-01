import re


def fixed_size_chunk(pages, chunk_size=1000, overlap=200):
    chunks = []

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]

            if chunk_text.strip():
                chunks.append({
                    "text": chunk_text,
                    "source": page["source"],
                    "page": page["page"],
                    "strategy": "fixed"
                })

            start += chunk_size - overlap

    return chunks


def heading_chunk(pages, max_chars=1200):
    chunks = []

    for page in pages:
        text = page["text"]
        lines = text.splitlines()

        sections = []
        current_section = []
        current_heading = "General Section"

        for line in lines:
            line = line.strip()

            if not line:
                continue

            # Heuristic for detecting headings
            is_heading = (
                len(line) < 100
                and (
                    line.isupper()
                    or re.match(r"^\d+(\.\d+)*\s+\S+", line)
                )
            )

            if is_heading:
                if current_section:
                    sections.append((current_heading, "\n".join(current_section)))

                current_heading = line
                current_section = []
            else:
                current_section.append(line)

        if current_section:
            sections.append((current_heading, "\n".join(current_section)))

        for heading, content in sections:
            paragraphs = content.split("\n")
            current_chunk = ""

            for paragraph in paragraphs:
                if len(current_chunk) + len(paragraph) > max_chars and current_chunk:
                    chunks.append({
                        "text": f"{heading}\n{current_chunk}",
                        "source": page["source"],
                        "page": page["page"],
                        "strategy": "heading"
                    })
                    current_chunk = paragraph
                else:
                    current_chunk += "\n" + paragraph

            if current_chunk.strip():
                chunks.append({
                    "text": f"{heading}\n{current_chunk}",
                    "source": page["source"],
                    "page": page["page"],
                    "strategy": "heading"
                })

    return chunks