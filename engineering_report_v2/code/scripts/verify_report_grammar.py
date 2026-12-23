#!/usr/bin/env python3
"""
Automated Grammatical, Typographical, and Dialect Auditor for Academic Reports
Performs comprehensive multi-layer linguistic verification on Markdown reports:
1. American vs. British English dialect consistency (en-GB enforcement)
2. Repeated word detection (e.g. 'the the', 'in in')
3. Indefinite article agreement ('a' vs 'an') with phonetic acronym awareness
4. Delimiter balancing (parentheses, brackets, braces, quotation marks)
5. Spacing and typographic anomaly checks (spaces before punctuation, double spaces)
6. Hunspell en_GB dictionary spell-checking with domain-specific whitelist
"""

import os
import re
import subprocess
import sys
from pathlib import Path

# Acronyms and phonetic exceptions for article agreement
VOWEL_SOUND_ACRONYMS = {
    "nwp", "msg", "rgb", "mse", "mae", "rmse", "hrit", "8-frame", "18-hour", 
    "hour", "hourly", "nvidia", "ssim"
}
CONSONANT_SOUND_VOWEL_LETTERS = {
    "eumetcast", "eumetsat", "european", "unit", "unique", "universal", "user", "one"
}

US_TO_GB_PATTERNS = {
    r"\bparameteriz(e|ed|es|ing|ation)\b": "parameteris\\1",
    r"\binitializ(e|ed|es|ing|ation)\b": "initialis\\1",
    r"\borganiz(e|ed|es|ing|ation)\b": "organis\\1",
    r"\bnormaliz(e|ed|es|ing|ation)\b": "normalis\\1",
    r"\boptimiz(e|ed|es|ing|ation)\b": "optimis\\1",
    r"\bprioritiz(e|ed|es|ing|ation)\b": "prioritis\\1",
    r"\bpenaliz(e|ed|es|ing|ation)\b": "penalis\\1",
    r"\bvisualiz(e|ed|es|ing|ation)\b": "visualis\\1",
    r"\bcharacteriz(e|ed|es|ing|ation)\b": "characteris\\1",
    r"\bharmoniz(e|ed|es|ing|ation)\b": "harmonis\\1",
    r"\brecogniz(e|ed|es|ing|ation)\b": "recognis\\1",
    r"\bcolor(s|ed|ing|ful)?\b": "colour\\1",
    r"\bbehavior(s|al)?\b": "behaviour\\1",
    r"\bcenter(s|ed|ing)?\b": "centre\\1",
    r"\bgray\b": "grey",
    r"\bdefense\b": "defence",
    r"\bcanceled\b": "cancelled",
    r"\bcanceling\b": "cancelling",
    r"\bmodeled\b": "modelled",
    r"\bmodeling\b": "modelling",
    r"\bupdraft(s)?\b": "updraught\\1",
    r"\bartifact(s)?\b": "artefact\\1",
    r"\bnighttime\b": "night-time",
}

