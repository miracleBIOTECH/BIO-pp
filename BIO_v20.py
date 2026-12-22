import streamlit as st,requests,re,json,csv,io,math
import streamlit.components.v1 as components
st.set_page_config(page_title="BIO - Bio Intelligent Oracle",layout="wide",page_icon="🧬")
try:st.set_option("runner.magicEnabled",False)
except Exception:pass
MOTTO="Unveiling the Mystery of Life"
st.markdown("""
<style>
.stApp{background:linear-gradient(180deg,#06150e,#0b2418);color:#eafff2}
section[data-testid="stSidebar"]{background:#041a10}
h1,h2,h3{color:#7CFFB2!important}
.stButton>button{background:#00c853;color:white;border-radius:12px;font-weight:700;border:0}
.stTextInput input,.stTextArea textarea{background:#102e20;color:white;border-radius:10px}
div[data-testid="stMetric"]{background:#102e20;padding:15px;border-radius:15px;border:1px solid #00c853}
div[data-testid="stChatMessage"]{background:#0d2a1b;border:1px solid #14532d;border-radius:16px;padding:10px}
</style>""",unsafe_allow_html=True)

URL=st.secrets.get("SUPABASE_URL","").rstrip("/");KEY=st.secrets.get("SUPABASE_KEY","")
GEMINI_KEY=st.secrets.get("GEMINI_API_KEY","");GEMINI_MODEL=st.secrets.get("GEMINI_MODEL","gemini-2.0-flash")
H={"apikey":KEY,"Authorization":f"Bearer {KEY}","Content-Type":"application/json","Prefer":"return=representation"}

GROUPS={
"BIO AI":["BIO AI Chat","BIO AI Assistant"],
"Databases & Research":["Global Search","NCBI Gene","NCBI Nucleotide","NCBI Taxonomy","PubMed Research","UniProt Protein","RCSB PDB Structure","AlphaFold Structure","PubChem Compound","ChEMBL Drug","Ensembl Gene","Europe PMC Research","Crossref DOI","OpenAlex Research","Reactome Pathway","KEGG Pathway","AMR Resistance Search","Clinical Trials","BLAST Search"],
"DNA & Genetics":["DNA Sequence Analyzer","RNA Transcription Tool","Protein Translation Tool","GC Content Calculator","DNA Complement Finder","Mutation Detector","Codon Usage Analyzer","Sequence Alignment Tool","Primer Design Assistant","FASTA Analyzer","ORF Finder","Phylogenetic Tree Builder"],
"Protein & Structure":["Protein Sequence Analyzer","Amino Acid Composition","Molecular Weight Calculator","Isoelectric Point Calculator","Protein Stability Checker","Motif Finder","Protein Structure Assistant"],
"CRISPR & Gene Editing":["CRISPR Guide RNA Designer","PAM Site Finder","Off Target Checker","Gene Knockout Assistant","Gene Knock In Assistant","CRISPR Experiment Records"],
"Microbiology & AMR":["Bacteria Identifier Assistant","Virus Information Assistant","AMR Resistance Tracker","Resistance Gene Finder","Antibiotic Sensitivity Records","Culture Media Assistant","Microbial Growth Calculator","Infection Outbreak Records"],
"Drug Discovery & Pharmacy":["Drug Candidate Records","Compound Analyzer","Drug Interaction Checker","Toxicity Risk Assistant","Dosage Calculator","Pharmacokinetics Assistant","Natural Product Finder","IC50 Calculator"],
"Health Assistant":["Symptom Guidance Assistant","BMI and Wellness Calculator","Vital Signs Tracker","Health Records","Nutrition Assistant","Emergency Health Information"],
"Research & My Records":["Dashboard","Admin Dashboard","My Profile","My Records Search & Edit","Experiment Notebook","Research Project Tracker","Literature Assistant","Biology Quiz","Reports and Export"]}

CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
AA_MW={"A":89.1,"R":174.2,"N":132.1,"D":133.1,"C":121.2,"Q":146.2,"E":147.1,"G":75.1,"H":155.2,"I":131.2,"L":131.2,"K":146.2,"M":149.2,"F":165.2,"P":115.1,"S":105.1,"T":119.1,"W":204.2,"Y":181.2,"V":117.1}

def clean(s):return re.sub(r"[^A-Za-z]","",s or "").upper()
def translate(dna):return "".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3))
def revcomp(s):return s.translate(str.maketrans("ATGC","TACG"))[::-1]
def api(m,p,data=None,params=None):return requests.request(m,f"{URL}{p}",headers=H,json=data,params=params,timeout=20)
def save_record(t,c,d,e=""):
    r=api("POST","/rest/v1/records",{"user_email":st.session_state.email,"name":t,"category":c,"details":d,"evidence":e})
    _=st.success("Saved ✅") if r.ok else st.error(r.text)
    return r.ok
def records():
    r=api("GET","/rest/v1/records",params={"user_email":f"eq.{st.session_state.email}","select":"*","order":"id.desc"})
    return r.json() if r.ok else []
def get_json(u,params=None):
    r=requests.get(u,params=params,headers={"Accept":"application/json","User-Agent":"BIO-App"},timeout=30);r.raise_for_status();return r.json()
def get_text(u,params=None):
    r=requests.get(u,params=params,headers={"User-Agent":"BIO-App"},timeout=30);r.raise_for_status();return r.text
def ncbi(db,q):
    ids=get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",{"db":db,"term":q,"retmode":"json","retmax":5})["esearchresult"]["idlist"]
    if not ids:return {"message":"No result found"}
    return get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",{"db":db,"id":",".join(ids),"retmode":"json"})
def gene_sequence(x):
    g=(x.get("genomicinfo") or [{}])[0];acc=g.get("chraccver");a=g.get("chrstart");b=g.get("chrstop")
    if not acc or a is None or b is None:return "DNA sequence not available."
    return get_text("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
      {"db":"nuccore","id":acc,"seq_start":min(a,b)+1,"seq_stop":max(a,b)+1,"strand":2 if a>b else 1,"rettype":"fasta","retmode":"text"})[:8000]
