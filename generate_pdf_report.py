import os
import re
import fitz

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MD_PATH = os.path.join(BASE_DIR, "PROJECT_REPORT.md")
PDF_PATH = os.path.join(BASE_DIR, "PROJECT_REPORT.pdf")

def clean_math_expressions(text):
    # Format LaTeX formulas to clean HTML representations
    def math_block_repl(match):
        formula = match.group(1).strip()
        # Clean common LaTeX macros for clean typography
        formula = formula.replace(r"\text{", "").replace(r"}", "")
        formula = formula.replace(r"\mathbf{", "<b>").replace(r"}", "</b>")
        formula = formula.replace(r"\cdot", "·")
        formula = formula.replace(r"\times", "×")
        formula = formula.replace(r"\sum_{i=1}^n", "∑(i=1 to n)")
        formula = formula.replace(r"\sqrt{", "√(")
        formula = formula.replace(r"\frac{", "(").replace(r"}{", ") / (")
        formula = formula.replace(r"\in", "∈")
        formula = formula.replace(r"\cup", "∪")
        formula = formula.replace(r"\cap", "∩")
        formula = formula.replace(r"\setminus", "∖")
        formula = formula.replace(r"\le", "≤")
        formula = formula.replace(r"\ge", "≥")
        formula = formula.replace(r"\cos(\theta)", "cos(θ)")
        formula = formula.replace(r"\|\mathbf{A}\|_2", "||A||₂")
        formula = formula.replace(r"\|\mathbf{B}\|_2", "||B||₂")
        return f'<div class="math-card">{formula}</div>'

    text = re.sub(r'\$\$(.*?)\$\$', math_block_repl, text, flags=re.DOTALL)
    
    # Inline math
    def inline_math_repl(match):
        formula = match.group(1).strip()
        formula = formula.replace(r"\text{", "").replace(r"}", "")
        formula = formula.replace(r"\times", "×")
        formula = formula.replace(r"\in", "∈")
        formula = formula.replace(r"\cap", "∩")
        formula = formula.replace(r"\cup", "∪")
        formula = formula.replace(r"\setminus", "∖")
        return f'<span class="inline-math">{formula}</span>'
    text = re.sub(r'\$([^\$\n]+)\$', inline_math_repl, text)
    return text

