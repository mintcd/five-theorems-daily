"""Turn the course's restricted Markdown into a PreTeXt book and an HTML edition."""
import argparse
import datetime as dt
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
START = dt.date(2026, 11, 18)
FIELDS = ["Statement", "Idea", "Proof", "Example", "Limit", "Check"]
REPO = "https://github.com/mintcd/five-theorems-daily"
TOKEN = re.compile(r'\$\$(.+?)\$\$|\$([^$]+)\$|\[([^\]]+)\]\((https?://[^\s]+?)\)(?=[\s.,;)]|$)|\*\*?([^*]+)\*\*?', re.S)
heading = re.compile(r"^## (.+)$", re.M)
field = re.compile(r"^\*\*(Statement|Idea|Proof|Example|Limit|Check)\.\*\*\s*", re.M)
S = ET.SubElement


def prose(s):
    """Turn TeX-style separators in names and ranges into en dashes."""
    return re.sub(r'(?<=[\w)])--(?=[\w(])', '–', s)


def text(parent, raw):
    def plain(s):
        if not s:
            return
        if '$' in s:
            raise ValueError(f'Unmatched math delimiter in {s[:130]!r}')
        s = prose(s)
        if len(parent):
            parent[-1].tail = (parent[-1].tail or "") + s
        else:
            parent.text = (parent.text or "") + s

    last = 0
    for m in TOKEN.finditer(raw):
        plain(raw[last:m.start()])
        display, inline, caption, href, bold = m.groups()
        if display or inline:
            formula = (display or inline).strip()
            if "$" in formula:
                raise ValueError(f"Bad math in {formula[:100]}")
            S(parent, 'md' if display else 'm', {'number':'no'} if display else {}).text = formula
        elif href:
            S(parent, 'url', href=href).text = prose(caption)
        else:
            S(parent, 'em').text = prose(bold)
        last = m.end()
    plain(raw[last:])


def paragraphs(parent, body, label=None):
    if not body.strip():
        raise ValueError('Missing paragraph content')
    for index, chunk in enumerate(re.split(r'\n\s*\n', body.strip())):
        para = S(parent, 'p')
        if not index and label:
            S(para, 'em').text = label
            para[0].tail = " "
        text(para, chunk.strip())