def nucleotide_sequence(uid):
    return get_text("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi",
      {"db":"nuccore","id":uid,"rettype":"fasta","retmode":"text"})[:8000]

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
    if module=="UniProt Protein":
        return get_json("https://rest.uniprot.org/uniprotkb/search",{"query":q,"format":"json","size":5,"fields":"accession,id,protein_name,gene_names,organism_name,length,sequence"})
    if module=="RCSB PDB Structure":return get_json(f"https://data.rcsb.org/rest/v1/core/entry/{q.upper()}")
    if module=="AlphaFold Structure":return get_json(f"https://alphafold.ebi.ac.uk/api/prediction/{q.upper()}")
    if module=="PubChem Compound":
        return get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{requests.utils.quote(q)}/property/Title,MolecularFormula,MolecularWeight,CanonicalSMILES,IUPACName/JSON")
    if module=="ChEMBL Drug":return get_json("https://www.ebi.ac.uk/chembl/api/data/molecule/search.json",{"q":q,"limit":5})
    if module=="Ensembl Gene":return get_json(f"https://rest.ensembl.org/lookup/symbol/homo_sapiens/{requests.utils.quote(q)}",{"content-type":"application/json","expand":1})
    if module=="Europe PMC Research":return get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":q,"format":"json","pageSize":5,"resultType":"core"})
    if module=="Crossref DOI":
        if q.startswith("10."):return get_json(f"https://api.crossref.org/works/{requests.utils.quote(q,safe='')}")
        return get_json("https://api.crossref.org/works",{"query":q,"rows":5})
    if module=="OpenAlex Research":return get_json("https://api.openalex.org/works",{"search":q,"per-page":5})
    if module=="Reactome Pathway":return get_json("https://reactome.org/ContentService/search/query",{"query":q,"species":"Homo sapiens","types":"Pathway"})
    if module=="KEGG Pathway":return {"text":get_text(f"https://rest.kegg.jp/find/pathway/{requests.utils.quote(q)}")}
    if module=="Clinical Trials":return get_json("https://clinicaltrials.gov/api/v2/studies",{"query.term":q,"pageSize":5,"format":"json"})
    return {"message":"Database not found"}

def card(title,lines):
    with st.container(border=True):
        st.subheader(str(title))
        for k,v in lines:
            if v not in [None,"",[],{}]:st.write(f"**{k}:** {v}")