DOMAIN_WHITELIST = {
    # Acronyms & Models
    "convlstm", "prednet", "lstm", "seviri", "eumetsat", "eumetcast", "hrit", "arome", "nwp",
    "csi", "pod", "far", "ssim", "psnr", "mae", "mse", "pfi", "amp", "fp16", "fp32", "cudnn",
    "pytorch", "geotiff", "satlu", "maxpool", "dataloader", "autocast", "gradscaler", "vram",
    "gib", "mib", "dgmr", "rainnet", "nowcastnet", "metnet", "graphcast", "pangu", "scit", "cotrec",
    "pysteps", "nat", "png", "rgb", "nir1", "vis0", "wv6", "wv7", "ir3", "ir10", "ir12", "relu",
    "tanh", "oncoming", "anabatic", "topographic", "nowcasting", "nowcast", "advection", "advect",
    "advecting", "unweighted", "undecodable", "backpropagation", "checkpointing", "upsample",
    "upsampling", "bilinearly", "autograd", "autotuning", "colourmap", "workflow", "lifecycle",
    "peephole", "rollouts", "rollout", "dropouts", "parameterise", "spatiotemporal", "georeferencing",
    "unsegmented", "binarised", "rescaled", "subsampling", "multiprocess", "autoregressive",
    "collinear", "night-time", "short-cut", "shortcut", "params", "conv", "t4", "nvidia", "cuda",
    "tensorrt", "onnx", "zipfile", "kaggle", "oom", "utc", "sig", "nfr", "fr", "fr1", "fr2", "fr3",
    "fr4", "fr5", "nfr1", "nfr2", "nfr3", "nfr4", "nfr5", "rng", "min", "microphysics", "meso",
    "max", "dew",
    # Institutions & Proper Nouns (Moroccan & Academic)
    "dgm", "ehtp", "marocmétéo", "marocmeteo", "dprm", "drm", "omm", "wmo", "bouloud", "alaoui",
    "badreddine", "mohammed", "casablanca", "morocco", "moroccan", "rabat", "fès", "fes", "béni",
    "mellal", "agadir", "laâyoune", "laayoune", "ourika", "tensift", "ziz", "souss", "doukkala",
    "abda", "gharb", "atlas", "sahara", "saharan", "planck", "hadamard", "planck's", "affine",
    "geomatics", "sunlit", "unfragmented", "hassani", "taieb", "naciri", "shi", "lotter", "ayzel",
    "zhang", "sønderby", "rao", "ballard", "ravuri", "wang", "bowler", "auditable",
    # French administrative vocabulary on Cover & Institutional sections
    "royaume", "maroc", "ministère", "équipement", "école", "hassania", "travaux", "publics",
    "département", "sciences", "information", "géographique", "rapport", "stage", "ingénieur",
    "initiation", "approfondissement", "technique", "sip", "lieu", "période", "direction",
    "générale", "météorologie", "réalisé", "élève", "année", "encadrement", "encadrant",
    "professionnel", "organisme", "accueil", "universitaire", "prévisions", "recherches",
    "météorologiques", "stratégique", "décret", "manuel", "qualité", "vigilance", "eau", "des",
    "ère", "oasis"
}

def extract_prose(text):
    """Strip code blocks, HTML containers, math blocks, image tags, and citations."""
    lines = text.split("\n")
    prose_lines = []
    in_code_block = False
    
    for idx, line in enumerate(lines, 1):
        stripped = line.strip()
            
        # Code blocks
        if stripped.startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue
            
        # Skip pure HTML math blocks or figure blocks
        if '<div class="math-block">' in line or '<div class="figure-block">' in line:
            continue
            
        # Skip references section (proper citations often contain journal titles in original US English)
        if "## 6. References" in line:
            break
            
        # Clean markdown formatting carefully without leaving stray spaces before punctuation
        cleaned = re.sub(r'<[^>]+>', '', line)                  # HTML tags
        cleaned = re.sub(r'!\[.*?\]\(.*?\)', '', cleaned)       # Images
        cleaned = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', cleaned)   # Links (keep text)
        cleaned = re.sub(r'`[^`]+`', 'XCODE', cleaned)          # Replace code with dummy word
        cleaned = re.sub(r'\$[^\$]+\$', 'XMATH', cleaned)       # Replace inline math with dummy word
        cleaned = re.sub(r'\|\s*', ' ', cleaned)                # Table pipes
        cleaned = re.sub(r'^\s*[-*+]\s+', '', cleaned)          # List bullets
        cleaned = re.sub(r'^\s*#{1,6}\s+', '', cleaned)         # Headings
        cleaned = re.sub(r'&[a-zA-Z0-9#]+;', ' ', cleaned)      # HTML entities
        
        cleaned = re.sub(r'\s+', ' ', cleaned).strip()
        if cleaned:
            prose_lines.append((idx, line, cleaned))
            
    return prose_lines