def convert(book, path):
    n = int(path.stem)
    key = f'lesson-{n:02d}'
    raw = path.read_text(encoding="utf-8").strip().translate(
        str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"'}))
    first, rest = raw.split('\n', 1)
    if not first.startswith("# ") or len(first) < 4:
        raise ValueError(f"{path} lacks a book title")
    title = prose(first[2:].strip())
    parts = heading.split(rest)
    if len(parts) != 13 or parts[-2].strip() != "References":
        raise ValueError(f"{path} requires five sections and references, got {parts[1::2]}")
    ch = S(book, 'chapter', {'xml:id': key})
    text(S(ch, 'title'), title)
    intro = S(ch, 'introduction')
    date = START + dt.timedelta(days=n-1)
    S(S(intro, 'p'), 'em').text = date.strftime('%d %B %Y')
    paragraphs(intro, parts[0])
    topics = []
    for j in range(1, 6):
        topic = prose(parts[2*j - 1].strip())
        topics.append(topic)
        items = field.split(parts[2*j])
        if items[0].strip() or items[1::2] != FIELDS:
            raise ValueError(f"{path} section {j} needs {FIELDS}, got {items[1::2]}")
        statement, idea, proof, example, limit, check = items[2::2]
        sec = S(ch, 'section', {'xml:id': f'result-{n}-{j}'})
        text(S(sec, 'title'), topic)
        thm = S(sec, 'theorem')
        paragraphs(S(thm, 'statement'), statement)
        pr = S(thm, 'proof')
        paragraphs(pr, idea, 'Proof idea.')
        paragraphs(pr, proof, 'Argument.')
        paragraphs(sec, example, 'Example.')
        paragraphs(sec, limit, 'Scope.')
        ex = S(sec, 'exercise', {'xml:id': f'check-{n}-{j}'})
        paragraphs(S(ex, 'statement'), check)
    refs = S(ch, 'conclusion', {'xml:id': f'sources-{n}'})
    S(S(refs, 'p'), 'em').text = 'References'
    paragraphs(refs, parts[-1])
    return dict(n=n, title=title, date=date.isoformat(), topics=topics, url=key+'.html')


def assemble():
    paths = sorted((ROOT/'lessons').glob('*.md'), key=lambda p: int(p.stem))
    if not paths or [int(p.stem) for p in paths] != list(range(1, len(paths)+1)):
        raise ValueError('Lesson files must be consecutive, starting at 01.md')
    root = ET.Element('pretext', {'xml:lang':'en-US'})
    S(root, 'docinfo')
    book = S(root, 'book', {'xml:id':'five-theorems'})
    S(book, 'title').text = 'Five Theorems of the Day'
    S(book, 'subtitle').text = 'Mathematics for average-case analysis of algorithms'
    front = S(book, 'frontmatter', {'xml:id':'start'})
    S(front, 'bibinfo')
    S(S(front, 'titlepage'), 'titlepage-items')
    preface = S(front, 'preface', {'xml:id':'reading'})
    S(preface, 'title').text = 'How to use this book'
    paragraphs(preface, 'Start with one result. Read the statement, cover the argument and try to reconstruct it from the proof idea. Compare proofs, then try the check without consulting the example. Each lesson contains five such units.\n\nThe first 33 chapters are an edited reconstruction of the course given from 18 November to 20 December 2026. They preserve the lesson sequence and check topics. Some arguments and examples have been rewritten from the surviving records. For source files and corrections see the [course repository]('+REPO+').')
    catalog = [convert(book, p) for p in paths]
    output = ROOT/'source'
    output.mkdir(exist_ok=True)
    rendered = ET.tostring(root, encoding='unicode')
    (output/'main.ptx').write_text(rendered.replace('–','<ndash/>').replace('—','<mdash/>').replace('</chapter>', '</chapter>\n'),encoding='utf-8')
    print(f'{len(catalog)} chapters, {len(catalog)*5} results and checks')
    return catalog


def publish(catalog):
    folder = ROOT/'output/web'
    # Reuse PreTeXt's section text so the study index also finds words in proofs
    # and exercises. It can still run without the JavaScript libraries on the CDN.
    search_path = folder/'lunr-pretext-search-index.js'
    search = search_path.read_text(encoding="utf-8")
    docs, _ = json.JSONDecoder().raw_decode(search.split('var ptx_lunr_docs = ', 1)[1])
    sections = {d['id']: d['body'] for d in docs if d['id'].startswith('result-')}
    extension = (ROOT/'theme/search.js').read_text(encoding="utf-8")
    search_path.write_text(search + ';\n' + extension, encoding="utf-8")
    for chapter in catalog:
        chapter['bodies'] = [sections[f'result-{chapter["n"]}-{j}'] for j in range(1,6)]
        path = folder/chapter["url"]
        body = path.read_text(encoding="utf-8")
        if 'id="ptx-search-button"' not in body or 'pretext-read-aloud.js' in body:
            raise ValueError(f'{path} has unexpected reader controls')
        for j in range(1,6):
            for anchor in ('result', 'check'):
                if f'id="{anchor}-{chapter["n"]}-{j}"' not in body:
                    raise ValueError(f'{path} missing {anchor} {j}')
        # A visible way back to the study index, even without JavaScript.
        body = body.replace('<main class="ptx-main">', '<main class="ptx-main"><div style="padding:1rem 1.2rem 0;margin:auto;max-width:740px"><a href="./index.html">← Study index</a></div>',1)
        body = body.replace('</body>', '<script src="reading.js" defer></script></body>')
        path.write_text(body, encoding="utf-8")
    bundle = json.dumps(catalog,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    listing = ''.join(f'<li><a href="{c["url"]}">{html.escape(c["title"])}</a></li>' for c in catalog)
    template = (ROOT/'theme/index.html').read_text(encoding="utf-8")
    (folder/'index.html').write_text(template.replace('@@DATA@@',bundle).replace('@@LIST@@',listing),encoding="utf-8")
    shutil.copyfile(ROOT/'theme/reading.js', folder/'reading.js')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-only', action='store_true')
    args = parser.parse_args()
    chapters = assemble()
    if not args.source_only:
        # PreTeXt 2.59 bundles its offline manifest under the longer name.
        from pretext import resources
        cache = resources.resource_base_path() / 'rs_cache'
        if (cache/'runestone_services.xml').is_file() and not (cache/'rs_services.xml').exists():
            shutil.copyfile(cache/'runestone_services.xml', cache/'rs_services.xml')
        subprocess.run([sys.executable,'-m','pretext','build','web'], cwd=ROOT,check=True)
        publish(chapters)