def show_3d(pdb_url,title="Protein Structure"):
    st.write(f"**🧬 3D Structure: {title}**")
    try:
        pdb_text=requests.get(pdb_url,timeout=30).text
        if "ATOM" not in pdb_text:st.error("PDB file could not be downloaded.");return
        html=f"""
        <script src="https://cdnjs.cloudflare.com/ajax/libs/3Dmol/2.4.2/3Dmol-min.js"></script>
        <div id="viewer" style="width:100%;height:500px;position:relative;background:#071a12;border-radius:15px;"></div>
        <script>
        let pdbData={json.dumps(pdb_text)};
        let viewer=$3Dmol.createViewer("viewer",{{backgroundColor:"#071a12"}});
        viewer.addModel(pdbData,"pdb");viewer.setStyle({{}},{{cartoon:{{color:"spectrum"}}}});
        viewer.zoomTo();viewer.render();viewer.spin(true);
        </script>"""
        components.html(html,height=520)
    except Exception as e:st.error(f"3D failed: {e}")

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
                x=res.get(uid,{});org=x.get("organism",{});authors=", ".join(a.get("name","") for a in x.get("authors",[]))
                card(x.get("name") or x.get("title") or x.get("scientificname") or f"ID {uid}",[
                  ("Description",x.get("description")),("ID",uid),("Chromosome",x.get("chromosome")),
                  ("Organism",org.get("scientificname") if isinstance(org,dict) else org),("Rank",x.get("rank")),
                  ("Division",x.get("division")),("Accession",x.get("accessionversion")),("Length",x.get("slen")),
                  ("Journal",x.get("fulljournalname") or x.get("source")),("Published",x.get("pubdate")),
                  ("Authors",authors),("Summary",x.get("summary"))])
                if module in ["NCBI Gene","AMR Resistance Search"] and st.button("🧬 Retrieve Gene DNA Code",key=f"gene{module}{uid}"):
                    try:
                        with st.spinner("Retrieving..."):st.code(gene_sequence(x))
                    except Exception as e:st.error(str(e))
                if module=="NCBI Nucleotide" and st.button("🧬 Retrieve DNA Code",key=f"nuc{uid}"):
                    try:
                        with st.spinner("Retrieving..."):st.code(nucleotide_sequence(uid))
                    except Exception as e:st.error(str(e))
            return
        if module=="UniProt Protein":
            for x in d.get("results",[]):
                name=x.get("proteinDescription",{}).get("recommendedName",{}).get("fullName",{}).get("value","Protein")
                genes=", ".join(g.get("geneName",{}).get("value","") for g in x.get("genes",[]))
                card(name,[("Accession",x.get("primaryAccession")),("ID",x.get("uniProtkbId")),("Gene",genes),
                  ("Organism",x.get("organism",{}).get("scientificName")),("Length",x.get("sequence",{}).get("length"))])
                seq=x.get("sequence",{}).get("value","")
                if seq:st.code(seq)
                acc=x.get("primaryAccession")
                if acc and st.button("🧬 View 3D",key=f"3d{acc}"):show_3d(f"https://alphafold.ebi.ac.uk/files/AF-{acc}-F1-model_v4.pdb",acc)
            return
        if module=="RCSB PDB Structure":
            info=d.get("rcsb_entry_info",{});pid=d.get("entry",{}).get("id")
            card(d.get("struct",{}).get("title","PDB"),[("PDB ID",pid),("Method",", ".join(info.get("experimental_method",[]))),
              ("Resolution",info.get("resolution_combined")),("Weight",info.get("molecular_weight"))])
            if pid:show_3d(f"https://files.rcsb.org/download/{pid}.pdb",pid)
            return
        if module=="AlphaFold Structure":
            for x in d if isinstance(d,list) else [d]:
                card(x.get("uniprotId","AlphaFold"),[("Accession",x.get("uniprotAccession")),("Gene",x.get("gene")),
                  ("Organism",x.get("organismScientificName")),("Description",x.get("uniprotDescription"))])
                if x.get("pdbUrl"):show_3d(x["pdbUrl"],x.get("uniprotId","AlphaFold"))
            return
        if module=="PubChem Compound":
            for x in d.get("PropertyTable",{}).get("Properties",[]):
                card(x.get("Title","Compound"),[("CID",x.get("CID")),("Formula",x.get("MolecularFormula")),
                  ("MW",x.get("MolecularWeight")),("SMILES",x.get("CanonicalSMILES")),("IUPAC",x.get("IUPACName"))])
                if x.get("CID"):st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{x['CID']}/PNG",width=420)
            return
        if module=="ChEMBL Drug":
            for x in d.get("molecules",[]):
                p=x.get("molecule_properties") or {};s=x.get("molecule_structures") or {}
                card(x.get("pref_name") or x.get("molecule_chembl_id"),[("ChEMBL ID",x.get("molecule_chembl_id")),
                  ("Formula",p.get("full_molformula")),("MW",p.get("full_mwt")),("SMILES",s.get("canonical_smiles"))])
                if x.get("molecule_chembl_id"):st.image(f"https://www.ebi.ac.uk/chembl/api/data/image/{x['molecule_chembl_id']}.svg",width=420)
            return
        if module=="Ensembl Gene":
            card(d.get("display_name","Gene"),[("ID",d.get("id")),("Description",d.get("description")),
              ("Chromosome",d.get("seq_region_name")),("Start",d.get("start")),("End",d.get("end")),("Species",d.get("species"))]);return
        if module=="Europe PMC Research":
            for x in d.get("resultList",{}).get("result",[]):
                card(x.get("title","Paper"),[("Authors",x.get("authorString")),("Year",x.get("pubYear")),
                  ("DOI",x.get("doi")),("Abstract",(x.get("abstractText") or "")[:1200])])
            return
        if module=="Crossref DOI":
            m=d.get("message",{})
            for x in m.get("items",[m]):
                card((x.get("title") or ["Paper"])[0],[("DOI",x.get("DOI")),("Publisher",x.get("publisher")),("Type",x.get("type"))])
            return
        if module=="OpenAlex Research":
            for x in d.get("results",[]):
                card(x.get("display_name","Paper"),[("Year",x.get("publication_year")),("DOI",x.get("doi")),("Citations",x.get("cited_by_count"))])
            return
        if module=="Reactome Pathway":
            for g in d.get("results",[]):
                for x in g.get("entries",[]):
                    card(re.sub("<[^>]+>","",x.get("name","Pathway")),[("ID",x.get("stId")),("Species",", ".join(x.get("species",[])))])
            return
        if module=="KEGG Pathway":
            for line in d.get("text","").strip().splitlines()[:20]:
                p=line.split("\t");card(p[1] if len(p)>1 else line,[("KEGG ID",p[0])])
            return
        if module=="Clinical Trials":
            for s in d.get("studies",[]):
                i=s.get("protocolSection",{}).get("identificationModule",{})
                card(i.get("briefTitle","Trial"),[("NCT ID",i.get("nctId"))])
            return
    except Exception as e:st.warning(str(e))
    with st.expander("Raw Data"):st.json(d)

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
                    if j<len(s)-2 and j+3-i>=min_len:
                        out.append((strand,frame+1,i+1,j+3,s[i:j+3],translate(s[i:j+3])));i=j+3;continue
                i+=3
    return sorted(out,key=lambda x:len(x[4]),reverse=True)

def parse_fasta(text):
    records=[];name="Sequence";seq=""
    for line in text.splitlines():
        line=line.strip()
        if line.startswith(">"):
            if seq:records.append((name,clean(seq)))
            name=line[1:] or "Sequence";seq=""
        else:seq+=line
    if seq or not records:records.append((name,clean(seq or text)))
    return records

def phylo_tree(items):
    # simple UPGMA-like grouping by identity, returns text tree
    clusters=[(name,seq,name) for name,seq in items]
    def dist(a,b):
        n=min(len(a),len(b));return 1-(sum(x==y for x,y in zip(a[:n],b[:n]))/max(n,1))
    while len(clusters)>1:
        best=None
        for i in range(len(clusters)):
            for j in range(i+1,len(clusters)):
                d=dist(clusters[i][1],clusters[j][1])
                if best is None or d<best[0]:best=(d,i,j)
        d,i,j=best;a=clusters[i];b=clusters[j]
        merged=(f"({a[2]},{b[2]})",a[1],f"({a[2]}:{d/2:.3f},{b[2]}:{d/2:.3f})")
        clusters=[c for k,c in enumerate(clusters) if k not in [i,j]]+[merged]
    return clusters[0][2]+";" if clusters else ""

def ic50_calc(concs,inhibs):
    pts=[(math.log10(c),y) for c,y in zip(concs,inhibs) if c>0]
    if len(pts)<2:return None
    mx=sum(x for x,y in pts)/len(pts);my=sum(y for x,y in pts)/len(pts)
    den=sum((x-mx)**2 for x,y in pts)
    if den==0:return None
    slope=sum((x-mx)*(y-my) for x,y in pts)/den;intercept=my-slope*mx
    if slope==0:return None
    return 10**((50-intercept)/slope)