def check_dialect(prose_lines):
    issues = []
    for line_num, orig_line, cleaned in prose_lines:
        for pattern, replacement in US_TO_GB_PATTERNS.items():
            matches = re.finditer(pattern, cleaned, re.IGNORECASE)
            for m in matches:
                # Exclude World Meteorological Organization (proper noun)
                if m.group(0).lower() == "organization" and "world meteorological organization" in orig_line.lower():
                    continue
                issues.append({
                    "line": line_num,
                    "type": "Dialect Inconsistency (American English)",
                    "found": m.group(0),
                    "suggestion": re.sub(pattern, replacement, m.group(0), flags=re.IGNORECASE),
                    "context": orig_line.strip()
                })
    return issues

def check_repeated_words(prose_lines):
    issues = []
    pattern = re.compile(r'\b([A-Za-z]{3,})\s+\1\b', re.IGNORECASE)
    for line_num, orig_line, cleaned in prose_lines:
        # Ignore table rows where same value occurs across separate columns (e.g. OOM, seeded)
        if '|' in orig_line:
            continue
        matches = pattern.finditer(cleaned)
        for m in matches:
            issues.append({
                "line": line_num,
                "type": "Duplicated Word",
                "found": f"{m.group(1)} {m.group(1)}",
                "suggestion": m.group(1),
                "context": orig_line.strip()
            })
    return issues

def check_article_agreement(prose_lines):
    issues = []
    a_pattern = re.compile(r'\b(a)\s+([a-zA-Z0-9_-]+)\b', re.IGNORECASE)
    an_pattern = re.compile(r'\b(an)\s+([a-zA-Z0-9_-]+)\b', re.IGNORECASE)
    
    for line_num, orig_line, cleaned in prose_lines:
        for m in a_pattern.finditer(cleaned):
            article, next_word = m.group(1), m.group(2).lower()
            if next_word in VOWEL_SOUND_ACRONYMS or (next_word[0] in 'aeiou' and next_word not in CONSONANT_SOUND_VOWEL_LETTERS):
                issues.append({
                    "line": line_num,
                    "type": "Article Agreement Error",
                    "found": f"{m.group(1)} {m.group(2)}",
                    "suggestion": f"an {m.group(2)}",
                    "context": orig_line.strip()
                })
        for m in an_pattern.finditer(cleaned):
            article, next_word = m.group(1), m.group(2).lower()
            if next_word in CONSONANT_SOUND_VOWEL_LETTERS or (next_word[0] not in 'aeiou' and next_word not in VOWEL_SOUND_ACRONYMS):
                issues.append({
                    "line": line_num,
                    "type": "Article Agreement Error",
                    "found": f"{m.group(1)} {m.group(2)}",
                    "suggestion": f"a {m.group(2)}",
                    "context": orig_line.strip()
                })
    return issues

def check_punctuation_spacing(text):
    issues = []
    # Check original text lines outside tables and French cover page
    lines = text.split("\n")
    in_code = False
    in_cover = False
    
    for idx, line in enumerate(lines, 1):
        if '<div class="cover-page">' in line:
            in_cover = True
        if in_cover:
            if '</div>' in line and 'cover-page' in line:
                in_cover = False
            continue
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code or '|' in line:
            continue
            
        # Check space before comma or period (e.g. ' ,' or ' .')
        if re.search(r'[A-Za-z0-9]\s+[,.;:!?]', line):
            # Exclude French colons
            if not re.search(r'\b(par|stage)\s*:', line):
                issues.append({
                    "line": idx,
                    "type": "Spacing Error Before Punctuation",
                    "context": line.strip()
                })
    return issues

