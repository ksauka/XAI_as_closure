from pathlib import Path
import shutil
root=Path('/home/suvh/projects/writing_skill')
staged=Path('/mnt/c/Users/kudzy/OneDrive/Documents/ChatGPT/FaccT2027/audit/phrasebank/academic-flow')
backup=Path('/mnt/c/Users/kudzy/OneDrive/Documents/ChatGPT/FaccT2027/audit/phrasebank/baseline')
backup.mkdir(exist_ok=True)
for name in ['academic-writing.txt','machinic-writing-scan.txt','writing_skill_update_notes.md']:
 dest=backup/name
 if not dest.exists():shutil.copy2(root/name,dest)
dest=root/'academic-flow'
if dest.exists():raise SystemExit('Destination already exists; inspect before replacing it.')
shutil.copytree(staged,dest)
p=root/'academic-writing.txt';s=p.read_text()
needle="Evidence citations should follow the factual claim they actually support."
assert needle in s
s=s.replace(needle,needle+'''

When a paragraph reads as a list of statements, use
`academic-flow/SKILL.md` and its linked flow principles. Removing stock
signposting must not remove the logical links between sentences. Carry an
introduced idea into the next sentence and develop it; use a conjunction or
transition when the relationship needs to be explicit. Choose the relation
before choosing the phrase. The Phrasebank is a reference for these
functions, not an instruction to insert generic academic formulas.
''',1);p.write_text(s)
p=root/'machinic-writing-scan.txt';s=p.read_text();needle='## 6. Mandatory Pre-Delivery Pass';assert needle in s
s=s.replace(needle,'''## Paragraph continuity safeguard

A sequence of precise, individually defensible statements can still fail as
a paragraph if their relationships are left implicit. Before deleting
transitions or flagging them as formulaic, check how each sentence takes up
and develops an idea already introduced. Do not repair announcement-heavy
prose by stripping out every connective. For a list-like paragraph, apply
`academic-flow/SKILL.md`; repair dependency and thematic continuity rather
than adding connectors to an unchanged inventory. This supplements the
existing signals rather than changing their evidence requirements.

---

'''+needle,1);p.write_text(s)
p=root/'writing_skill_update_notes.md';s=p.read_text();s+='''

## 30 October 2026: connected argument and Phrasebank reference

Added academic-flow/SKILL.md and references/flow-principles.md. Routed the
academic-writing transitions guidance and the machinic scan to the module.
The change addresses the demonstrated failure in which deleting argument
announcements left a list of disconnected statements. It preserves necessary
connectors, thematic development, author voice and claim–citation checking.

The local user-supplied Academic Phrasebank (Morley, 2021) was converted with
local GROBID 0.8.1. Its raw TEI and a separately labelled page-preserving
supplement are retained with source-provenance.json. The supplement covers
156 PDF pages; GROBID places some practical writing guidance outside the
body. The skill contains original adapted instructions, not a copied phrase
catalogue. The PDF remains the authority for visual layout and page reading.

This is an addition to the project writing_skill folder, not a claim that a
global Codex skill has been installed. The FAccT five-part introduction shape
is the researcher's current project preference, not a universal instruction
inferred from Phrasebank. No manuscript section or settled abstract was
changed by this skill update.
''';p.write_text(s)
print('Installed',dest)