def generate_project(topic):
    topic=topic.strip();title=topic.title().replace("Sonna","Senna").replace("Glycosidase","Glucosidase");papers=[]
    try:
        data=get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":topic,"format":"json","pageSize":10,"resultType":"core"})
        papers=data.get("resultList",{}).get("result",[])
    except Exception:papers=[]
    refs=[f"{i}. {p.get('authorString','')} ({p.get('pubYear','')}). {p.get('title','')} DOI: {p.get('doi','')}" for i,p in enumerate(papers,1)]
    lit="\n".join(f"- **{p.get('title','Paper')}** ({p.get('pubYear','')})\n  {(p.get('abstractText') or '')[:500]}" for p in papers) or "No literature found."
    return f"""# {title}
## Abstract
This project investigates: {topic}.
## Introduction
Diabetes is characterized by high blood glucose. Alpha-glucosidase breaks carbohydrates into glucose; inhibiting it reduces post-meal glucose absorption.
## Aim
To investigate inhibition of alpha-glucosidase by the selected extract.
## Objectives
- Prepare extract
- Screen phytochemicals
- Determine percentage inhibition
- Calculate IC50
- Compare with acarbose
- Identify compounds and dock them
## Literature
{lit}
## Compounds
Apigenin, chrysophanol, emodin, rhein, quercetin, kaempferol. Standard: acarbose.
## Enzyme
MGAM, UniProt O43451, PDB 3CTT.
## Methodology
Collect, dry, grind, extract, concentrate, screen, prepare concentrations, incubate with enzyme, add pNPG, read 405 nm, calculate inhibition and IC50.
## Formula
Percentage inhibition = [(Control - Sample)/Control] x 100
## References
{chr(10).join(refs)}
"""

def ask_gemini(prompt):
    history="\n".join(f"{m['role']}: {m['content'][:800]}" for m in st.session_state.chat[-8:])
    text=f"You are BIO, Bio Intelligent Oracle. Motto: {MOTTO}. Professional biology AI by ATTAH MIRACLE.\n{history}\nUser: {prompt}"
    r=requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
        params={"key":GEMINI_KEY},json={"contents":[{"parts":[{"text":text}]}]},timeout=60)
    r.raise_for_status();return r.json()["candidates"][0]["content"]["parts"][0]["text"]
def papers_text(q):
    data=search_database("Europe PMC Research",q)
    return "\n\n".join(f"### {p.get('title','Paper')}\n**Year:** {p.get('pubYear','')} | **DOI:** {p.get('doi','')}\n\n{(p.get('abstractText') or '')[:700]}" for p in data.get("resultList",{}).get("result",[])) or "No paper found."
def strip_words(p,words):
    for w in words:p=re.sub(rf"\b{w}\b","",p,flags=re.I)
    return re.sub(r"\s+"," ",p).strip()

