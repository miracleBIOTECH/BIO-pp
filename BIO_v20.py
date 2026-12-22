# BIO - Bio Intelligent Oracle | Unveiling the Mystery of Life | Built by ATTAH MIRACLE
import streamlit as st, requests, re, json, csv, io, math, base64
import streamlit.components.v1 as components
try:
    from docx import Document
    from pptx import Presentation
    from pptx.util import Pt, Inches
    from pptx.dml.color import RGBColor
    from openpyxl import Workbook
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
except Exception:
    Document=Presentation=Workbook=None
st.set_page_config(page_title="BIO - Bio Intelligent Oracle",layout="wide",page_icon="🧬")
try: st.set_option("runner.magicEnabled",False)
except Exception: pass
MOTTO="Unveiling the Mystery of Life"
LANG={"English":{"hello":"Hello","welcome":"I’m BIO, your friendly research companion.","ask":"Message BIO...","explore":"What shall we explore today?","thinking":"BIO is thinking..."},
"Nigerian Pidgin":{"hello":"Hello","welcome":"I be BIO, your friendly research companion.","ask":"Message BIO...","explore":"Wetin we dey explore today?","thinking":"BIO dey think..."},
"Hausa":{"hello":"Sannu","welcome":"Ni ne BIO, abokin bincikenka.","ask":"Rubuta wa BIO...","explore":"Me za mu bincika yau?","thinking":"BIO yana tunani..."},
"Yoruba":{"hello":"Bawo ni","welcome":"Emi ni BIO, ore iwadi re.","ask":"Fi ifiranse ranse si BIO...","explore":"Kini a o se iwadi loni?","thinking":"BIO n ronu..."},
"Igbo":{"hello":"Ndewo","welcome":"Abum BIO, enyi nyocha gi.","ask":"Zigara BIO ozi...","explore":"Gini ka anyi ga-enyocha taa?","thinking":"BIO na-eche echiche..."},
"French":{"hello":"Bonjour","welcome":"Je suis BIO, votre compagnon de recherche.","ask":"Message a BIO...","explore":"Que allons-nous explorer aujourd'hui ?","thinking":"BIO reflechit..."},
"Arabic":{"hello":"Marhaban","welcome":"Ana BIO, rafiq al-bahth.","ask":"Arsil ila BIO...","explore":"Madha sanastakshif al-yawm?","thinking":"BIO yufakkir..."}}
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif!important}
.stApp{background:radial-gradient(circle at top left,#123d27 0,#07130e 42%,#030805 100%)!important;color:#fff!important}
.block-container{max-width:1150px;padding-top:2rem;padding-bottom:8rem}
header[data-testid="stHeader"]{background:transparent!important}
section[data-testid="stSidebar"]{background:linear-gradient(180deg,#04140c,#071f13)!important;border-right:1px solid #14532d}
section[data-testid="stSidebar"] *{color:#fff!important}
h1{color:#fff!important;font-weight:800!important}h2,h3{color:#7cffb2!important;font-weight:800!important}
p,li,span,label,small{color:#f4fff7!important}.stMarkdown p,.stMarkdown li{font-size:16px;line-height:1.65;color:#f4fff7!important}
div[data-testid="stTextInput"] div[data-baseweb="input"],div[data-testid="stTextArea"] div[data-baseweb="textarea"],
div[data-testid="stNumberInput"] div[data-baseweb="input"],div[data-baseweb="select"]>div,div[data-baseweb="base-input"]{background:#0c2418!important;color:#fff!important;border:1px solid #00c853!important;border-radius:16px!important}
input,textarea{background:#0c2418!important;color:#fff!important;-webkit-text-fill-color:#fff!important;caret-color:#7cffb2!important}
input::placeholder,textarea::placeholder{color:#b7ffce!important;-webkit-text-fill-color:#b7ffce!important;opacity:1!important}
input:-webkit-autofill{-webkit-box-shadow:0 0 0 1000px #0c2418 inset!important;-webkit-text-fill-color:#fff!important}
div[data-baseweb="select"] span,div[data-baseweb="select"] input{color:#fff!important;-webkit-text-fill-color:#fff!important;background:transparent!important}
div[data-baseweb="popover"],ul[data-testid="stSelectboxVirtualDropdown"]{background:#0c2418!important;color:#fff!important}
li[role="option"]{background:#0c2418!important;color:#fff!important}li[role="option"]:hover{background:#14532d!important}
div[data-testid="stBottom"],div[data-testid="stBottom"]>div{background:#07130e!important}
div[data-testid="stChatInput"],div[data-testid="stChatInput"]>div,div[data-testid="stChatInput"] div[data-baseweb="textarea"]{background:#0c2418!important;color:#fff!important;border:1px solid #00c853!important;border-radius:28px!important}
div[data-testid="stChatInput"] textarea{background:#0c2418!important;color:#fff!important;-webkit-text-fill-color:#fff!important;font-size:17px!important}
div[data-testid="stChatInput"] button{background:#00c853!important;color:#fff!important}
div[data-testid="stChatMessage"]{background:rgba(13,42,27,.94)!important;border:1px solid #1f6f43!important;border-radius:24px!important;padding:16px!important;margin-bottom:14px!important}
div[data-testid="stChatMessage"] *{color:#f4fff7!important}
.stButton>button{background:linear-gradient(135deg,#00c853,#00a86b)!important;color:#fff!important;border:0!important;border-radius:999px!important;padding:10px 18px!important;font-weight:700!important}
.stDownloadButton>button{background:#102e20!important;color:#fff!important;border:1px solid #00c853!important;border-radius:999px!important;font-weight:700!important;width:100%}
button[data-baseweb="tab"]{color:#d1fae5!important;font-weight:700!important}button[data-baseweb="tab"][aria-selected="true"]{color:#7cffb2!important}
div[data-testid="stMetric"],div[data-testid="stExpander"],div[data-testid="stFileUploader"]{background:rgba(16,46,32,.92)!important;border:1px solid #1f6f43!important;border-radius:20px!important;color:#fff!important}
div[data-testid="stFileUploader"] *{color:#fff!important}
.bio-hero{background:linear-gradient(135deg,rgba(0,200,83,.24),rgba(16,46,32,.94));border:1px solid #22c55e;border-radius:28px;padding:28px;text-align:center;margin:18px 0}
.bio-hero h2{font-size:34px;margin:0;color:#fff!important}.bio-hero p{font-size:17px;color:#dcfce7!important}
.bio-badge{display:inline-block;background:#00c853;color:#fff!important;padding:6px 14px;border-radius:999px;font-weight:800;font-size:13px}
code{color:#bbf7d0!important;background:#052e16!important}pre{background:#04140c!important;border:1px solid #14532d;border-radius:16px}
</style>""",unsafe_allow_html=True)
URL=st.secrets.get("SUPABASE_URL","").strip().rstrip("/");KEY=st.secrets.get("SUPABASE_KEY","").strip()
AI_KEY=st.secrets.get("GEMINI_API_KEY","").strip().strip('"').strip("'");AI_MODEL=st.secrets.get("GEMINI_MODEL","gemini-2.5-flash").strip()
H={"apikey":KEY,"Authorization":f"Bearer {KEY}","Content-Type":"application/json","Prefer":"return=representation"}
GROUPS={"BIO AI":["BIO AI Chat","BIO AI Assistant","Document Studio","Presentation Studio","Spreadsheet Studio"],
"Databases & Research":["Global Search","NCBI Gene","NCBI Nucleotide","NCBI Taxonomy","PubMed Research","UniProt Protein","RCSB PDB Structure","AlphaFold Structure","PubChem Compound","ChEMBL Drug","Ensembl Gene","Europe PMC Research","Crossref DOI","OpenAlex Research","Reactome Pathway","KEGG Pathway","AMR Resistance Search","Clinical Trials","BLAST Search"],
"DNA & Genetics":["DNA Sequence Analyzer","RNA Transcription Tool","Protein Translation Tool","GC Content Calculator","DNA Complement Finder","Mutation Detector","Codon Usage Analyzer","Sequence Alignment Tool","Primer Design Assistant","FASTA Analyzer","ORF Finder","Phylogenetic Tree Builder"],
"Protein & Structure":["Protein Sequence Analyzer","Amino Acid Composition","Molecular Weight Calculator","Isoelectric Point Calculator","Protein Stability Checker","Motif Finder","Protein Structure Assistant"],
"CRISPR & Gene Editing":["CRISPR Guide RNA Designer","PAM Site Finder","Off Target Checker","Gene Knockout Assistant","Gene Knock In Assistant","CRISPR Experiment Records"],
"Microbiology & AMR":["Bacteria Identifier Assistant","Virus Information Assistant","AMR Resistance Tracker","Resistance Gene Finder","Antibiotic Sensitivity Records","Culture Media Assistant","Microbial Growth Calculator","Infection Outbreak Records"],
"Drug Discovery & Pharmacy":["Drug Candidate Records","Compound Analyzer","Drug Interaction Checker","Toxicity Risk Assistant","Dosage Calculator","Pharmacokinetics Assistant","Natural Product Finder","IC50 Calculator"],
"Health Assistant":["Symptom Guidance Assistant","BMI and Wellness Calculator","Vital Signs Tracker","Health Records","Nutrition Assistant","Emergency Health Information"],
"Research & My Records":["Dashboard","Admin Dashboard","My Profile","My Records Search & Edit","Experiment Notebook","Research Project Tracker","Literature Assistant","Biology Quiz","Reports and Export"]}
TOTAL=sum(len(v) for v in GROUPS.values())
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
AA_MW={"A":89.1,"R":174.2,"N":132.1,"D":133.1,"C":121.2,"Q":146.2,"E":147.1,"G":75.1,"H":155.2,"I":131.2,"L":131.2,"K":146.2,"M":149.2,"F":165.2,"P":115.1,"S":105.1,"T":119.1,"W":204.2,"Y":181.2,"V":117.1}
def clean(s):return re.sub(r"[^A-Za-z]","",s or "").upper()
def translate(dna):return "".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3))
def revcomp(s):return s.translate(str.maketrans("ATGC","TACG"))[::-1]
def api(m,p,data=None,params=None):return requests.request(m,f"{URL}{p}",headers=H,json=data,params=params,timeout=20)
def save_record(t,c,d,e=""):
    r=api("POST","/rest/v1/records",{"user_email":st.session_state.email,"name":t,"category":c,"details":d,"evidence":e});_=st.success("Saved ✅") if r.ok else st.error(r.text);return r.ok
def records():
    r=api("GET","/rest/v1/records",params={"user_email":f"eq.{st.session_state.email}","select":"*","order":"id.desc"});return r.json() if r.ok else []
def get_json(u,params=None):
    r=requests.get(u,params=params,headers={"Accept":"application/json","User-Agent":"BIO-App"},timeout=30);r.raise_for_status();return r.json()
def get_text(u,params=None):
    r=requests.get(u,params=params,headers={"User-Agent":"BIO-App"},timeout=30);r.raise_for_status();return r.text
def strip_words(p,words):
    for w in words:p=re.sub(rf"\b{w}\b","",p,flags=re.I)
    return re.sub(r"\s+"," ",p).strip()
def card(title,lines):
    with st.container(border=True):
        st.subheader(str(title))
        for k,v in lines:
            if v not in [None,"",[],{}]:st.write(f"**{k}:** {v}")
def speak(text):
    t=re.sub(r"[#*`_>]","",text)[:900];components.html(f"""<button onclick="speechSynthesis.cancel();speechSynthesis.speak(new SpeechSynthesisUtterance({json.dumps(t)}))" style="background:#00c853;color:white;border:0;border-radius:999px;padding:10px 18px;font-weight:700;width:100%">🔊 Listen</button>""",height=50)
def copy_button(text,label="📋 Copy"):
    components.html(f"""<button id="bioCopy" style="background:#102e20;color:white;border:1px solid #00c853;border-radius:999px;padding:10px 18px;font-weight:800;cursor:pointer;width:100%">{label}</button><script>document.getElementById("bioCopy").onclick=async function(){{const txt={json.dumps(text)};try{{await window.parent.navigator.clipboard.writeText(txt);}}catch(e){{const ta=window.parent.document.createElement("textarea");ta.value=txt;window.parent.document.body.appendChild(ta);ta.select();window.parent.document.execCommand("copy");ta.remove();}}this.innerText="✅ Copied";setTimeout(()=>this.innerText="{label}",1800);}};</script>""",height=52)
def scroll_bottom():
    components.html("""<script>function bioScroll(){const d=window.parent.document;const main=d.querySelector('section.main');if(main){main.scrollTo({top:main.scrollHeight,behavior:'smooth'});}window.parent.scrollTo({top:999999,behavior:'smooth'});}setTimeout(bioScroll,100);setTimeout(bioScroll,600);setTimeout(bioScroll,1400);setTimeout(bioScroll,2500);</script>""",height=0)
def make_docx(title,text):
    doc=Document();doc.add_heading("BIO — Bio Intelligent Oracle",0);doc.add_paragraph(MOTTO);doc.add_heading(title,1)
    for line in text.splitlines():
        line=line.strip()
        if not line:continue
        if line.startswith("### "):doc.add_heading(line[4:],3)
        elif line.startswith("## "):doc.add_heading(line[3:],2)
        elif line.startswith("# "):doc.add_heading(line[2:],1)
        elif line.startswith("- "):doc.add_paragraph(re.sub(r"[*`]","",line[2:]),style="List Bullet")
        else:doc.add_paragraph(re.sub(r"[*`#]","",line))
    doc.add_paragraph("Built by ATTAH MIRACLE");bio=io.BytesIO();doc.save(bio);return bio.getvalue()
def make_pdf(title,text):
    bio=io.BytesIO();styles=getSampleStyleSheet();story=[Paragraph("BIO — Bio Intelligent Oracle",styles["Title"]),Paragraph(MOTTO,styles["Normal"]),Spacer(1,12),Paragraph(title.replace("&","&amp;"),styles["Heading1"])]
    for line in text.splitlines():
        line=re.sub(r"[*`#]","",line).strip()
        if line:story.append(Paragraph(line.replace("&","&amp;").replace("<","&lt;"),styles["Normal"]));story.append(Spacer(1,6))
    story.append(Paragraph("Built by ATTAH MIRACLE",styles["Normal"]));SimpleDocTemplate(bio,pagesize=A4).build(story);return bio.getvalue()
def make_pptx(title,text):
    prs=Presentation()
    def bg(slide,color="07130E"):
        fill=slide.background.fill;fill.solid();fill.fore_color.rgb=RGBColor.from_string(color)
    def style_text(shape,size=20,color="FFFFFF",bold=False):
        for p in shape.text_frame.paragraphs:
            for r in p.runs:r.font.size=Pt(size);r.font.color.rgb=RGBColor.from_string(color);r.font.bold=bold;r.font.name="Calibri"
    slide=prs.slides.add_slide(prs.slide_layouts[6]);bg(slide)
    box=slide.shapes.add_textbox(Inches(0.7),Inches(1.0),Inches(8.5),Inches(0.8));box.text_frame.text="🧬 BIO";style_text(box,28,"7CFFB2",True)
    box=slide.shapes.add_textbox(Inches(0.7),Inches(1.9),Inches(8.5),Inches(1.6));box.text_frame.word_wrap=True;box.text_frame.text=title.title();style_text(box,40,"FFFFFF",True)
    box=slide.shapes.add_textbox(Inches(0.7),Inches(4.1),Inches(8.5),Inches(1.4));box.text_frame.text=f"Bio Intelligent Oracle\n{MOTTO}\nBuilt by ATTAH MIRACLE";style_text(box,20,"BBF7D0")
    lines=[re.sub(r"[*`#]","",x).strip("- ").strip() for x in text.splitlines() if x.strip()]
    for i in range(0,min(len(lines),40),5):
        slide=prs.slides.add_slide(prs.slide_layouts[6]);bg(slide,"0C2418")
        box=slide.shapes.add_textbox(Inches(0.6),Inches(0.35),Inches(8.8),Inches(0.7));box.text_frame.text=f"🧬 Slide {i//5+1}";style_text(box,30,"7CFFB2",True)
        box=slide.shapes.add_textbox(Inches(0.8),Inches(1.3),Inches(8.4),Inches(5.2));tf=box.text_frame;tf.word_wrap=True;tf.clear()
        for j,line in enumerate(lines[i:i+5]):
            p=tf.paragraphs[0] if j==0 else tf.add_paragraph();p.text="• "+line[:180];p.space_after=Pt(14)
        style_text(box,21,"FFFFFF")
        box=slide.shapes.add_textbox(Inches(0.6),Inches(6.9),Inches(8.8),Inches(0.4));box.text_frame.text="BIO — Unveiling the Mystery of Life";style_text(box,12,"BBF7D0")
    bio=io.BytesIO();prs.save(bio);return bio.getvalue()
def make_xlsx(title,text):
    wb=Workbook();ws=wb.active;ws.title="BIO";ws.append(["BIO — Bio Intelligent Oracle"]);ws.append([MOTTO]);ws.append([title]);ws.append([])
    for line in text.splitlines():
        if line.strip():ws.append([re.sub(r"[*`#]","",line).strip()])
    ws.column_dimensions["A"].width=110;bio=io.BytesIO();wb.save(bio);return bio.getvalue()
def document_tools(text,title="BIO Document"):
    if not Document:st.warning("Add requirements.txt for DOCX/PDF/PPTX/XLSX");return
    plain=re.sub(r"<[^>]+>","",text);st.subheader("📄 Generate Documents");c1,c2,c3,c4=st.columns(4)
    with c1:st.download_button("📄 DOCX",make_docx(title,plain),"bio_document.docx","application/vnd.openxmlformats-officedocument.wordprocessingml.document",use_container_width=True)
    with c2:st.download_button("📕 PDF",make_pdf(title,plain),"bio_document.pdf","application/pdf",use_container_width=True)
    with c3:st.download_button("📊 PPTX",make_pptx(title,plain),"bio_presentation.pptx","application/vnd.openxmlformats-officedocument.presentationml.presentation",use_container_width=True)
    with c4:st.download_button("📈 XLSX",make_xlsx(title,plain),"bio_spreadsheet.xlsx","application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
def answer_tools(text,title="BIO Answer"):
    if not text:return
    plain=re.sub(r"<[^>]+>","",text);html_doc=f"<html><head><meta charset='utf-8'><title>{title}</title><style>body{{font-family:Arial;line-height:1.6;margin:40px}}h1{{color:#087f3f}}</style></head><body><h1>BIO — Bio Intelligent Oracle</h1><p><i>{MOTTO}</i></p><h2>{title}</h2><pre style='white-space:pre-wrap;font-family:Arial'>{plain}</pre><hr><p>Built by ATTAH MIRACLE</p></body></html>"
    c0,c1,c2,c3=st.columns(4)
    with c0:copy_button(plain)
    with c1:st.download_button("📄 Word",html_doc,"bio_answer.doc","application/msword",use_container_width=True)
    with c2:st.download_button("⬇️ Markdown",plain,"bio_answer.md","text/markdown",use_container_width=True)
    with c3:st.download_button("⬇️ TXT",plain,"bio_answer.txt","text/plain",use_container_width=True)
    c4,c5,c6,c7=st.columns(4)
    with c4:st.download_button("🌐 HTML",html_doc,"bio_answer.html","text/html",use_container_width=True)
    with c5:speak(plain)
    with c6:
        if st.button("💾 Save",use_container_width=True):save_record(title,"BIO AI Chat",plain,"BIO AI")
    with c7:
        if st.button("🔁 Regenerate",use_container_width=True) and st.session_state.last_prompt:st.session_state.pending_prompt=st.session_state.last_prompt;st.rerun()
    document_tools(plain,title)
def read_upload(uploaded):
    if not uploaded:return ""
    name=uploaded.name.lower();data=uploaded.getvalue()
    if name.endswith((".png",".jpg",".jpeg",".webp")):st.session_state.uploaded_image=(uploaded.type or "image/jpeg",base64.b64encode(data).decode());return f"[Image uploaded: {uploaded.name}]"
    if name.endswith(".pdf"):
        try:
            import fitz;doc=fitz.open(stream=data,filetype="pdf");return "\n".join(page.get_text() for page in doc)[:12000]
        except Exception:return data.decode(errors="ignore")[:12000]
    return data.decode(errors="ignore")[:12000]
def show_3d(pdb_url,title="Protein"):
    st.write(f"**🧬 3D Structure: {title}**")
    try:
        pdb=requests.get(pdb_url,timeout=30).text
        if "ATOM" not in pdb:st.error("Structure download failed.");return
        components.html(f"""<script src="https://cdnjs.cloudflare.com/ajax/libs/3Dmol/2.4.2/3Dmol-min.js"></script><div id="v" style="width:100%;height:500px;position:relative;background:#07130e;border-radius:22px"></div><script>let v=$3Dmol.createViewer("v",{{backgroundColor:"#07130e"}});v.addModel({json.dumps(pdb)},"pdb");v.setStyle({{}},{{cartoon:{{color:"spectrum"}}}});v.zoomTo();v.render();v.spin(true);</script>""",height=520)
    except Exception as e:st.error(str(e))
def align(a,b):
    n,m=len(a),len(b);dp=[[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1):dp[i][0]=-i
    for j in range(m+1):dp[0][j]=-j
    for i in range(1,n+1):
        for j in range(1,m+1):dp[i][j]=max(dp[i-1][j-1]+(2 if a[i-1]==b[j-1] else -1),dp[i-1][j]-2,dp[i][j-1]-2)
    i,j,aa,bb=n,m,"",""
    while i>0 or j>0:
        if i>0 and j>0 and dp[i][j]==dp[i-1][j-1]+(2 if a[i-1]==b[j-1] else -1):aa=a[i-1]+aa;bb=b[j-1]+bb;i-=1;j-=1
        elif i>0 and dp[i][j]==dp[i-1][j]-2:aa=a[i-1]+aa;bb="-"+bb;i-=1
        else:aa="-"+aa;bb=b[j-1]+bb;j-=1
    return aa,bb,sum(x==y for x,y in zip(aa,bb))/max(len(aa),1)*100,dp[n][m]
def find_orfs(seq,min_len=30):
    seq=clean(seq).replace("U","T");out=[]
    for strand,s in [("+",seq),("-",revcomp(seq))]:
        for frame in range(3):
            i=frame
            while i<len(s)-2:
                if s[i:i+3]=="ATG":
                    j=i
                    while j<len(s)-2 and s[j:j+3] not in ["TAA","TAG","TGA"]:j+=3
                    if j<len(s)-2 and j+3-i>=min_len:out.append((strand,frame+1,i+1,j+3,s[i:j+3],translate(s[i:j+3])));i=j+3;continue
                i+=3
    return sorted(out,key=lambda x:len(x[4]),reverse=True)
def parse_fasta(text):
    rec=[];name="Sequence";seq=""
    for line in text.splitlines():
        line=line.strip()
        if line.startswith(">"):
            if seq:rec.append((name,clean(seq)))
            name=line[1:] or "Sequence";seq=""
        else:seq+=line
    if seq or not rec:rec.append((name,clean(seq or text)))
    return rec
def phylo_tree(items):
    clusters=[(n,s,n) for n,s in items]
    def dist(a,b):
        n=min(len(a),len(b));return 1-sum(x==y for x,y in zip(a[:n],b[:n]))/max(n,1)
    while len(clusters)>1:
        d,i,j=min(((dist(clusters[i][1],clusters[j][1]),i,j) for i in range(len(clusters)) for j in range(i+1,len(clusters))),key=lambda x:x[0]);a,b=clusters[i],clusters[j]
        clusters=[c for k,c in enumerate(clusters) if k not in [i,j]]+[(f"({a[2]},{b[2]})",a[1],f"({a[2]}:{d/2:.3f},{b[2]}:{d/2:.3f})")]
    return clusters[0][2]+";" if clusters else ""
def ic50_calc(concs,inhibs):
    pts=[(math.log10(c),y) for c,y in zip(concs,inhibs) if c>0]
    if len(pts)<2:return None
    mx=sum(x for x,y in pts)/len(pts);my=sum(y for x,y in pts)/len(pts);den=sum((x-mx)**2 for x,y in pts)
    if not den:return None
    slope=sum((x-mx)*(y-my) for x,y in pts)/den;return 10**((50-(my-slope*mx))/slope) if slope else None
def ncbi(db,q):
    ids=get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",{"db":db,"term":q,"retmode":"json","retmax":5})["esearchresult"]["idlist"]
    return {"message":"No result found"} if not ids else get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",{"db":db,"id":",".join(ids),"retmode":"json"})
def gene_sequence(x):
    g=(x.get("genomicinfo") or [{}])[0];acc=g.get("chraccver");a=g.get("chrstart");b=g.get("chrstop")
    if not acc or a is None or b is None:return "DNA sequence not available."
    return get_text("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",{"db":"nuccore","id":acc,"seq_start":min(a,b)+1,"seq_stop":max(a,b)+1,"strand":2 if a>b else 1,"rettype":"fasta","retmode":"text"})[:8000]
def search_database(module,q):
    q=q.strip()
    if module=="Global Search":
        out={}
        for name,mod in [("NCBI Gene","NCBI Gene"),("PubMed","PubMed Research"),("UniProt","UniProt Protein"),("PubChem","PubChem Compound"),("Europe PMC","Europe PMC Research")]:
            try:out[name]=search_database(mod,q)
            except Exception as e:out[name]={"error":str(e)}
        return out
    if module=="NCBI Gene":return ncbi("gene",q)
    if module=="NCBI Nucleotide":return ncbi("nucleotide",q)
    if module=="NCBI Taxonomy":return ncbi("taxonomy",q)
    if module=="PubMed Research":return ncbi("pubmed",q)
    if module=="AMR Resistance Search":return ncbi("gene",q+" antibiotic resistance")
    if module=="UniProt Protein":return get_json("https://rest.uniprot.org/uniprotkb/search",{"query":q,"format":"json","size":5,"fields":"accession,id,protein_name,gene_names,organism_name,length,sequence"})
    if module=="RCSB PDB Structure":return get_json(f"https://data.rcsb.org/rest/v1/core/entry/{q.upper()}")
    if module=="AlphaFold Structure":return get_json(f"https://alphafold.ebi.ac.uk/api/prediction/{q.upper()}")
    if module=="PubChem Compound":return get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{requests.utils.quote(q)}/property/Title,MolecularFormula,MolecularWeight,CanonicalSMILES,IUPACName/JSON")
    if module=="ChEMBL Drug":return get_json("https://www.ebi.ac.uk/chembl/api/data/molecule/search.json",{"q":q,"limit":5})
    if module=="Ensembl Gene":return get_json(f"https://rest.ensembl.org/lookup/symbol/homo_sapiens/{requests.utils.quote(q)}",{"content-type":"application/json","expand":1})
    if module=="Europe PMC Research":return get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":q,"format":"json","pageSize":5,"resultType":"core"})
    if module=="Crossref DOI":return get_json(f"https://api.crossref.org/works/{requests.utils.quote(q,safe='')}") if q.startswith("10.") else get_json("https://api.crossref.org/works",{"query":q,"rows":5})
    if module=="OpenAlex Research":return get_json("https://api.openalex.org/works",{"search":q,"per-page":5})
    if module=="Reactome Pathway":return get_json("https://reactome.org/ContentService/search/query",{"query":q,"species":"Homo sapiens","types":"Pathway"})
    if module=="KEGG Pathway":return {"text":get_text(f"https://rest.kegg.jp/find/pathway/{requests.utils.quote(q)}")}
    if module=="Clinical Trials":return get_json("https://clinicaltrials.gov/api/v2/studies",{"query.term":q,"pageSize":5,"format":"json"})
    return {"message":"Database not found"}
def show_result(module,d):
    try:
        if isinstance(d,dict) and d.get("message"):st.warning(d["message"]);return
        if module=="Global Search":
            for name,data in d.items():
                st.header(name)
                if isinstance(data,dict) and data.get("error"):st.warning(data["error"])
                else:show_result({"NCBI Gene":"NCBI Gene","PubMed":"PubMed Research","UniProt":"UniProt Protein","PubChem":"PubChem Compound","Europe PMC":"Europe PMC Research"}[name],data)
            return
        if module in ["NCBI Gene","NCBI Nucleotide","NCBI Taxonomy","PubMed Research","AMR Resistance Search"]:
            res=d.get("result",{})
            for uid in res.get("uids",[]):
                x=res.get(uid,{});org=x.get("organism",{});card(x.get("name") or x.get("title") or x.get("scientificname") or uid,[("Description",x.get("description")),("ID",uid),("Chromosome",x.get("chromosome")),("Organism",org.get("scientificname") if isinstance(org,dict) else org),("Rank",x.get("rank")),("Accession",x.get("accessionversion")),("Length",x.get("slen")),("Summary",x.get("summary"))])
                if module in ["NCBI Gene","AMR Resistance Search"] and st.button("🧬 Gene DNA",key=f"g{module}{uid}"):st.code(gene_sequence(x))
                if module=="NCBI Nucleotide" and st.button("🧬 DNA Code",key=f"n{uid}"):st.code(get_text("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",{"db":"nuccore","id":uid,"rettype":"fasta","retmode":"text"})[:8000])
            return
        if module=="UniProt Protein":
            for x in d.get("results",[]):
                name=x.get("proteinDescription",{}).get("recommendedName",{}).get("fullName",{}).get("value","Protein");card(name,[("Accession",x.get("primaryAccession")),("Organism",x.get("organism",{}).get("scientificName")),("Length",x.get("sequence",{}).get("length"))]);st.code(x.get("sequence",{}).get("value",""));acc=x.get("primaryAccession")
                if acc and st.button("🧬 View 3D",key=f"3d{acc}"):show_3d(f"https://alphafold.ebi.ac.uk/files/AF-{acc}-F1-model_v4.pdb",acc)
            return
        if module=="RCSB PDB Structure":
            pid=d.get("entry",{}).get("id");info=d.get("rcsb_entry_info",{});card(d.get("struct",{}).get("title","PDB"),[("PDB ID",pid),("Method",", ".join(info.get("experimental_method",[]))),("Resolution",info.get("resolution_combined"))])
            if pid:show_3d(f"https://files.rcsb.org/download/{pid}.pdb",pid)
            return
        if module=="AlphaFold Structure":
            for x in d if isinstance(d,list) else [d]:
                card(x.get("uniprotId","AlphaFold"),[("Gene",x.get("gene")),("Organism",x.get("organismScientificName")),("Description",x.get("uniprotDescription"))])
                if x.get("pdbUrl"):show_3d(x["pdbUrl"],x.get("uniprotId","AlphaFold"))
            return
        if module=="PubChem Compound":
            for x in d.get("PropertyTable",{}).get("Properties",[]):
                card(x.get("Title","Compound"),[("CID",x.get("CID")),("Formula",x.get("MolecularFormula")),("MW",x.get("MolecularWeight")),("SMILES",x.get("CanonicalSMILES"))])
                if x.get("CID"):st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{x['CID']}/PNG",width=420)
            return
        if module=="ChEMBL Drug":
            for x in d.get("molecules",[]):
                p=x.get("molecule_properties") or {};s=x.get("molecule_structures") or {};card(x.get("pref_name") or x.get("molecule_chembl_id"),[("ID",x.get("molecule_chembl_id")),("Formula",p.get("full_molformula")),("MW",p.get("full_mwt")),("SMILES",s.get("canonical_smiles"))])
                if x.get("molecule_chembl_id"):st.image(f"https://www.ebi.ac.uk/chembl/api/data/image/{x['molecule_chembl_id']}.svg",width=420)
            return
        if module=="Ensembl Gene":card(d.get("display_name","Gene"),[("ID",d.get("id")),("Description",d.get("description")),("Chromosome",d.get("seq_region_name")),("Start",d.get("start")),("End",d.get("end"))]);return
        if module=="Europe PMC Research":
            for x in d.get("resultList",{}).get("result",[]):card(re.sub("<[^>]+>","",x.get("title","Paper")),[("Authors",x.get("authorString")),("Year",x.get("pubYear")),("DOI",x.get("doi")),("Abstract",re.sub("<[^>]+>","",(x.get("abstractText") or ""))[:1200])])
            return
        if module=="Crossref DOI":
            m=d.get("message",{})
            for x in m.get("items",[m]):card((x.get("title") or ["Paper"])[0],[("DOI",x.get("DOI")),("Publisher",x.get("publisher"))])
            return
        if module=="OpenAlex Research":
            for x in d.get("results",[]):card(x.get("display_name","Paper"),[("Year",x.get("publication_year")),("DOI",x.get("doi")),("Citations",x.get("cited_by_count"))])
            return
        if module=="Reactome Pathway":
            for g in d.get("results",[]):
                for x in g.get("entries",[]):card(re.sub("<[^>]+>","",x.get("name","Pathway")),[("ID",x.get("stId"))])
            return
        if module=="KEGG Pathway":
            for line in d.get("text","").strip().splitlines()[:20]:
                p=line.split("\t");card(p[1] if len(p)>1 else line,[("KEGG ID",p[0])])
            return
        if module=="Clinical Trials":
            for s in d.get("studies",[]):
                i=s.get("protocolSection",{}).get("identificationModule",{});card(i.get("briefTitle","Trial"),[("NCT ID",i.get("nctId"))])
            return
    except Exception as e:st.warning(str(e))
    with st.expander("Raw Data"):st.json(d)
def papers_text(q):
    data=search_database("Europe PMC Research",q);return "\n\n".join(f"### {re.sub('<[^>]+>','',p.get('title','Paper'))}\n**Year:** {p.get('pubYear','')} | **DOI:** {p.get('doi','')}\n\n{re.sub('<[^>]+>','',(p.get('abstractText') or ''))[:700]}" for p in data.get("resultList",{}).get("result",[])) or "No paper found."
def generate_project(topic):
    topic=topic.strip();title=topic.title().replace("Sonna","Senna").replace("Glycosidase","Glucosidase");papers=[]
    try:papers=get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":topic,"format":"json","pageSize":10,"resultType":"core"}).get("resultList",{}).get("result",[])
    except Exception:papers=[]
    refs=[f"{i}. {p.get('authorString','')} ({p.get('pubYear','')}). {re.sub('<[^>]+>','',p.get('title',''))} DOI: {p.get('doi','')}" for i,p in enumerate(papers,1)]
    lit="\n".join(f"- **{re.sub('<[^>]+>','',p.get('title','Paper'))}** ({p.get('pubYear','')})\n  {re.sub('<[^>]+>','',(p.get('abstractText') or ''))[:500]}" for p in papers) or "No literature found."
    return f"# {title}\n## Abstract\nThis project investigates: {topic}.\n## Introduction\nDiabetes is characterized by high blood glucose. Alpha-glucosidase breaks carbohydrates into glucose; inhibiting it reduces post-meal glucose absorption.\n## Aim\nTo investigate inhibition of alpha-glucosidase by the selected extract.\n## Objectives\n- Prepare extract\n- Screen phytochemicals\n- Determine percentage inhibition\n- Calculate IC50\n- Compare with acarbose\n- Identify compounds and perform docking\n## Literature\n{lit}\n## Compounds\nApigenin, chrysophanol, emodin, rhein, quercetin, kaempferol. Standard: acarbose.\n## Enzyme\nMGAM, UniProt O43451, PDB 3CTT.\n## Methodology\nCollect, dry, grind, extract, concentrate, screen, prepare concentrations, incubate with enzyme, add pNPG, read absorbance at 405 nm, calculate inhibition and IC50.\n## Formula\nPercentage inhibition = [(Control - Sample) / Control] x 100\n## References\n{chr(10).join(refs)}\n"
def local_document(prompt):
    topic=strip_words(prompt,["write","generate","make","create","assignment","document","report","letter","presentation","slides","quiz","with","answers","on","for"]) or prompt
    return f"# {topic.title()}\n## Introduction\nThis document discusses {topic}. It explains the background, importance, major concepts and practical applications.\n## Main Discussion\n- Definition and background of {topic}\n- Key principles and mechanisms\n- Importance in biology, health and research\n- Current applications and examples\n- Challenges and future directions\n## Literature Evidence\n{papers_text(topic)}\n## Conclusion\n{topic.title()} remains important for scientific understanding and future research. More evidence-based studies will improve its application.\n## References\nSearch Europe PMC and PubMed for peer-reviewed references on {topic}.\n"
def gemini(parts):
    if not AI_KEY:raise Exception("GEMINI_API_KEY missing")
    last=""
    for model in [AI_MODEL,"gemini-2.5-flash","gemini-2.0-flash","gemini-1.5-flash"]:
        r=requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",headers={"x-goog-api-key":AI_KEY,"Content-Type":"application/json"},json={"contents":[{"parts":parts}]},timeout=60)
        if r.ok:return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        last=f"{model}: {r.status_code} {r.text[:300]}"
    raise Exception(last)
def ask_ai(prompt):
    history="\n".join(f"{m['role']}: {m['content'][:800]}" for m in st.session_state.chat[-8:])
    text=f"You are BIO, friendly Bio Intelligent Oracle by ATTAH MIRACLE. Motto: {MOTTO}. Reply in {st.session_state.language}. You can write documents, assignments, reports, letters, CV, presentations, tables, quizzes, code, summaries and research. Be warm, clear and scientific.\n{history}\nUser: {prompt}"
    parts=[{"text":text}]
    if st.session_state.uploaded_image:
        mime,data=st.session_state.uploaded_image;parts.append({"inline_data":{"mime_type":mime,"data":data}})
    return gemini(parts)
def ask_ai_safe(prompt,fallback=None):
    try:return ask_ai(prompt)
    except Exception:return fallback() if fallback else local_document(prompt)
def transcribe_audio(audio_file):
    audio_b64=base64.b64encode(audio_file.getvalue()).decode();mime=(audio_file.type or "audio/wav").lower()
    if "wav" in mime:mime="audio/wav"
    elif "mp3" in mime or "mpeg" in mime:mime="audio/mp3"
    elif "ogg" in mime:mime="audio/ogg"
    elif "webm" in mime:mime="audio/webm"
    else:mime="audio/wav"
    return gemini([{"text":"Transcribe this voice exactly. Return only transcription."},{"inline_data":{"mime_type":mime,"data":audio_b64}}]).strip()
def bio_ai_vision(prompt):
    p=prompt.strip();low=p.lower();prot=re.findall(r"\b[ACDEFGHIKLMNPQRSTVWY]{15,}\b",p.upper());nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?",p)]
    if low.startswith("teach me") or low.startswith("lesson"):
        topic=strip_words(p,["teach","me","lesson","on","about"]) or "DNA"
        lessons={"crispr":"## BIO Knowledge Centre 🎓\n### CRISPR\nCRISPR na gene editing technology wey scientists use cut DNA for exact location.\n\n**Main parts:**\n- **Cas9:** enzyme wey cut DNA\n- **Guide RNA:** map wey show Cas9 where to cut\n- **PAM:** small DNA signal, usually NGG, wey Cas9 need before cutting\n- **Repair:** cell repair the cut, fit knock out gene or insert new DNA\n\n**Uses:** disease research, crop improvement, gene therapy research, malaria research.\n\n**Safety:** off-target cut fit happen, so guide design and checking important.\n\nNext lesson fit be **PAM**, **guide RNA design**, or **knockout vs knock-in**. Which one you want? 😊","dna":"## BIO Knowledge Centre 🎓\n### DNA\nDNA na instruction book of life. E get A, T, G, C. Gene na section of DNA wey fit make protein.","protein":"## BIO Knowledge Centre 🎓\n### Protein\nProtein na worker molecule for cell. Enzyme, antibody, hormone and structure na protein work."}
        return lessons.get(topic.lower(),f"## BIO Knowledge Centre 🎓\n**{topic}**\n\n"+papers_text(topic+" biology education"))
    diseases=["cancer","diabetes","malaria","tuberculosis","hiv","ebola","kidney","liver","cardiovascular","neurological","autoimmune"]
    if any(d in low for d in diseases) and any(x in low for x in ["research","disease","target","biomarker","treatment","protein","gene"]):
        q=strip_words(p,["research","disease","for","me","about"]) or p;return f"## Disease Intelligence 🧬\n**Focus:** {q}\n\n"+papers_text(q+" biomarkers therapeutic targets")
    if "protein intelligence" in low or "binding pocket" in low or "active site" in low:
        q=strip_words(p,["protein","intelligence","binding","pocket","active","site","for","of"]) or "alpha glucosidase";return f"## Protein Intelligence\n**Target:** {q}\n\n"+papers_text(q+" protein structure binding pocket")
    if "lipinski" in low or "drug likeness" in low or "drug-likeness" in low:
        if len(nums)<4:return "Type: **Lipinski MW 302 logP 1.5 HBD 5 HBA 7**"
        mw,logp,hbd,hba=nums[:4];checks=[("MW <= 500",mw<=500),("LogP <= 5",logp<=5),("HBD <= 5",hbd<=5),("HBA <= 10",hba<=10)];passed=sum(v for k,v in checks);return "## Lipinski Rule of Five 💊\n"+"\n".join(f"- {'✅' if v else '❌'} {k}" for k,v in checks)+f"\n\n**Passed:** {passed}/4"
    if "admet" in low:
        q=strip_words(p,["admet","for","of","predict"]) or "quercetin";return f"## ADMET: {q}\n\n"+papers_text(q+" ADMET toxicity pharmacokinetics")
    if any(x in low for x in ["natural product","medicinal plant","phytochemical","african plant"]):
        q=strip_words(p,["natural","product","medicinal","plant","phytochemical","search","for"]) or "Senna occidentalis";return f"## Natural Product Intelligence 🌿\n**{q}**\n\n"+papers_text(q+" phytochemical flavonoid alkaloid medicinal")
    if any(x in low for x in ["km","vmax","michaelis","enzyme kinetics"]):return "## Enzyme Kinetics\nv = (Vmax x [S])/(Km+[S])\n\n- Lower Km = higher affinity\n- Competitive: Km up, Vmax same\n- Noncompetitive: Vmax down, Km same\n- Uncompetitive: both down"
    if "epitope" in low or "vaccine candidate" in low:
        if not prot:return "Paste protein sequence for epitope windows 😊"
        seq=prot[0];windows=[seq[i:i+9] for i in range(0,min(len(seq)-8,80),5)];return "## Epitope Candidates 🛡️\n"+"\n".join(f"- `{w}`" for w in windows[:12])
    if any(x in low for x in ["statistics","mean","standard deviation","calculate sd"]):
        if len(nums)<2:return "Send: **statistics 2,4,6,8,10**"
        mean=sum(nums)/len(nums);var=sum((x-mean)**2 for x in nums)/(len(nums)-1);return f"## Statistics 📊\nn {len(nums)}, Mean {mean:.3f}, SD {math.sqrt(var):.3f}, Min {min(nums)}, Max {max(nums)}"
    if any(x in low for x in ["crop","farmer","soil","livestock","agriculture","plant disease"]):return "## Agricultural Intelligence 🌾\n\n"+papers_text(p+" crop soil disease")
    if any(x in low for x in ["environment","biodiversity","water quality","pollution","bioremediation","climate"]):return "## Environmental Intelligence 🌍\n\n"+papers_text(p+" biodiversity environment")
    if "lab result" in low or "blood test" in low:return "## Lab Result Education 🩺\nSend test, value, unit and range. Example glucose 7.2 mmol/L range 3.9-5.5. BIO no diagnose/prescribe."
    if "abstract" in low:
        topic=strip_words(p,["write","abstract","for","on"]) or "Senna occidentalis alpha glucosidase inhibition";return f"## Abstract Draft ✍️\nThis study investigates {topic}. It focuses on biological activity, phytochemical relevance, enzyme inhibition, percentage inhibition, IC50 and therapeutic significance.\n\n**Keywords:** {topic}, IC50, drug discovery"
    if "proposal" in low:
        topic=strip_words(p,["write","proposal","for","on"]) or "Senna occidentalis alpha glucosidase inhibition";return f"## Proposal: {topic.title()}\n1. Introduction\n2. Problem Statement\n3. Aim/Objectives\n4. Literature Review\n5. Methods\n6. Expected Results\n7. Significance\n8. References"
    if "apa" in low:return "Author, A. A. (Year). Title. *Journal, volume*(issue), pages. https://doi.org/xxxx"
    if "african" in low and any(x in low for x in ["research","science","plant","disease","genomics"]):return "## African Scientific Intelligence 🌍👑\n\n"+papers_text(p+" Africa Nigeria")
    return None
def bio_ai_all(prompt):
    p=prompt.strip();low=p.lower();seqs=re.findall(r"\b[ATGCU]{8,}\b",p.upper());prot=re.findall(r"\b[ACDEFGHIKLMNPQRSTVWY]{10,}\b",p.upper());nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?",p)]
    if any(x in low for x in ["dashboard","how many records","stats"]):
        rows=records();cats={}
        for r in rows:cats[r.get("category","Other")]=cats.get(r.get("category","Other"),0)+1
        return f"## BIO Dashboard 😊\nRecords {len(rows)}, Modules {TOTAL}, Groups {len(GROUPS)}, Categories {cats}"
    if "my profile" in low:return f"## Profile 👑\n{st.session_state.name}\n{st.session_state.email}\n{st.session_state.edition}\n{st.session_state.language}"
    if any(x in low for x in ["export","download report"]):return f"You get {len(records())} records. Open Reports and Export 😊"
    if low.startswith("save note") or low.startswith("notebook"):return "Notebook saved ✅" if save_record("Experiment Note","Experiment Notebook",strip_words(p,["save","note","notebook"]),"BIO AI") else "Save failed."
    if "quiz" in low and "answers" not in low:return "## Quiz 🧬\nATP organelle?\nA Nucleus\nB Ribosome\nC Mitochondrion\nD Golgi"
    if low.strip() in ["a","b","c","d"]:return "Correct ✅" if low.strip()=="c" else "Answer C Mitochondrion 😊"
    if "global search" in low:
        q=strip_words(p,["global","search","for"]) or "insulin";return papers_text(q)
    if "nucleotide" in low:
        q=strip_words(p,["search","nucleotide","for"]) or "BRCA1 human";d=search_database("NCBI Nucleotide",q);res=d.get("result",{});return "\n".join(f"- {res[u].get('title')} | {res[u].get('accessionversion')}" for u in res.get("uids",[]))
    if "chembl" in low:
        q=strip_words(p,["search","chembl","drug","for"]) or "aspirin";d=search_database("ChEMBL Drug",q);return "\n".join(f"- {x.get('pref_name') or x.get('molecule_chembl_id')}" for x in d.get("molecules",[]))
    if "ensembl" in low:
        q=strip_words(p,["search","ensembl","gene","for"]) or "BRCA2";d=search_database("Ensembl Gene",q);return f"{d.get('display_name')} {d.get('id')} Chr {d.get('seq_region_name')} {d.get('start')}-{d.get('end')}\n{d.get('description')}"
    if "alphafold" in low:
        acc=(re.findall(r"\b[A-Z][0-9][A-Z0-9]{3}[0-9]\b",p.upper()) or ["P01308"])[0];d=search_database("AlphaFold Structure",acc);x=d[0] if isinstance(d,list) and d else {};return f"AlphaFold {acc}: {x.get('gene')} {x.get('organismScientificName')} {x.get('uniprotDescription')}"
    if "doi" in low or "crossref" in low:
        q=strip_words(p,["search","doi","crossref","for"]) or p;d=search_database("Crossref DOI",q);m=d.get("message",{});return "\n".join(f"- {(x.get('title') or ['Paper'])[0]} | {x.get('DOI')}" for x in m.get("items",[m])[:5])
    if "openalex" in low:
        q=strip_words(p,["search","openalex","for"]) or "gene editing";d=search_database("OpenAlex Research",q);return "\n".join(f"- {x.get('display_name')} ({x.get('publication_year')})" for x in d.get("results",[]))
    if "mutation" in low:
        if len(seqs)<2:return "Give original and mutated DNA 😊"
        diffs=[f"Position {i+1}: {x} → {y}" for i,(x,y) in enumerate(zip(seqs[0],seqs[1])) if x!=y];return "\n".join(diffs) if diffs else "No mutation."
    if "codon" in low:
        if not seqs:return "Paste DNA 😊"
        seq=seqs[0].replace("U","T");codons=[seq[i:i+3] for i in range(0,len(seq)-2,3)];counts={c:codons.count(c) for c in sorted(set(codons))};return f"{counts}\nProtein `{translate(seq)}`"
    if any(x in low for x in ["amino acid","molecular weight","isoelectric","motif","protein stability"]):
        if not prot:return "Paste protein sequence 😊"
        seq=prot[0];mw=sum(AA_MW.get(a,110) for a in seq)-(len(seq)-1)*18.015;counts={a:seq.count(a) for a in sorted(set(seq))};return f"Length {len(seq)}, MW {mw:.2f} Da, {counts}"
    if "knockout" in low:return "Choose exon, guide near start codon, check PAM/off-target, Cas9+guide, PCR/sequencing."
    if "knock in" in low or "knock-in" in low:return "Choose site, guide, donor homology arms, Cas9+guide+donor, select/sequence."
    if "off target" in low:return "Paste guide and DNA; confirm with CRISPOR."
    if any(x in low for x in ["bacteria","virus","culture media","outbreak"]):return papers_text(p)
    if "microbial growth" in low and len(nums)>=3:return f"Cells {nums[0]*(2**(nums[1]/nums[2])):,.0f}"
    if "interaction" in low:return "Tell me two drugs; confirm with pharmacist."
    if "toxicity" in low:return papers_text(p+" toxicity")
    if any(x in low for x in ["symptom","fever","headache","cough"]):return "General info only, no diagnosis. Tell symptoms/duration; emergency go hospital."
    if "nutrition" in low or "diet" in low:return "Protein, vegetables, whole grains, healthy fat, water. Goal?"
    if "emergency" in low:return "🚨 Go hospital/call emergency now for severe signs."
    return None
def process_chat(prompt):
    p=prompt.strip();low=p.lower();st.session_state.chat_pdb="";st.session_state.chat_image=""
    seqs=re.findall(r"\b[ATGCU]{12,}\b",p.upper());nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?",p)];L=LANG[st.session_state.language]
    try:
        if st.session_state.uploaded_text and any(x in low for x in ["summarize","summary","explain","analyze","analyse","read","this file","uploaded"]):return ask_ai_safe(p+"\n\nUploaded file content:\n"+st.session_state.uploaded_text[:8000],lambda:"## Uploaded File Summary\n"+st.session_state.uploaded_text[:3000])
        if st.session_state.uploaded_image and any(x in low for x in ["image","picture","snap","photo","explain","analyze","analyse","what is this","summarize"]):return ask_ai_safe(p,lambda:"Image uploaded ✅ BIO AI vision key needed to explain am.")
        if low in ["hi","hello","hey","how far","sannu","bawo ni","ndewo","bonjour","marhaban","good morning","good afternoon"]:return f"{L['hello']} {st.session_state.name} 😊👑 {L['welcome']} *{MOTTO}.*\n\n{L['explore']}"
        if "motto" in low:return f"**{MOTTO}** 🧬👑"
        if low.startswith("teach me") or low.startswith("lesson"):return bio_ai_vision(p)
        if "abstract" in low or "proposal" in low:return bio_ai_vision(p)
        if any(x in low for x in ["generate document","make document","write assignment","write report","write letter","make cv","write cv","create presentation","make slides","presentation on","quiz with answers","business plan","lesson note","translate","write code","python code","table of","summarize this"]):return ask_ai_safe(p,lambda:local_document(p))
        if "language" in low:return f"Language: **{st.session_state.language}** 🌍"
        if "save" in low and any(x in low for x in ["this","result","project","answer"]):return "Saved ✅" if st.session_state.last_answer and save_record(st.session_state.last_prompt,"BIO AI Chat",st.session_state.last_answer,"BIO AI") else "Nothing to save."
        if any(x in low for x in ["my records","search records"]):
            q=strip_words(p,["search","show","my","records","for"]);rows=[r for r in records() if q.lower() in str(r).lower()] if q else records();return "\n".join(f"- **{r.get('name')}** | {r.get('category')}" for r in rows[:20]) if rows else "No record."
        if any(x in low for x in ["project","generate everything","methodology"]) or ("senna" in low and "glucosidase" in low):
            topic=strip_words(p,["generate","project","everything","for","my","please"]);return generate_project(topic if len(topic)>=15 else "Inhibition of alpha glucosidase enzyme using Senna occidentalis extract")
        if "ic50" in low:return "Open IC50 Calculator module 😊"
        if "orf" in low:
            if not seqs:return "Paste DNA 😊"
            orfs=find_orfs(seqs[0]);return "\n".join(f"- {o[0]} Frame {o[1]} {o[2]}-{o[3]} `{o[5][:80]}`" for o in orfs[:10]) if orfs else "No ORF."
        if "phylogen" in low or "tree" in low:
            if len(seqs)<2:return "Give two sequences 😊"
            return phylo_tree([(f"Seq{i+1}",s) for i,s in enumerate(seqs)])
        if "blast" in low:
            if "check" in low:
                if not st.session_state.blast_rid:return "No RID."
                txt=get_text("https://blast.ncbi.nlm.nih.gov/Blast.cgi",{"CMD":"Get","RID":st.session_state.blast_rid,"FORMAT_TYPE":"Text"});return "Still running 😊" if "Status=WAITING" in txt else txt[:6000]
            if not seqs:return "Paste sequence 😊"
            program="blastp" if "protein" in low else "blastn";r=requests.post("https://blast.ncbi.nlm.nih.gov/Blast.cgi",data={"CMD":"Put","PROGRAM":program,"DATABASE":"nr" if program=="blastp" else "nt","QUERY":seqs[0]},timeout=30);m=re.search(r"RID = (\w+)",r.text)
            if m:st.session_state.blast_rid=m.group(1);return f"BLAST RID `{m.group(1)}`"
            return "BLAST failed."
        if "align" in low:
            if len(seqs)<2:return "Give two sequences 😊"
            aa,bb,ident,score=align(seqs[0][:500],seqs[1][:500]);return f"Identity {ident:.2f}% Score {score}\n```\n{aa}\n{bb}\n```"
        if any(x in low for x in ["crispr","guide","pam"]):
            if not seqs:return "Paste DNA 😊"
            seq=seqs[0].replace("U","T");guides=[seq[i:i+20] for i in range(max(0,len(seq)-22)) if seq[i+21:i+23]=="GG"];return f"PAM {[m.start()+1 for m in re.finditer(r'(?=[ATGC]GG)',seq)]}\nGuides {guides[:10]}"
        if "primer" in low:
            if not seqs:return "Paste DNA 😊"
            seq=seqs[0].replace("U","T");return f"Forward `{seq[:20]}` Reverse `{revcomp(seq)[:20]}`"
        if seqs and any(x in low for x in ["gc","dna","rna","translate","complement","sequence","analyse","analyze"]):
            seq=seqs[0].replace("U","T");return f"Length {len(seq)}, GC {(seq.count('G')+seq.count('C'))/len(seq)*100:.2f}%\nRNA `{seq.replace('T','U')}`\nProtein `{translate(seq)}`"
        if "bmi" in low:return f"BMI {nums[0]/(nums[1]**2):.2f}" if len(nums)>=2 else "BMI weight 70 height 1.7"
        if "dosage" in low or "dose" in low:return f"Dose {nums[0]*nums[1]:.2f} mg" if len(nums)>=2 else "Dosage 10 weight 70"
        if any(x in low for x in ["amr","resistance"]):
            q=strip_words(p,["search","amr","resistance","gene","for"]) or "blaTEM";d=search_database("AMR Resistance Search",q);res=d.get("result",{});return "\n".join(f"- {res[u].get('name')}: {res[u].get('description','')}" for u in res.get("uids",[]))
        if "pathway" in low:
            q=strip_words(p,["search","pathway","kegg","reactome","for"]) or "apoptosis"
            if "kegg" in low:return search_database("KEGG Pathway",q).get("text","")[:3000]
            d=search_database("Reactome Pathway",q);return "\n".join(re.sub("<[^>]+>","",x.get("name","")) for g in d.get("results",[]) for x in g.get("entries",[])[:5])
        if "clinical trial" in low:
            q=strip_words(p,["search","clinical","trial","trials","for"]) or "malaria vaccine";d=search_database("Clinical Trials",q);return "\n".join(s.get("protocolSection",{}).get("identificationModule",{}).get("briefTitle","") for s in d.get("studies",[]))
        if "taxonomy" in low:
            q=strip_words(p,["search","taxonomy","for"]) or "Escherichia coli";d=search_database("NCBI Taxonomy",q);res=d.get("result",{});return "\n".join(f"{res[u].get('scientificname')} {res[u].get('rank')}" for u in res.get("uids",[]))
        pdb=re.search(r"\b[0-9][A-Za-z0-9]{3}\b",p)
        if pdb and any(x in low for x in ["pdb","3d","structure"]):
            pid=pdb.group().upper();st.session_state.chat_pdb=pid;d=search_database("RCSB PDB Structure",pid);return f"## {d.get('struct',{}).get('title','PDB')}\nPDB {pid}\n3D below 👇"
        if "alpha" in low and "glucosidase" in low and any(x in low for x in ["3d","structure","enzyme"]):st.session_state.chat_pdb="3CTT";return "Alpha-Glucosidase MGAM O43451 PDB 3CTT\n3D below 👇"
        if any(x in low for x in ["compound","aspirin","acarbose","apigenin","emodin","quercetin","kaempferol","chrysophanol","rhein"]):
            name=strip_words(p,["show","me","compound","structure","of","search","for"]) or "aspirin";d=search_database("PubChem Compound",name);x=d.get("PropertyTable",{}).get("Properties",[{}])[0]
            if x.get("CID"):st.session_state.chat_image=f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{x['CID']}/PNG"
            return f"{x.get('Title',name)} CID {x.get('CID')} {x.get('MolecularFormula')} MW {x.get('MolecularWeight')}\n`{x.get('CanonicalSMILES')}`"
        if any(x in low for x in ["paper","literature","pubmed"]):
            q=strip_words(p,["find","search","papers","paper","literature","pubmed","for","me"]) or p;return papers_text(q)
        if any(x in low for x in ["gene","tp53","brca"]):
            q=strip_words(p,["search","show","me","gene","for"]) or "TP53";d=search_database("NCBI Gene",q);res=d.get("result",{});return "\n\n".join(f"{res[u].get('name')}\n{res[u].get('description','')}\n{res[u].get('summary','')}" for u in res.get("uids",[])[:3])
        if any(x in low for x in ["protein","uniprot"]):
            q=strip_words(p,["search","show","me","protein","uniprot","for"]) or "insulin human";d=search_database("UniProt Protein",q);return "\n\n".join(f"{x.get('proteinDescription',{}).get('recommendedName',{}).get('fullName',{}).get('value','Protein')} {x.get('primaryAccession')}\n`{x.get('sequence',{}).get('value','')[:400]}`" for x in d.get("results",[])[:3])
        vision=bio_ai_vision(p)
        if vision:return vision
        ans=bio_ai_all(p)
        if ans:return ans
        return ask_ai_safe(p,lambda:papers_text(p))
    except Exception as e:return f"Sorry 😊 BIO error: {e}"
for k,v in {"user":None,"email":"","name":"","edition":"Professional","language":"Nigerian Pidgin","db_result":None,"db_query":"","db_module":"","blast_rid":"","project":"","project_topic":"","chat":[],"last_answer":"","last_prompt":"","chat_pdb":"","chat_image":"","pending_prompt":"","uploaded_text":"","uploaded_image":None}.items():
    if k not in st.session_state:st.session_state[k]=v
st.markdown(f"""<div class="bio-hero"><span class="bio-badge">🧬 BIO AI • {st.session_state.language}</span><h2>BIO — Bio Intelligent Oracle</h2><p><i>{MOTTO}</i></p><p>{TOTAL} Modules • {len(GROUPS)} Groups • Voice • Camera • Documents • Green Presentations • Research</p><p>Built by <b>ATTAH MIRACLE 👑</b></p></div>""",unsafe_allow_html=True)
if not URL or not KEY:st.error("BIO database connection is not configured.");st.stop()
if not st.session_state.user:
    st.session_state.language=st.selectbox("🌍 Language",list(LANG.keys()),index=list(LANG.keys()).index(st.session_state.language))
    t1,t2,t3=st.tabs(["Login","Sign Up","Forgot Password"])
    with t1:
        name=st.text_input("Full name",key="ln");email=st.text_input("Email",key="le");pw=st.text_input("Password",type="password",key="lp");ed=st.selectbox("Edition",["Public","Professional","Institution"],key="led")
        if st.button("Login"):
            r=requests.post(f"{URL}/auth/v1/token?grant_type=password",headers=H,json={"email":email,"password":pw},timeout=20)
            if r.ok:st.session_state.user=r.json();st.session_state.email=email;st.session_state.name=name;st.session_state.edition=ed;st.rerun()
            else:st.error("Login failed.")
    with t2:
        name=st.text_input("Full name",key="sn");email=st.text_input("Email",key="se");pw=st.text_input("Password",type="password",key="sp");ed=st.selectbox("Edition",["Public","Professional","Institution"],key="sed")
        if st.button("Create Account"):
            r=requests.post(f"{URL}/auth/v1/signup",headers=H,json={"email":email,"password":pw,"data":{"full_name":name,"edition":ed}},timeout=20);_=st.success("Account created ✅") if r.ok else st.error(r.text)
    with t3:
        email=st.text_input("Email",key="fe")
        if st.button("Send Reset Email"):
            r=requests.post(f"{URL}/auth/v1/recover",headers=H,json={"email":email},timeout=20);_=st.success("Reset sent ✅") if r.ok else st.error(r.text)
    st.stop()
st.sidebar.markdown(f"## 🧬 BIO\n*{MOTTO}*")
st.session_state.language=st.sidebar.selectbox("🌍 Language",list(LANG.keys()),index=list(LANG.keys()).index(st.session_state.language));L=LANG[st.session_state.language]
st.sidebar.success(f"👑 {st.session_state.name}\n\n{st.session_state.email}");st.sidebar.caption("🟢 BIO AI Online" if AI_KEY else "🟡 BIO Local Mode")
if st.sidebar.button("🆕 New Chat"):st.session_state.chat=[];st.session_state.last_answer="";st.session_state.last_prompt="";st.session_state.chat_pdb="";st.session_state.chat_image="";st.rerun()
group=st.sidebar.selectbox("BIO Groups",list(GROUPS.keys()));module=st.sidebar.selectbox("BIO Modules",GROUPS[group])
if st.sidebar.button("Logout"):st.session_state.user=None;st.rerun()
st.header(module);st.caption(f"{group} • {st.session_state.language} • {MOTTO}")
if module=="BIO AI Chat":
    st.markdown(f"""<div class="bio-hero"><span class="bio-badge">Friendly AI • {st.session_state.language}</span><h2>{L['hello']} {st.session_state.name} 😊</h2><p>{L['welcome']}<br><i>{MOTTO}</i></p><p>{L['explore']}</p></div>""",unsafe_allow_html=True)
    suggestions=["Generate my Senna project","Write assignment on CRISPR gene editing","Create presentation on DNA","Show alpha glucosidase 3D","Teach me CRISPR","Write letter to my lecturer","Quiz with answers on protein","Search AMR blaTEM"]
    cols=st.columns(2)
    for i,s in enumerate(suggestions):
        if cols[i%2].button(s,key=f"suggest{i}",use_container_width=True):st.session_state.pending_prompt=s;st.rerun()
    if not st.session_state.chat:st.session_state.chat=[{"role":"assistant","content":f"{L['hello']} {st.session_state.name} 😊👑 {L['welcome']} *{MOTTO}.*\n\n{L['explore']}"}]
    for idx,msg in enumerate(st.session_state.chat):
        with st.chat_message(msg["role"],avatar="🧬" if msg["role"]=="assistant" else "👑"):
            st.markdown(msg["content"])
            if msg["role"]=="assistant" and idx==len(st.session_state.chat)-1 and st.session_state.last_answer:
                if st.session_state.chat_image:st.image(st.session_state.chat_image,width=420)
                if st.session_state.chat_pdb:show_3d(f"https://files.rcsb.org/download/{st.session_state.chat_pdb}.pdb",st.session_state.chat_pdb)
                answer_tools(st.session_state.last_answer,st.session_state.last_prompt or "BIO Answer")
    st.markdown('<div id="bio-latest"></div>',unsafe_allow_html=True);scroll_bottom()
    c1,c2,c3=st.columns(3)
    if c1.button("🆕 New Chat",use_container_width=True):st.session_state.chat=[];st.session_state.last_answer="";st.rerun()
    chat_export="\n\n".join(f"{m['role'].upper()}: {m['content']}" for m in st.session_state.chat)
    c2.download_button("📤 Export Chat",chat_export,"bio_chat.txt","text/plain",use_container_width=True)
    if c3.button("🗑️ Clear",use_container_width=True):st.session_state.chat=[];st.session_state.last_answer="";st.session_state.chat_pdb="";st.session_state.chat_image="";st.rerun()
    try:chat_value=st.chat_input(L["ask"],accept_file="multiple",accept_audio=True,file_type=["png","jpg","jpeg","webp","pdf","txt","csv","fasta","fa","md","docx","pptx","xlsx"])
    except TypeError:
        try:chat_value=st.chat_input(L["ask"],accept_file="multiple",file_type=["png","jpg","jpeg","webp","pdf","txt","csv","fasta","fa","md"])
        except TypeError:chat_value=st.chat_input(L["ask"])
    prompt="";uploaded_files=[];audio_file=None
    if chat_value:
        if isinstance(chat_value,str):prompt=chat_value
        else:prompt=getattr(chat_value,"text","") or "";uploaded_files=getattr(chat_value,"files",[]) or [];audio_file=getattr(chat_value,"audio",None)
    if uploaded_files:
        for uploaded in uploaded_files:st.session_state.uploaded_text=read_upload(uploaded)
        if not prompt and not audio_file:prompt="Summarize and explain this uploaded file"
    if audio_file:
        st.audio(audio_file)
        if AI_KEY:
            with st.spinner("🎙️ BIO dey listen..."):
                try:prompt=transcribe_audio(audio_file);st.info(f"🎙️ BIO heard: {prompt}")
                except Exception as e:st.error(f"Voice reading failed: {e}")
        else:st.warning("Add GEMINI_API_KEY for voice reading.")
    if st.session_state.pending_prompt:prompt=st.session_state.pending_prompt;st.session_state.pending_prompt=""
    if prompt:
        real={"Generate my Senna project":"Generate my Senna occidentalis alpha glucosidase project","Show alpha glucosidase 3D":"Show alpha glucosidase 3D structure"}.get(prompt,prompt)
        st.session_state.chat.append({"role":"user","content":prompt})
        with st.spinner(L["thinking"]+" 💭"):answer=process_chat(real)
        st.session_state.chat.append({"role":"assistant","content":answer});st.session_state.last_answer=answer;st.session_state.last_prompt=prompt;st.rerun()
elif module in ["Document Studio","Presentation Studio","Spreadsheet Studio"]:
    st.subheader("📄 BIO Document Studio")
    doc_type=st.selectbox("Document type",["Assignment","Research Report","Proposal","Abstract","Formal Letter","CV","Quiz with Answers","Presentation","Business Plan","Lesson Note","Summary","Table"])
    topic=st.text_input("Topic",st.session_state.last_prompt or "Senna occidentalis alpha glucosidase inhibition")
    uploaded=st.file_uploader("📸 Upload source file",type=["png","jpg","jpeg","webp","pdf","txt","csv","fasta","fa","md"])
    if uploaded:st.session_state.uploaded_text=read_upload(uploaded)
    details=st.text_area("Extra details",st.session_state.uploaded_text[:4000] if st.session_state.uploaded_text else "")
    if st.button("✨ Generate Document"):
        prompt=f"Write a complete {doc_type} on {topic}. Details: {details}. Use headings, clear paragraphs, bullet points where needed."
        with st.spinner(L["thinking"]):st.session_state.project=ask_ai_safe(prompt,lambda:local_document(prompt));st.session_state.project_topic=f"{doc_type}: {topic}"
    if st.session_state.project:st.markdown(st.session_state.project);answer_tools(st.session_state.project,st.session_state.project_topic);scroll_bottom()
elif module=="BIO AI Assistant":
    topic=st.text_area("Project topic","Inhibition of alpha glucosidase enzyme using Senna occidentalis extract")
    uploaded=st.file_uploader("📸 Snap / Upload supporting file",type=["png","jpg","jpeg","webp","pdf","txt","csv","fasta","fa","md"])
    if uploaded:st.session_state.uploaded_text=read_upload(uploaded)
    if st.button("🤖 Generate Everything"):
        with st.spinner(L["thinking"]):st.session_state.project=generate_project(topic);st.session_state.project_topic=topic
    if st.session_state.project:st.markdown(st.session_state.project);answer_tools(st.session_state.project,st.session_state.project_topic);scroll_bottom()
elif module=="FASTA Analyzer":
    uploaded=st.file_uploader("Upload FASTA",type=["fasta","fa","txt"]);text=uploaded.read().decode(errors="ignore") if uploaded else st.text_area("Paste FASTA",">Seq1\nATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
    for name,seq in parse_fasta(text):card(name,[("Length",len(seq)),("GC %",f"{(seq.count('G')+seq.count('C'))/max(len(seq),1)*100:.2f}"),("Protein",translate(seq))]);st.code(seq[:2000])
    answer_tools(text,"FASTA Analysis");scroll_bottom()
elif module=="ORF Finder":
    seq=clean(st.text_area("DNA sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAGTAA"));min_len=st.number_input("Minimum ORF bp",9,3000,30);orfs=find_orfs(seq,int(min_len));st.metric("ORFs",len(orfs))
    for o in orfs[:20]:card(f"ORF {o[2]}-{o[3]}",[("Strand",o[0]),("Frame",o[1]),("Protein",o[5])]);st.code(o[4])
    answer_tools(str(orfs[:10]),"ORF Finder");scroll_bottom()
elif module=="Phylogenetic Tree Builder":
    text=st.text_area("Paste FASTA",">Human\nATGGCCATTGTAATGGGC\n>Mouse\nATGGCCATTGTAATGGAC\n>Fish\nATGGCCATTGTAATAGGC");items=[(n.split()[0],s) for n,s in parse_fasta(text) if s]
    if len(items)>=2:
        for a,sa in items:st.write(a,{b:f"{sum(x==y for x,y in zip(sa,sb))/max(min(len(sa),len(sb)),1)*100:.1f}%" for b,sb in items})
        tree=phylo_tree(items);st.code(tree);answer_tools(tree,"Phylogenetic Tree");scroll_bottom()
elif module=="IC50 Calculator":
    control=st.number_input("Control absorbance",0.001,5.0,1.0);conc_text=st.text_input("Concentrations","0.1,0.2,0.4,0.8,1.0");abs_text=st.text_input("Absorbance","0.85,0.70,0.52,0.35,0.25")
    try:
        concs=[float(x) for x in conc_text.split(",")];abss=[float(x) for x in abs_text.split(",")];inhibs=[(control-a)/control*100 for a in abss]
        for c,a,i in zip(concs,abss,inhibs):st.write(f"{c} mg/mL: {i:.2f}%")
        st.line_chart({"Inhibition":inhibs});ic50=ic50_calc(concs,inhibs)
        if ic50:st.metric("IC50 mg/mL",f"{ic50:.4f}")
        answer_tools(f"Concentrations {concs}\nInhibition {inhibs}\nIC50 {ic50}","IC50 Calculator");scroll_bottom()
    except Exception as e:st.error(str(e))
elif module=="BLAST Search":
    program=st.selectbox("Program",["blastn","blastp"]);seq=st.text_area("Sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
    if st.button("Submit BLAST"):
        r=requests.post("https://blast.ncbi.nlm.nih.gov/Blast.cgi",data={"CMD":"Put","PROGRAM":program,"DATABASE":"nt" if program=="blastn" else "nr","QUERY":seq},timeout=30);m=re.search(r"RID = (\w+)",r.text)
        if m:st.session_state.blast_rid=m.group(1);st.success(m.group(1))
        else:st.error("BLAST failed")
    rid=st.text_input("RID",st.session_state.blast_rid)
    if st.button("Check") and rid:
        txt=get_text("https://blast.ncbi.nlm.nih.gov/Blast.cgi",{"CMD":"Get","RID":rid,"FORMAT_TYPE":"Text"});st.code("Still running" if "Status=WAITING" in txt else txt[:12000]);answer_tools(txt[:12000],"BLAST Result");scroll_bottom()
elif group=="Databases & Research":
    examples={"Global Search":"insulin","NCBI Gene":"TP53","NCBI Nucleotide":"BRCA1 human","NCBI Taxonomy":"Escherichia coli","PubMed Research":"CRISPR cancer","UniProt Protein":"insulin human","RCSB PDB Structure":"1CRN","AlphaFold Structure":"P01308","PubChem Compound":"aspirin","ChEMBL Drug":"aspirin","Ensembl Gene":"BRCA2","Europe PMC Research":"malaria vaccine","Crossref DOI":"10.1038/nature12373","OpenAlex Research":"gene editing","Reactome Pathway":"apoptosis","KEGG Pathway":"cancer","AMR Resistance Search":"blaTEM","Clinical Trials":"malaria vaccine"}
    q=st.text_input("Search database",examples.get(module,""))
    if st.button("🔎 Retrieve Data"):
        try:
            with st.spinner("Retrieving..."):st.session_state.db_result=search_database(module,q);st.session_state.db_query=q;st.session_state.db_module=module
        except Exception as e:st.error(str(e));st.session_state.db_result=None
    if st.session_state.db_result is not None and st.session_state.db_module==module:show_result(module,st.session_state.db_result);answer_tools(json.dumps(st.session_state.db_result,indent=2)[:12000],f"{module}: {st.session_state.db_query}");scroll_bottom()
elif module in ["Dashboard","Admin Dashboard"]:
    rows=records();c1,c2,c3,c4=st.columns(4);c1.metric("Records",len(rows));c2.metric("Modules",TOTAL);c3.metric("Groups",len(GROUPS));c4.metric("Languages",len(LANG));st.caption("🟢 BIO AI Online" if AI_KEY else "🟡 BIO Local Mode")
    cats={}
    for r in rows:cats[r.get("category","Other")]=cats.get(r.get("category","Other"),0)+1
    if cats:st.bar_chart(cats)
    for r in rows[:20]:card(r.get("name"),[("Category",r.get("category")),("Details",(r.get("details") or "")[:500])])
elif module=="Reports and Export":
    rows=records();st.metric("Records",len(rows))
    if rows:
        out=io.StringIO();w=csv.DictWriter(out,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows);st.download_button("⬇️ CSV",out.getvalue(),"bio_records.csv","text/csv");answer_tools("\n\n".join(str(r) for r in rows),"BIO Report")
elif module=="My Profile":
    name=st.text_input("Full name",st.session_state.name);st.text_input("Email",st.session_state.email,disabled=True);ed=st.selectbox("Edition",["Public","Professional","Institution"],index=["Public","Professional","Institution"].index(st.session_state.edition))
    if st.button("Save Profile"):
        r=api("POST","/rest/v1/profiles",{"email":st.session_state.email,"full_name":name,"edition":ed});_=st.success("Saved ✅") if r.ok else st.error(r.text)
elif module=="My Records Search & Edit":
    q=st.text_input("Search records")
    for r in [x for x in records() if q.lower() in str(x).lower()]:
        with st.expander(f"{r.get('name')} | {r.get('category')}"):
            n=st.text_input("Name",r.get("name",""),key=f"n{r['id']}");d=st.text_area("Details",r.get("details",""),key=f"d{r['id']}");e=st.text_area("Evidence",r.get("evidence",""),key=f"e{r['id']}");answer_tools(d,n);c1,c2=st.columns(2)
            if c1.button("Update",key=f"u{r['id']}"):
                x=api("PATCH",f"/rest/v1/records?id=eq.{r['id']}",{"name":n,"details":d,"evidence":e});_=st.success("Updated") if x.ok else st.error(x.text)
            if c2.button("Delete",key=f"x{r['id']}"):
                x=api("DELETE",f"/rest/v1/records?id=eq.{r['id']}");_=st.success("Deleted") if x.ok else st.error(x.text)
elif module=="Sequence Alignment Tool":
    a=clean(st.text_area("Sequence 1","ATGGCCATTGTAATGGGC"));b=clean(st.text_area("Sequence 2","ATGGCCATTGTAATGGAC"))
    if a and b:
        aa,bb,ident,score=align(a[:500],b[:500]);st.metric("Identity %",f"{ident:.2f}");st.code(aa+"\n"+bb);answer_tools(f"Identity {ident:.2f}%\n{aa}\n{bb}","Sequence Alignment");scroll_bottom()
elif group in ["DNA & Genetics","CRISPR & Gene Editing"]:
    uploaded=st.file_uploader("📸 Upload DNA file",type=["txt","fasta","fa","csv"]);seq=clean(read_upload(uploaded) if uploaded else st.text_area("DNA sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"))
    if seq:
        c1,c2,c3=st.columns(3);c1.metric("Length",len(seq));c2.metric("GC %",f"{(seq.count('G')+seq.count('C'))/len(seq)*100:.2f}");c3.metric("Protein Length",len(translate(seq)));st.bar_chart({b:seq.count(b) for b in "ATGC"});st.code("RNA: "+seq.replace("T","U"));st.code("Protein: "+translate(seq));st.write("PAM:",[m.start()+1 for m in re.finditer(r"(?=[ATGC]GG)",seq)]);st.write("Guides:",[seq[i:i+20] for i in range(max(0,len(seq)-22)) if seq[i+21:i+23]=="GG"][:10]);answer_tools(f"DNA {seq}\nRNA {seq.replace('T','U')}\nProtein {translate(seq)}",module);scroll_bottom()
elif group=="Protein & Structure":
    seq=clean(st.text_area("Protein sequence","MKTAYIAKQRQISFVKSHFSRQDILDLWIYHTQGYFP"))
    if seq:st.metric("Length",len(seq));st.metric("MW Da",f"{sum(AA_MW.get(a,110) for a in seq)-(len(seq)-1)*18.015:.2f}");st.bar_chart({a:seq.count(a) for a in sorted(set(seq))});answer_tools(seq,module);scroll_bottom()
elif module=="BMI and Wellness Calculator":
    w=st.number_input("Weight kg",1.0,300.0,70.0);h=st.number_input("Height m",0.5,2.5,1.7);st.metric("BMI",f"{w/(h*h):.2f}");answer_tools(f"BMI {w/(h*h):.2f}","BMI")
elif module=="Dosage Calculator":
    dose=st.number_input("Dose mg/kg",0.0,1000.0,10.0);w=st.number_input("Weight kg",1.0,300.0,70.0);st.metric("Total mg",dose*w);answer_tools(f"Total dose {dose*w} mg","Dosage")
elif module=="Microbial Growth Calculator":
    n0=st.number_input("Starting cells",1.0,1e12,1000.0);t=st.number_input("Hours",0.0,100.0,5.0);g=st.number_input("Generation time",0.1,10.0,0.5);st.metric("Cells",f"{n0*(2**(t/g)):,.0f}");answer_tools(f"Cells {n0*(2**(t/g)):,.0f}","Microbial Growth")
elif module=="Biology Quiz":
    ans=st.radio("ATP organelle?",["Nucleus","Ribosome","Mitochondrion","Golgi"])
    if st.button("Check"):_=st.success("Correct ✅") if ans=="Mitochondrion" else st.error("Mitochondrion")
else:
    st.info(f"{module} workspace • {MOTTO}");uploaded=st.file_uploader("📸 Snap / Upload file",type=["png","jpg","jpeg","webp","pdf","txt","csv","fasta","fa","md"])
    if uploaded:st.session_state.uploaded_text=read_upload(uploaded)
    title=st.text_input("Title");details=st.text_area("Details",st.session_state.uploaded_text[:4000] if st.session_state.uploaded_text else "");evidence=st.text_area("Evidence")
    if details:answer_tools(details,title or module)
    if st.button("Save Record"):save_record(title or module,module,details,evidence)