def check_delimiter_balance(text):
    issues = []
    lines = text.split("\n")
    in_code = False
    p_count = 0
    b_count = 0
    c_count = 0
    
    for idx, line in enumerate(lines, 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        p_count += line.count("(") - line.count(")")
        b_count += line.count("[") - line.count("]")
        c_count += line.count("{") - line.count("}")

    if p_count != 0:
        issues.append({"type": "Unbalanced Parentheses", "delta": p_count})
    if b_count != 0:
        issues.append({"type": "Unbalanced Square Brackets", "delta": b_count})
    if c_count != 0:
        issues.append({"type": "Unbalanced Curly Braces", "delta": c_count})
        
    return issues

def run_hunspell_en_gb(prose_lines):
    words_to_check = set()
    word_map = {}
    
    word_re = re.compile(r"\b[A-Za-zÀ-ÿ]{3,}\b")
    for line_num, _, cleaned in prose_lines:
        for w in word_re.findall(cleaned):
            lw = w.lower()
            if lw in DOMAIN_WHITELIST or lw.isdigit() or lw in {"xcode", "xmath"}:
                continue
            words_to_check.add(w)
            word_map.setdefault(w, []).append(line_num)
            
    if not words_to_check:
        return []
        
    p = subprocess.Popen(["hunspell", "-d", "en_GB"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    input_text = "\n".join(words_to_check)
    out, err = p.communicate(input_text)
    
    misspelled = []
    for line in out.splitlines():
        if line.startswith("&") or line.startswith("#"):
            parts = line.split()
            word = parts[1]
            if word.lower() not in DOMAIN_WHITELIST and word.lower() not in {"xcode", "xmath"}:
                suggestions = parts[4:8] if line.startswith("&") else []
                misspelled.append({"word": word, "lines": word_map.get(word, [])[:3], "suggestions": suggestions})
                
    return misspelled

def main():
    report_path = Path("/home/bld/internship/engineering_report_v2/report/engineering_internship_report_v2.md")
    if not report_path.exists():
        print(f"File not found: {report_path}")
        sys.exit(1)
        
    print(f"Auditing Report: {report_path}")
    with open(report_path, "r", encoding="utf-8") as f:
        content = f.read()
        
    prose = extract_prose(content)
    print(f"Extracted {len(prose)} prose segments for grammatical verification.\n" + "="*70)
    
    # 1. Dialect
    dialect_issues = check_dialect(prose)
    print(f"[1/6] British English (en-GB) Dialect Audit: {len(dialect_issues)} issue(s) found.")
    for issue in dialect_issues:
        print(f"      Line {issue['line']}: Found '{issue['found']}' -> Suggestion: '{issue['suggestion']}'")
        
    # 2. Repeated words
    repeat_issues = check_repeated_words(prose)
    print(f"[2/6] Repeated Words Audit: {len(repeat_issues)} issue(s) found.")
    for issue in repeat_issues:
        print(f"      Line {issue['line']}: Found duplicate '{issue['found']}'")
        
    # 3. Article agreement
    article_issues = check_article_agreement(prose)
    print(f"[3/6] Indefinite Article Agreement ('a' vs 'an') Audit: {len(article_issues)} issue(s) found.")
    for issue in article_issues:
        print(f"      Line {issue['line']}: Found '{issue['found']}' -> Suggestion: '{issue['suggestion']}'")
        
    # 4. Spacing before punctuation
    spacing_issues = check_punctuation_spacing(content)
    print(f"[4/6] Punctuation Spacing Audit: {len(spacing_issues)} issue(s) found.")
    for issue in spacing_issues:
        print(f"      Line {issue['line']}: {issue['context']}")
        
    # 5. Delimiter balance
    delimiter_issues = check_delimiter_balance(content)
    print(f"[5/6] Delimiter Balancing Audit: {len(delimiter_issues)} issue(s) found.")
    for issue in delimiter_issues:
        print(f"      {issue}")
        
    # 6. Hunspell en_GB dictionary check
    hunspell_issues = run_hunspell_en_gb(prose)
    print(f"[6/6] Hunspell en_GB Dictionary Pass: {len(hunspell_issues)} unknown word(s) flagged.")
    for issue in hunspell_issues:
        print(f"      Word: '{issue['word']}' on line(s) {issue['lines']} - Suggestions: {issue['suggestions']}")
        
    total_issues = len(dialect_issues) + len(repeat_issues) + len(article_issues) + len(spacing_issues) + len(delimiter_issues) + len(hunspell_issues)
    print("="*70)
    print(f"TOTAL AUDIT FINDINGS: {total_issues}")
    if total_issues == 0:
        print("PERFECT: Document passed all 6 automated grammatical and linguistic audits with 0 errors!")
    else:
        sys.exit(1)

if __name__ == "__main__":
    main()