def process_chat(prompt):
    p=prompt.strip();low=p.lower();st.session_state.chat_pdb="";st.session_state.chat_image=""
    seqs=re.findall(r"\b[ATGCU]{12,}\b",p.upper());nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?",p)]
    try:
        if low in ["hi","hello","hey"]:return f"Hello {st.session_state.name} 👑 I be BIO AI. *{MOTTO}.* Wetin you wan do?"
        if "motto" in low:return f"Our motto na: **{MOTTO}** 🧬👑"
        if "save" in low and any(x in low for x in ["this","result","project","answer"]):
            if st.session_state.last_answer:
                return "Saved ✅" if save_record(st.session_state.last_prompt,"BIO AI Chat",st.session_state.last_answer,"BIO AI") else "Save failed."
            return "Nothing to save yet."
        if any(x in low for x in ["my records","search records"]):
            q=strip_words(p,["search","show","my","records","for"]);rows=[r for r in records() if q.lower() in str(r).lower()] if q else records()
            return "## Records\n"+"\n".join(f"- **{r.get('name')}** | {r.get('category')}" for r in rows[:20]) if rows else "No record."
        if any(x in low for x in ["project","generate everything","methodology"]) or ("senna" in low and "glucosidase" in low):
            topic=strip_words(p,["generate","project","everything","for","my","please"])
            if len(topic)<15:topic="Inhibition of alpha glucosidase enzyme using Senna occidentalis extract"
            return generate_project(topic)
        if "ic50" in low:
            return "Go **Drug Discovery → IC50 Calculator**, enter concentrations and absorbance. BIO go calculate percentage inhibition, graph and IC50. For chat, type concentrations and inhibition values."
        if "orf" in low:
            if not seqs:return "Paste DNA sequence for ORF finder."
            orfs=find_orfs(seqs[0])
            return "## ORF Finder\n"+"\n".join(f"- Strand {o[0]} Frame {o[1]}: {o[2]}-{o[3]}, {len(o[4])} bp, Protein `{o[5][:80]}`" for o in orfs[:10]) if orfs else "No ORF found."
        if "phylogen" in low or "tree" in low:
            if len(seqs)<2:return "Give at least two sequences, or use Phylogenetic Tree Builder module with FASTA."
            items=[(f"Seq{i+1}",s) for i,s in enumerate(seqs)]
            return f"## Phylogenetic Tree\nNewick:\n```\n{phylo_tree(items)}\n```"
        if "blast" in low:
            if "check" in low:
                rid=st.session_state.blast_rid
                if not rid:return "No BLAST RID saved."
                txt=get_text("https://blast.ncbi.nlm.nih.gov/Blast.cgi",{"CMD":"Get","RID":rid,"FORMAT_TYPE":"Text"})
                return "BLAST still running." if "Status=WAITING" in txt else "```\n"+txt[:6000]+"\n```"
            if not seqs:return "Paste sequence for BLAST."
            program="blastp" if "protein" in low else "blastn"
            r=requests.post("https://blast.ncbi.nlm.nih.gov/Blast.cgi",data={"CMD":"Put","PROGRAM":program,"DATABASE":"nr" if program=="blastp" else "nt","QUERY":seqs[0]},timeout=30)
            m=re.search(r"RID = (\w+)",r.text)
            if m:st.session_state.blast_rid=m.group(1);return f"BLAST submitted ✅ RID `{m.group(1)}`. Later type **check BLAST**."
            return "BLAST failed."
        if "align" in low:
            if len(seqs)<2:return "Give two sequences."
            aa,bb,ident,score=align(seqs[0][:500],seqs[1][:500])
            return f"## Alignment\nIdentity **{ident:.2f}%**, Score **{score}**\n```\n{aa}\n{''.join('|' if x==y else ' ' for x,y in zip(aa,bb))}\n{bb}\n```"
        if any(x in low for x in ["crispr","guide","pam"]):
            if not seqs:return "Paste DNA sequence."
            seq=seqs[0].replace("U","T");guides=[seq[i:i+20] for i in range(max(0,len(seq)-22)) if seq[i+21:i+23]=="GG"]
            return f"## CRISPR\nPAM: {[m.start()+1 for m in re.finditer(r'(?=[ATGC]GG)',seq)]}\nGuides: {guides[:10]}"
        if "primer" in low:
            if not seqs:return "Paste DNA sequence."
            seq=seqs[0].replace("U","T")
            return f"## Primer\nForward `{seq[:20]}`\nReverse `{revcomp(seq)[:20]}`"
        if seqs and any(x in low for x in ["gc","dna","rna","translate","complement","sequence","analyse","analyze"]):
            seq=seqs[0].replace("U","T");gc=(seq.count("G")+seq.count("C"))/len(seq)*100
            return f"## DNA Analysis\nLength {len(seq)}, GC {gc:.2f}%\nRNA `{seq.replace('T','U')}`\nComplement `{seq.translate(str.maketrans('ATGC','TACG'))}`\nProtein `{translate(seq)}`"
        if "bmi" in low:
            if len(nums)<2:return "Type BMI weight 70 height 1.7"
            bmi=nums[0]/(nums[1]**2);return f"BMI **{bmi:.2f}**"
        if "dosage" in low or "dose" in low:
            if len(nums)<2:return "Type dosage 10 weight 70"
            return f"Total dose **{nums[0]*nums[1]:.2f} mg**"
        if any(x in low for x in ["amr","resistance"]):
            q=strip_words(p,["search","amr","resistance","gene","for"]) or "blaTEM"
            d=search_database("AMR Resistance Search",q);res=d.get("result",{})
            return "## AMR\n"+"\n".join(f"- **{res[u].get('name')}**: {res[u].get('description','')}" for u in res.get("uids",[]))
        if "pathway" in low:
            q=strip_words(p,["search","pathway","kegg","reactome","for"]) or "apoptosis"
            if "kegg" in low:return search_database("KEGG Pathway",q).get("text","")[:3000]
            d=search_database("Reactome Pathway",q)
            return "\n".join(f"- {re.sub('<[^>]+>','',x.get('name',''))}" for g in d.get("results",[]) for x in g.get("entries",[])[:5])
        if "clinical trial" in low:
            q=strip_words(p,["search","clinical","trial","trials","for"]) or "malaria vaccine"
            d=search_database("Clinical Trials",q)
            return "\n".join(f"- {s.get('protocolSection',{}).get('identificationModule',{}).get('briefTitle')}" for s in d.get("studies",[]))
        if "taxonomy" in low:
            q=strip_words(p,["search","taxonomy","for"]) or "Escherichia coli"
            d=search_database("NCBI Taxonomy",q);res=d.get("result",{})
            return "\n".join(f"- **{res[u].get('scientificname')}** {res[u].get('rank')}" for u in res.get("uids",[]))
        pdb=re.search(r"\b[0-9][A-Za-z0-9]{3}\b",p)
        if pdb and any(x in low for x in ["pdb","3d","structure"]):
            pid=pdb.group().upper();st.session_state.chat_pdb=pid
            d=search_database("RCSB PDB Structure",pid)
            return f"## {d.get('struct',{}).get('title','PDB')}\nPDB **{pid}**\n3D below 👇"
        if "alpha" in low and "glucosidase" in low and any(x in low for x in ["3d","structure","enzyme"]):
            st.session_state.chat_pdb="3CTT";return "## Alpha-Glucosidase\nMGAM, O43451, PDB 3CTT\n3D below 👇"
        if any(x in low for x in ["compound","aspirin","acarbose","apigenin","emodin","quercetin","kaempferol","chrysophanol","rhein"]):
            name=strip_words(p,["show","me","compound","structure","of","search","for"]) or "aspirin"
            d=search_database("PubChem Compound",name);x=d.get("PropertyTable",{}).get("Properties",[{}])[0]
            if x.get("CID"):st.session_state.chat_image=f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{x['CID']}/PNG"
            return f"## {x.get('Title',name)}\nCID {x.get('CID')}, Formula {x.get('MolecularFormula')}, MW {x.get('MolecularWeight')}\nSMILES `{x.get('CanonicalSMILES')}`"
        if any(x in low for x in ["paper","literature","pubmed"]):
            q=strip_words(p,["find","search","papers","paper","literature","pubmed","for","me"]) or p
            return papers_text(q)
        if any(x in low for x in ["gene","tp53","brca"]):
            q=strip_words(p,["search","show","me","gene","for"]) or "TP53"
            d=search_database("NCBI Gene",q);res=d.get("result",{})
            return "\n\n".join(f"### {res[u].get('name')}\n{res[u].get('description','')}\n{res[u].get('summary','')}" for u in res.get("uids",[])[:3])
        if any(x in low for x in ["protein","uniprot"]):
            q=strip_words(p,["search","show","me","protein","uniprot","for"]) or "insulin human"
            d=search_database("UniProt Protein",q)
            return "\n\n".join(f"### {x.get('proteinDescription',{}).get('recommendedName',{}).get('fullName',{}).get('value','Protein')}\nAccession {x.get('primaryAccession')}\nCode `{x.get('sequence',{}).get('value','')[:400]}`" for x in d.get("results",[])[:3])
        if GEMINI_KEY:return ask_gemini(p)
        return papers_text(p)+"\n\nAdd GEMINI_API_KEY for full AI."
    except Exception as e:return f"BIO error: {e}"

