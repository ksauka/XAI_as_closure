from pathlib import Path
import xml.etree.ElementTree as ET
import hashlib,json,shutil
base=Path(r'C:\Users\kudzy\OneDrive\Documents\ChatGPT\FaccT2027\audit\phrasebank')
pdf=Path(r'C:\Users\kudzy\Zotero\storage\BYDQHRXH\academic phrasebank.pdf')
layout=base/'academic_phrasebank.layout.txt'
pages=layout.read_text(encoding='utf-8').split('\f')
if not pages[-1].strip():pages.pop()
ns='http://www.tei-c.org/ns/1.0';ET.register_namespace('',ns)
def add(parent,tag,text=None,**attrs):
 e=ET.SubElement(parent,'{'+ns+'}'+tag,attrs)
 if text is not None:e.text=text
 return e
root=ET.Element('{'+ns+'}TEI');header=add(root,'teiHeader');desc=add(header,'fileDesc');title=add(desc,'titleStmt');add(title,'title','Academic Phrasebank: page-preserving text extraction');add(title,'author','John Morley');pub=add(desc,'publicationStmt');add(pub,'p','Local derived reading copy of the user-supplied 2021 enhanced edition.');source=add(desc,'sourceDesc');b=add(source,'bibl');add(b,'title','Academic Phrasebank');add(b,'author','John Morley');add(b,'publisher','The University of Manchester');add(b,'date','2021',when='2021');add(b,'ref',str(pdf),target=pdf.as_uri());enc=add(header,'encodingDesc');add(enc,'p','Generated from Poppler pdftotext -layout, preserving every non-empty PDF page in order. This is a supplementary extraction, not raw GROBID output and not a reconstruction of its learned segmentation. Inspect the PDF for layout.');body=add(add(root,'text'),'body')
for i,page in enumerate(pages,1):
 div=add(body,'div',type='page',n=str(i));add(div,'pb',n=str(i));ab=add(div,'ab',page);ab.set('{http://www.w3.org/XML/1998/namespace}space','preserve')
out=base/'academic_phrasebank.page-text.tei.xml';ET.indent(root);ET.ElementTree(root).write(out,encoding='utf-8',xml_declaration=True)
raw=base/'academic_phrasebank.grobid.tei.xml';rawtree=ET.parse(raw);rawbody=rawtree.find('.//{'+ns+'}body');bodytext=' '.join(rawbody.itertext());alltext=' '.join(rawtree.getroot().itertext());checks=['Introducing Work','Signalling Transition','Paragraph Structure','Words and Phrases Used to Connect Ideas']
metadata={'source_title':'Academic Phrasebank','author':'John Morley','edition':'2021 enhanced edition, third edition','source_pdf':str(pdf),'source_pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'pdf_pages_in_page_preserving_extraction':len(pages),'grobid':{'image':'grobid/grobid:0.8.1','endpoint':'http://127.0.0.1:8070/api/processFulltextDocument','external_upload':False,'consolidateHeader':0,'consolidateCitations':0,'segmentSentences':1,'raw_output_sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'body_paragraphs':len(rawtree.findall('.//{'+ns+'}body//{'+ns+'}p')),'coverage':{c:{'in_body':c in bodytext,'anywhere_in_tei':c in alltext} for c in checks}},'supplement':{'file':out.name,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'processor':'Poppler pdftotext -layout to page-preserving TEI using standard XML tooling','not_grobid_output':True},'skill_scope':'Original adapted guidance, not a copied catalogue of phrases. Local project skill, not a global installation.'}
(base/'source-provenance.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf-8')
for f in [raw,out,base/'source-provenance.json']:
 shutil.copy2(f,base/'academic-flow/references'/f.name)
print(json.dumps(metadata,indent=2))
