#!/usr/bin/env python3
"""Generate an identified, separate Quarto title page from the manuscript YAML.
Usage: python make_title_page.py behaviour_change_correlation_viz_type.qmd
Then: quarto render title_page.qmd --to pdf
"""
from pathlib import Path
import sys
import re
import yaml

class QuartoLoader(yaml.SafeLoader):
    pass

def unknown(loader, tag_suffix, node):
    if isinstance(node, yaml.ScalarNode):
        return loader.construct_scalar(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    return loader.construct_mapping(node)
QuartoLoader.add_multi_constructor('!', unknown)

def escape(s):
    return str(s).replace('\\', r'\textbackslash{}').replace('&', r'\&').replace('%', r'\%').replace('_', r'\_').replace('#', r'\#')

def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else 'behaviour_change_correlation_viz_type.qmd')
    text = src.read_text(encoding='utf-8-sig')
    if not text.startswith('---\n'):
        raise SystemExit('Manuscript must start with YAML front matter.')
    yaml_text = text.split('\n---\n', 1)[0][4:]
    meta = yaml.load(yaml_text, Loader=QuartoLoader)
    authors = meta.get('author', [])
    affiliations = {a['id']: a for a in meta.get('affiliations', [])}
    if not authors:
        raise SystemExit('No author entries found in YAML.')
    lines = ['---', 'format:', '  pdf:', '    pdf-engine: pdflatex', '    geometry: margin=25mm', '    documentclass: article', '    fontsize: 11pt', '    colorlinks: true', 'title: ""', '---', '', '# Title page {.unnumbered}', '', f'**Manuscript title:** {meta.get("title", "")}  ', '', '## Authors {.unnumbered}', '']
    for a in authors:
        name = a.get('name', '')
        refs = [x.get('ref') for x in a.get('affiliations', []) if isinstance(x, dict)]
        orgs = []
        for ref in refs:
            aff = affiliations.get(ref, {})
            orgs.append(', '.join(str(aff.get(k, '')) for k in ['department', 'name'] if aff.get(k)))
        lines.append(f'**{name}**' + (' (corresponding author)' if a.get('attributes', {}).get('corresponding') else '') + '  ')
        if orgs: lines.append('; '.join(orgs) + '  ')
        if a.get('email'): lines.append('Email: ' + a['email'] + '  ')
        if a.get('orcid'): lines.append('ORCID: ' + a['orcid'] + '  ')
        lines.append('')
    lines += ['## Affiliations {.unnumbered}', '']
    for ref, aff in affiliations.items():
        fields = [aff.get(k) for k in ['department', 'name', 'address', 'city', 'postal-code', 'country']]
        lines.append(f'**{ref}:** ' + ', '.join(str(v) for v in fields if v) + '  ')
    lines += ['', '## Corresponding author {.unnumbered}', '']
    for a in authors:
        if a.get('attributes', {}).get('corresponding'):
            lines.append(f"{a.get('name', '')}  ")
            for item in a.get('affiliations', []):
                aff = affiliations.get(item.get('ref'), {})
                lines.append(', '.join(str(aff.get(k)) for k in ['department','name','address','city','postal-code','country'] if aff.get(k)) + '  ')
            lines.append(f"Email: {a.get('email', '')}  ")
    credit_match = re.search(r'(?m)^#{0,2}\s*CRediT authorship contribution statement[^\n]*\n(.*?)(?=\n(?:#{1,2}\s+|:::|Declaration of generative AI|Acknowledgements)|\Z)', text, re.S)
    credit = credit_match.group(1).strip() if credit_match else None
    lines += ['', '## CRediT authorship contribution statement {.unnumbered}', '',
      credit if credit else '**TO COMPLETE:** Copy the CRediT statement from the identified manuscript. This was not found automatically.', '',
      '## Funding and acknowledgements {.unnumbered}', '',
      'This research did not receive any specific grant from funding agencies in the public, commercial, or not-for-profit sectors.', '',
      '## Declaration of competing interests {.unnumbered}', '',
      '**TO COMPLETE BEFORE SUBMISSION:** Insert the verified competing-interest declaration for all authors. Do not submit with this placeholder.', '']
    out = src.with_name('title_page.qmd')
    out.write_text('\n'.join(lines), encoding='utf-8')
    print('Created', out)

if __name__ == '__main__':
    main()