for k,v in {"user":None,"email":"","name":"","edition":"Professional","db_result":None,"db_query":"","db_module":"","blast_rid":"","project":"","project_topic":"","chat":[],"last_answer":"","last_prompt":"","chat_pdb":"","chat_image":""}.items():
    if k not in st.session_state:st.session_state[k]=v
TOTAL=sum(len(v) for v in GROUPS.values())
st.title("🧬 BIO - Bio Intelligent Oracle")
st.markdown(f"### *{MOTTO}*")
st.caption(f"{TOTAL} Modules | {len(GROUPS)} Groups | Smart AI + Bioinformatics + Databases + 3D | Built by ATTAH MIRACLE 👑")
if not URL or not KEY:st.error("Add SUPABASE_URL and SUPABASE_KEY.");st.stop()

if not st.session_state.user:
    st.info(f"BIO — {MOTTO}")
    t1,t2,t3=st.tabs(["Login","Sign Up","Forgot Password"])
    with t1:
        name=st.text_input("Full name",key="ln");email=st.text_input("Email",key="le")
        pw=st.text_input("Password",type="password",key="lp");ed=st.selectbox("Edition",["Public","Professional","Institution"],key="led")
        if st.button("Login"):
            r=requests.post(f"{URL}/auth/v1/token?grant_type=password",headers=H,json={"email":email,"password":pw},timeout=20)
            if r.ok:st.session_state.user=r.json();st.session_state.email=email;st.session_state.name=name;st.session_state.edition=ed;st.rerun()
            else:st.error("Login failed.")
    with t2:
        name=st.text_input("Full name",key="sn");email=st.text_input("Email",key="se")
        pw=st.text_input("Password",type="password",key="sp");ed=st.selectbox("Edition",["Public","Professional","Institution"],key="sed")
        if st.button("Create Account"):
            r=requests.post(f"{URL}/auth/v1/signup",headers=H,json={"email":email,"password":pw,"data":{"full_name":name,"edition":ed}},timeout=20)
            _=st.success("Account created ✅") if r.ok else st.error(r.text)
    with t3:
        email=st.text_input("Email",key="fe")
        if st.button("Send Reset Email"):
            r=requests.post(f"{URL}/auth/v1/recover",headers=H,json={"email":email},timeout=20)
            _=st.success("Reset sent ✅") if r.ok else st.error(r.text)
    st.stop()

st.sidebar.markdown(f"## 🧬 BIO\n*{MOTTO}*")
st.sidebar.success(f"👑 {st.session_state.name}\n\n{st.session_state.email}")
st.sidebar.caption("🟢 Gemini connected" if GEMINI_KEY else "🟡 BIO tools mode: add GEMINI_API_KEY")
group=st.sidebar.selectbox("BIO Groups",list(GROUPS.keys()));module=st.sidebar.selectbox("BIO Modules",GROUPS[group])
if st.sidebar.button("Logout"):st.session_state.user=None;st.rerun()
st.header(module);st.caption(f"{group} | {MOTTO}")

if module=="BIO AI Chat":
    st.info("Ask BIO: project, BLAST, alignment, ORF, phylogeny, CRISPR, primer, gene, protein, 3D, compound, AMR, pathway, IC50, records.")
    if not st.session_state.chat:
        st.session_state.chat=[{"role":"assistant","content":f"Hello 👑 I be BIO AI. *{MOTTO}.* Try: **Generate my Senna occidentalis alpha glucosidase project**"}]
    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):st.markdown(msg["content"])
    if st.session_state.chat_image:st.image(st.session_state.chat_image,width=420)
    if st.session_state.chat_pdb:show_3d(f"https://files.rcsb.org/download/{st.session_state.chat_pdb}.pdb",st.session_state.chat_pdb)
    prompt=st.chat_input("Ask BIO anything...")
    if prompt:
        st.session_state.chat.append({"role":"user","content":prompt})
        with st.chat_message("user"):st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("BIO is thinking..."):answer=process_chat(prompt)
            st.markdown(answer)
            if st.session_state.chat_image:st.image(st.session_state.chat_image,width=420)
            if st.session_state.chat_pdb:show_3d(f"https://files.rcsb.org/download/{st.session_state.chat_pdb}.pdb",st.session_state.chat_pdb)
        st.session_state.chat.append({"role":"assistant","content":answer})
        st.session_state.last_answer=answer;st.session_state.last_prompt=prompt
    c1,c2=st.columns(2)
    if c1.button("💾 Save Last Answer") and st.session_state.last_answer:
        save_record(st.session_state.last_prompt,"BIO AI Chat",st.session_state.last_answer,"BIO AI")
    if st.session_state.last_answer:c2.download_button("⬇️ Download Last Answer",st.session_state.last_answer,"bio_answer.md","text/markdown")

elif module=="BIO AI Assistant":
    topic=st.text_area("Project topic","Inhibition of alpha glucosidase enzyme using Senna occidentalis extract")
    if st.button("🤖 Generate Everything"):
        with st.spinner("Generating..."):st.session_state.project=generate_project(topic);st.session_state.project_topic=topic
    if st.session_state.project:
        st.markdown(st.session_state.project)
        st.download_button("⬇️ Download Project",st.session_state.project,"bio_project.md","text/markdown")
        if st.button("💾 Save Project"):save_record(st.session_state.project_topic,module,st.session_state.project,"BIO AI")