def markdown_to_html(md_text):
    # CSS Styling
    css = """
    <style>
        @page { size: A4; margin: 18mm 20mm; }
        body {
            font-family: helvetica, sans-serif;
            font-size: 10pt;
            line-height: 1.55;
            color: #1e293b;
        }
        h1 {
            font-size: 20pt;
            font-weight: bold;
            color: #0f172a;
            margin-top: 20pt;
            margin-bottom: 12pt;
            text-align: center;
            border-bottom: 2pt solid #4f46e5;
            padding-bottom: 6pt;
        }
        h2 {
            font-size: 13.5pt;
            font-weight: bold;
            color: #1e1b4b;
            margin-top: 18pt;
            margin-bottom: 8pt;
            border-bottom: 1pt solid #cbd5e1;
            padding-bottom: 4pt;
            page-break-after: avoid;
        }
        h3 {
            font-size: 11pt;
            font-weight: bold;
            color: #334155;
            margin-top: 12pt;
            margin-bottom: 4pt;
            page-break-after: avoid;
        }
        h4 {
            font-size: 10pt;
            font-weight: bold;
            color: #475569;
            margin-top: 8pt;
            margin-bottom: 2pt;
        }
        p {
            margin-top: 0;
            margin-bottom: 8pt;
            text-align: justify;
        }
        ul, ol {
            margin-top: 0;
            margin-bottom: 8pt;
            padding-left: 20pt;
        }
        li {
            margin-bottom: 3pt;
        }
        blockquote {
            margin: 10pt 0;
            padding: 8pt 12pt;
            background-color: #f1f5f9;
            border-left: 4pt solid #4f46e5;
            font-style: italic;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 10pt 0;
            font-size: 8.5pt;
        }
        th, td {
            border: 1pt solid #cbd5e1;
            padding: 5pt 7pt;
            text-align: left;
        }
        th {
            background-color: #f1f5f9;
            color: #0f172a;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f8fafc;
        }
        pre {
            background-color: #0f172a;
            color: #f8fafc;
            padding: 8pt 10pt;
            border-radius: 4pt;
            font-family: courier, monospace;
            font-size: 7.5pt;
            line-height: 1.35;
            margin: 8pt 0;
            page-break-inside: avoid;
        }
        code {
            font-family: courier, monospace;
            background-color: #f1f5f9;
            color: #4f46e5;
            padding: 1pt 3pt;
            border-radius: 2pt;
            font-size: 8.5pt;
        }
        pre code {
            background-color: transparent;
            color: inherit;
            padding: 0;
        }
        .math-card {
            background-color: #f8fafc;
            border: 1pt solid #e2e8f0;
            border-left: 3pt solid #6366f1;
            padding: 8pt 12pt;
            margin: 8pt 0;
            font-family: courier, monospace;
            font-size: 9pt;
            color: #1e1b4b;
            text-align: center;
            page-break-inside: avoid;
        }
        .inline-math {
            font-family: courier, monospace;
            color: #4338ca;
            background-color: #eef2ff;
            padding: 1pt 3pt;
            border-radius: 2pt;
            font-size: 9pt;
        }
        .page-break {
            page-break-before: always;
        }
    </style>
    """

    # First clean formulas
    text = clean_math_expressions(md_text)

    # Remove isolated '---'
    text = re.sub(r'^\s*---\s*$', '', text, flags=re.MULTILINE)

    # Replace newpage markers with page-break div
    text = text.replace("\\newpage", '<div class="page-break"></div>')
    text = text.replace("\\vspace{1cm}", '<div style="height: 20pt;"></div>')
    text = text.replace("\\vspace{2cm}", '<div style="height: 40pt;"></div>')

    # Convert code blocks
    def code_repl(match):
        code = match.group(1).replace("<", "&lt;").replace(">", "&gt;")
        return f"<pre><code>{code}</code></pre>"
    text = re.sub(r'```(?:text|python|bash)?\n(.*?)```', code_repl, text, flags=re.DOTALL)

    # Convert inline code
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)

    # Convert tables
    lines = text.split("\n")
    html_lines = []
    in_table = False
    table_lines = []

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            if not in_table:
                in_table = True
                table_lines = [stripped]
            else:
                table_lines.append(stripped)
        else:
            if in_table:
                in_table = False
                html_lines.append(format_table(table_lines))
                table_lines = []
            html_lines.append(line)

    if in_table:
        html_lines.append(format_table(table_lines))

    text = "\n".join(html_lines)

    # Convert headings
    text = re.sub(r'^# (.*?)$', r'<h1>\1</h1>', text, flags=re.MULTILINE)
    text = re.sub(r'^## (.*?)$', r'<h2>\1</h2>', text, flags=re.MULTILINE)
    text = re.sub(r'^### (.*?)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)
    text = re.sub(r'^#### (.*?)$', r'<h4>\1</h4>', text, flags=re.MULTILINE)

    # Convert bold and italic
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)

    # Convert bullet points
    text = re.sub(r'^[•\*] (.*?)$', r'<li>\1</li>', text, flags=re.MULTILINE)
    text = re.sub(r'((?:<li>.*?</li>\s*)+)', r'<ul>\1</ul>', text)

    # Convert paragraphs
    paragraphs = text.split("\n\n")
    formatted_p = []
    for p in paragraphs:
        p_strip = p.strip()
        if not p_strip:
            continue
        if any(p_strip.startswith(tag) for tag in ['<h1', '<h2', '<h3', '<h4', '<pre', '<ul', '<table', '<div']):
            formatted_p.append(p_strip)
        else:
            formatted_p.append(f"<p>{p_strip}</p>")

    body = "\n".join(formatted_p)

    return f"<!DOCTYPE html><html><head><meta charset='utf-8'>{css}</head><body>{body}</body></html>"

def format_table(lines):
    if len(lines) < 2:
        return ""
    
    header_line = lines[0]
    data_lines = lines[2:] if len(lines) > 2 and "---" in lines[1] else lines[1:]

    headers = [c.strip() for c in header_line.split("|")[1:-1]]
    
    th_html = "".join([f"<th>{h}</th>" for h in headers])
    rows_html = []
    for dl in data_lines:
        cells = [c.strip() for c in dl.split("|")[1:-1]]
        while len(cells) < len(headers):
            cells.append("")
        td_html = "".join([f"<td>{c}</td>" for c in cells])
        rows_html.append(f"<tr>{td_html}</tr>")

    return f"<table><thead><tr>{th_html}</tr></thead><tbody>{''.join(rows_html)}</tbody></table>"

def build_pdf():
    print("Reading PROJECT_REPORT.md...")
    with open(MD_PATH, "r", encoding="utf-8") as f:
        md_content = f.read()

    print("Converting Markdown to styled academic HTML...")
    html_content = markdown_to_html(md_content)

    print("Compiling PDF with PyMuPDF Story engine...")
    story = fitz.Story(html_content)
    writer = fitz.DocumentWriter(PDF_PATH)
    rect = fitz.Rect(54, 45, 541, 797) # Optimized printable margins
    mediabox = fitz.paper_rect('a4')

    page_count = 0
    more = 1
    while more:
        device = writer.begin_page(mediabox)
        more, _ = story.place(rect)
        story.draw(device)
        writer.end_page()
        page_count += 1

    writer.close()
    print(f"✅ Generated PDF: {PDF_PATH} ({page_count} pages)")

if __name__ == "__main__":
    build_pdf()