elif module=="FASTA Analyzer":
    uploaded=st.file_uploader("Upload FASTA",type=["fasta","fa","txt"])
    text=uploaded.read().decode(errors="ignore") if uploaded else st.text_area("Or paste FASTA",">Seq1\nATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG\n>Seq2\nATGGCCATTGTAATGGAC")
    for name,seq in parse_fasta(text):
        gc=(seq.count("G")+seq.count("C"))/max(len(seq),1)*100
        card(name,[("Length",len(seq)),("GC %",f"{gc:.2f}"),("Protein",translate(seq))]);st.code(seq[:2000])
    if st.button("Save FASTA Analysis"):save_record("FASTA Analysis",module,text[:8000])

elif module=="ORF Finder":
    seq=clean(st.text_area("DNA sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAGTAA"))
    min_len=st.number_input("Minimum ORF length bp",9,3000,30)
    orfs=find_orfs(seq,int(min_len))
    st.metric("ORFs Found",len(orfs))
    for o in orfs[:20]:
        card(f"ORF {o[2]}-{o[3]}",[("Strand",o[0]),("Frame",o[1]),("Length bp",len(o[4])),("Protein",o[5])]);st.code(o[4])
    if st.button("Save ORF Result"):save_record("ORF Finder",module,str(orfs[:10]))

elif module=="Phylogenetic Tree Builder":
    text=st.text_area("Paste FASTA sequences",">Human\nATGGCCATTGTAATGGGC\n>Mouse\nATGGCCATTGTAATGGAC\n>Fish\nATGGCCATTGTAATAGGC\n>Bird\nATGGCCATTGTAATAGAC")
    items=[(name.split()[0],seq) for name,seq in parse_fasta(text) if seq]
    if len(items)>=2:
        st.write("**Identity Matrix**")
        for a,sa in items:
            st.write(a,{b:f"{sum(x==y for x,y in zip(sa,sb))/max(min(len(sa),len(sb)),1)*100:.1f}%" for b,sb in items})
        tree=phylo_tree(items);st.write("**Newick Tree:**");st.code(tree)
        st.write("**Simple Tree:**");st.code(tree.replace("(", "\n(").replace(",",",\n"))
        if st.button("Save Tree"):save_record("Phylogenetic Tree",module,tree)

elif module=="IC50 Calculator":
    control=st.number_input("Control absorbance",0.001,5.0,1.0)
    conc_text=st.text_input("Concentrations mg/mL comma separated","0.1,0.2,0.4,0.8,1.0")
    abs_text=st.text_input("Sample absorbance comma separated","0.85,0.70,0.52,0.35,0.25")
    try:
        concs=[float(x) for x in conc_text.split(",")];abss=[float(x) for x in abs_text.split(",")]
        inhibs=[(control-a)/control*100 for a in abss]
        for c,a,i in zip(concs,abss,inhibs):st.write(f"**{c} mg/mL:** Abs {a}, Inhibition {i:.2f}%")
        st.line_chart({"Percentage Inhibition":inhibs})
        ic50=ic50_calc(concs,inhibs)
        if ic50:st.metric("Estimated IC50 mg/mL",f"{ic50:.4f}")
        if st.button("Save IC50 Result"):save_record("IC50 Calculator",module,f"Concentrations {concs}\nInhibition {inhibs}\nIC50 {ic50}")
    except Exception as e:st.error(f"Check numbers: {e}")

elif module=="BLAST Search":
    program=st.selectbox("Program",["blastn","blastp"]);seq=st.text_area("Sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
    if st.button("Submit BLAST"):
        r=requests.post("https://blast.ncbi.nlm.nih.gov/Blast.cgi",data={"CMD":"Put","PROGRAM":program,"DATABASE":"nt" if program=="blastn" else "nr","QUERY":seq},timeout=30)
        m=re.search(r"RID = (\w+)",r.text)
        if m:st.session_state.blast_rid=m.group(1);st.success(f"RID {m.group(1)}")
        else:st.error("BLAST failed")
    rid=st.text_input("RID",st.session_state.blast_rid)
    if st.button("Check Result") and rid:
        txt=get_text("https://blast.ncbi.nlm.nih.gov/Blast.cgi",{"CMD":"Get","RID":rid,"FORMAT_TYPE":"Text"})
        st.code("Still running" if "Status=WAITING" in txt else txt[:12000])

elif group=="Databases & Research":
    examples={"Global Search":"insulin","NCBI Gene":"TP53","NCBI Nucleotide":"BRCA1 human","NCBI Taxonomy":"Escherichia coli","PubMed Research":"CRISPR cancer","UniProt Protein":"insulin human","RCSB PDB Structure":"1CRN","AlphaFold Structure":"P01308","PubChem Compound":"aspirin","ChEMBL Drug":"aspirin","Ensembl Gene":"BRCA2","Europe PMC Research":"malaria vaccine","Crossref DOI":"10.1038/nature12373","OpenAlex Research":"gene editing","Reactome Pathway":"apoptosis","KEGG Pathway":"cancer","AMR Resistance Search":"blaTEM","Clinical Trials":"malaria vaccine"}
    q=st.text_input("Search database",examples.get(module,""))
    if st.button("🔎 Retrieve Data"):
        try:
            with st.spinner("Retrieving..."):st.session_state.db_result=search_database(module,q);st.session_state.db_query=q;st.session_state.db_module=module
        except Exception as e:st.error(str(e));st.session_state.db_result=None
    if st.session_state.db_result is not None and st.session_state.db_module==module:
        show_result(module,st.session_state.db_result)
        with st.expander("Raw Data"):st.json(st.session_state.db_result)
        if st.button("💾 Save Result"):save_record(f"{module}: {st.session_state.db_query}",module,json.dumps(st.session_state.db_result)[:8000],module)

elif module in ["Dashboard","Admin Dashboard"]:
    rows=records();c1,c2,c3,c4=st.columns(4)
    c1.metric("Records",len(rows));c2.metric("Modules",TOTAL);c3.metric("Groups",len(GROUPS));c4.metric("Databases",19)
    st.info(f"BIO — {MOTTO}")
    cats={}
    for r in rows:cats[r.get("category","Other")]=cats.get(r.get("category","Other"),0)+1
    if cats:st.bar_chart(cats)
    for r in rows[:20]:card(r.get("name"),[("Category",r.get("category")),("Details",(r.get("details") or "")[:500])])

elif module=="Reports and Export":
    rows=records();st.metric("Records",len(rows))
    if rows:
        out=io.StringIO();w=csv.DictWriter(out,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
        st.download_button("⬇️ CSV",out.getvalue(),"bio_records.csv","text/csv")
        st.download_button("⬇️ Report",f"BIO\n{MOTTO}\n\n"+"\n\n".join(str(r) for r in rows),"bio_report.txt","text/plain")

elif module=="My Profile":
    name=st.text_input("Full name",st.session_state.name);st.text_input("Email",st.session_state.email,disabled=True)
    ed=st.selectbox("Edition",["Public","Professional","Institution"],index=["Public","Professional","Institution"].index(st.session_state.edition))
    if st.button("Save Profile"):
        r=api("POST","/rest/v1/profiles",{"email":st.session_state.email,"full_name":name,"edition":ed})
        _=st.success("Saved ✅") if r.ok else st.error(r.text)

elif module=="My Records Search & Edit":
    q=st.text_input("Search records");rows=[r for r in records() if q.lower() in str(r).lower()]
    for r in rows:
        with st.expander(f"{r.get('name')} | {r.get('category')}"):
            n=st.text_input("Name",r.get("name",""),key=f"n{r['id']}");d=st.text_area("Details",r.get("details",""),key=f"d{r['id']}")
            e=st.text_area("Evidence",r.get("evidence",""),key=f"e{r['id']}");c1,c2=st.columns(2)
            if c1.button("Update",key=f"u{r['id']}"):
                x=api("PATCH",f"/rest/v1/records?id=eq.{r['id']}",{"name":n,"details":d,"evidence":e});_=st.success("Updated") if x.ok else st.error(x.text)
            if c2.button("Delete",key=f"x{r['id']}"):
                x=api("DELETE",f"/rest/v1/records?id=eq.{r['id']}");_=st.success("Deleted") if x.ok else st.error(x.text)

elif module=="Sequence Alignment Tool":
    a=clean(st.text_area("Sequence 1","ATGGCCATTGTAATGGGC"));b=clean(st.text_area("Sequence 2","ATGGCCATTGTAATGGAC"))
    if a and b:
        aa,bb,ident,score=align(a[:500],b[:500]);st.metric("Identity %",f"{ident:.2f}");st.code(aa+"\n"+bb)
    if st.button("Save Alignment"):save_record(module,module,f"{a}\n{b}")

elif group in ["DNA & Genetics","CRISPR & Gene Editing"]:
    seq=clean(st.text_area("DNA sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"))
    if seq:
        gc=(seq.count("G")+seq.count("C"))/len(seq)*100
        c1,c2,c3=st.columns(3);c1.metric("Length",len(seq));c2.metric("GC %",f"{gc:.2f}");c3.metric("Protein Length",len(translate(seq)))
        st.bar_chart({b:seq.count(b) for b in "ATGC"})
        st.code("RNA: "+seq.replace("T","U"));st.code("Protein: "+translate(seq))
        st.write("PAM:",[m.start()+1 for m in re.finditer(r"(?=[ATGC]GG)",seq)])
        st.write("Guides:",[seq[i:i+20] for i in range(max(0,len(seq)-22)) if seq[i+21:i+23]=="GG"][:10])
        st.write("Primer F:",seq[:20],"Primer R:",revcomp(seq)[:20])
    notes=st.text_area("Notes")
    if st.button("Save Analysis"):save_record(module,module,f"{seq}\n{notes}")

elif group=="Protein & Structure":
    seq=clean(st.text_area("Protein sequence","MKTAYIAKQRQISFVKSHFSRQDILDLWIYHTQGYFP"))
    if seq:
        mw=sum(AA_MW.get(a,110) for a in seq)-(len(seq)-1)*18.015
        st.metric("Length",len(seq));st.metric("MW Da",f"{mw:.2f}")
        counts={a:seq.count(a) for a in sorted(set(seq))};st.bar_chart(counts)
    if st.button("Save Analysis"):save_record(module,module,seq)

elif module=="BMI and Wellness Calculator":
    w=st.number_input("Weight kg",1.0,300.0,70.0);h=st.number_input("Height m",0.5,2.5,1.7);st.metric("BMI",f"{w/(h*h):.2f}")
elif module=="Dosage Calculator":
    dose=st.number_input("Dose mg/kg",0.0,1000.0,10.0);w=st.number_input("Weight kg",1.0,300.0,70.0);st.metric("Total mg",dose*w)
elif module=="Microbial Growth Calculator":
    n0=st.number_input("Starting cells",1.0,1e12,1000.0);t=st.number_input("Hours",0.0,100.0,5.0);g=st.number_input("Generation time",0.1,10.0,0.5)
    st.metric("Cells",f"{n0*(2**(t/g)):,.0f}")
elif module=="Biology Quiz":
    ans=st.radio("ATP organelle?",["Nucleus","Ribosome","Mitochondrion","Golgi"])
    if st.button("Check"):_=st.success("Correct ✅") if ans=="Mitochondrion" else st.error("Mitochondrion")
else:
    st.info(f"{module} workspace | {MOTTO}")
    title=st.text_input("Title");details=st.text_area("Details");evidence=st.text_area("Evidence")
    if st.button("Save Record"):save_record(title or module,module,details,evidence)
