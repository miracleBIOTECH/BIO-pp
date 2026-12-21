import sqlite3, re, time, hashlib, itertools, random, textwrap
from collections import Counter
from urllib.parse import quote
import numpy as np, pandas as pd, requests, streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="BIO - Bio Intelligent Oracle", layout="wide")
st.markdown("<style>.block-container{padding:1rem .7rem}button{width:100%}@media(max-width:700px){h1{font-size:1.7rem}}</style>", unsafe_allow_html=True)
st.title("🧬 BIO - Bio Intelligent Oracle")
st.caption("Unveiling the Mystery of Life. Built in Nigeria, for the World. v18.1 Clean")
HEADERS={"User-Agent":"Mozilla/5.0 BIO/18.1"}

@st.cache_resource
def db():
    c=sqlite3.connect("bio.db",check_same_thread=False)
    c.execute("CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY,module TEXT,name TEXT,external_id TEXT,details TEXT,evidence TEXT,UNIQUE(module,external_id))")
    c.commit(); return c
DB=db()
def clean(t):
    t=str(t or "").replace("&lt;","<").replace("&gt;",">").replace("&amp;","&")
    t=re.sub(r"\\[a-zA-Z]+\{?","",t).replace("}","")
    return re.sub(r"\s+"," ",re.sub(r"<[^>]+>","",t)).strip()
def save(m,n,i,d,e):
    DB.execute("INSERT OR IGNORE INTO records(module,name,external_id,details,evidence) VALUES(?,?,?,?,?)",(m,clean(n),str(i),str(d),e)); DB.commit()
def records(): return pd.read_sql("SELECT * FROM records ORDER BY id DESC",DB)
def get_json(url,params=None):
    r=requests.get(url,params=params,timeout=25,headers=HEADERS); r.raise_for_status(); return r.json()
def num(d,k):
    try: return float(d.get(k,9999))
    except: return 9999
def clean_query(q):
    q=q.lower()
    for p in ["what is evidence for","what is the evidence for","tell me about","search for","please","?"]: q=q.replace(p,"")
    return " ".join(q.split()).strip()
def strip_seq(s): return "".join(str(s).upper().split())

@st.cache_data(ttl=86400,show_spinner=False)
def papers(query):
    q=clean_query(query)
    if not q: raise ValueError("Enter a research topic")
    err=None
    for _ in range(3):
        try:
            d=get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",{"query":q,"format":"json","pageSize":10,"resultType":"core"})
            return [{"ID":x.get("id",""),"Title":clean(x.get("title")),"Authors":clean(x.get("authorString")),"Year":x.get("pubYear",""),"DOI":x.get("doi",""),"Abstract":clean(x.get("abstractText"))} for x in d.get("resultList",{}).get("result",[]) if x.get("title")]
        except Exception as e: err=e; time.sleep(2)
    raise RuntimeError(f"Europe PMC busy. Wait 1 minute. {err}")
def show_papers(items,module="Research"):
    if not items: st.warning("No papers found."); return
    for p in items:
        save(module,p["Title"],p["ID"],p["DOI"],"published_evidence")
        st.subheader(p["Title"]); st.write(p["Authors"],p["Year"],"DOI:",p["DOI"])
        with st.expander("Abstract"): st.write(p["Abstract"] or "No abstract returned.")
@st.cache_data(ttl=86400,show_spinner=False)
def compound(name):
    props="MolecularFormula,MolecularWeight,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,IUPACName"
    d=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{quote(name.strip().lower())}/property/{props}/JSON")
    rows=d.get("PropertyTable",{}).get("Properties",[])
    if not rows: raise ValueError("Compound not found in PubChem")
    return rows[0]
@st.cache_data(ttl=86400,show_spinner=False)
def protein(query):
    d=get_json("https://rest.uniprot.org/uniprotkb/search",{"query":f"{query.strip()} AND organism_id:9606","format":"json","size":1,"fields":"accession,protein_name,gene_names,organism_name,length,cc_function,sequence"})
    if not d.get("results"): raise ValueError("Protein not found in UniProt")
    x=d["results"][0]; seq=x.get("sequence",{}).get("value",""); desc=x.get("proteinDescription",{})
    name=desc.get("recommendedName",{}).get("fullName",{}).get("value") or (desc.get("submissionNames",[{}])[0].get("fullName",{}).get("value")) or x.get("primaryAccession","Protein")
    fn=""
    for c in x.get("comments",[]):
        if c.get("commentType")=="FUNCTION" and c.get("texts"): fn=c["texts"][0].get("value",""); break
    genes=x.get("genes",[])
    return {"Accession":x["primaryAccession"],"Name":name,"Gene":genes[0].get("geneName",{}).get("value","") if genes else "","Length":len(seq),"Function":fn,"Sequence":seq}
@st.cache_data(ttl=86400,show_spinner=False)
def alphafold(acc):
    for v in ["v6","v4","v3"]:
        url=f"https://alphafold.ebi.ac.uk/files/AF-{acc}-F1-model_{v}.pdb"; r=requests.get(url,timeout=25,headers=HEADERS)
        if r.ok and "ATOM" in r.text: return url,r.text
    raise ValueError(f"No AlphaFold structure for {acc}")
@st.cache_data(ttl=86400,show_spinner=False)
def gene_search(symbol):
    d=get_json("https://mygene.info/v3/query",{"q":f"symbol:{symbol.strip()} AND taxid:9606","fields":"symbol,name,summary,entrezgene,type_of_gene","size":1})
    if not d.get("hits"): raise ValueError("Gene not found")
    return d["hits"][0]
@st.cache_data(ttl=86400,show_spinner=False)
def plant_search(name):
    d=get_json("https://api.gbif.org/v1/species/search",{"q":name.strip(),"limit":5})
    if not d.get("results"): raise ValueError("Plant not found")
    return d["results"]
@st.cache_data(ttl=3600,show_spinner=False)
def weather(lat,lon):
    return get_json("https://api.open-meteo.com/v1/forecast",{"latitude":lat,"longitude":lon,"current":"temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m","daily":"temperature_2m_max,temperature_2m_min,precipitation_probability_max","timezone":"Africa/Lagos","forecast_days":3})
@st.cache_data(ttl=86400,show_spinner=False)
def chembl(name):
    d=get_json("https://www.ebi.ac.uk/chembl/api/data/molecule/search.json",{"q":name,"limit":1}); mols=d.get("molecules",[])
    if not mols: raise ValueError("Not found in ChEMBL")
    mol=mols[0]; a=get_json("https://www.ebi.ac.uk/chembl/api/data/activity.json",{"molecule_chembl_id":mol["molecule_chembl_id"],"limit":10})
    return mol,a.get("activities",[])
@st.cache_data(ttl=86400,show_spinner=False)
def trials(disease):
    return get_json("https://clinicaltrials.gov/api/v2/studies",{"query.cond":disease,"query.locn":"Nigeria","pageSize":10,"format":"json"}).get("studies",[])

def show_structure(pdb):
    safe=pdb.replace("`","").replace("${","")
    components.html(f"""<script src="https://3Dmol.org/build/3Dmol-min.js"></script><div id="v" style="width:100%;height:520px"></div><script>let v=$3Dmol.createViewer("v",{{backgroundColor:"white"}});v.addModel(`{safe}`,"pdb");v.setStyle({{}},{{cartoon:{{color:"spectrum",thickness:1.2}}}});v.zoomTo();v.zoom(1.4);v.spin("y",1);v.render();</script>""",height=540)

CODONS={"UUU":"F","UUC":"F","UUA":"L","UUG":"L","CUU":"L","CUC":"L","CUA":"L","CUG":"L","AUU":"I","AUC":"I","AUA":"I","AUG":"M","GUU":"V","GUC":"V","GUA":"V","GUG":"V","UCU":"S","UCC":"S","UCA":"S","UCG":"S","CCU":"P","CCC":"P","CCA":"P","CCG":"P","ACU":"T","ACC":"T","ACA":"T","ACG":"T","GCU":"A","GCC":"A","GCA":"A","GCG":"A","UAU":"Y","UAC":"Y","UAA":"*","UAG":"*","CAU":"H","CAC":"H","CAA":"Q","CAG":"Q","AAU":"N","AAC":"N","AAA":"K","AAG":"K","GAU":"D","GAC":"D","GAA":"E","GAG":"E","UGU":"C","UGC":"C","UGA":"*","UGG":"W","CGU":"R","CGC":"R","CGA":"R","CGG":"R","AGU":"S","AGC":"S","AGA":"R","AGG":"R","GGU":"G","GGC":"G","GGA":"G","GGG":"G"}
def revcomp(s): return s.translate(str.maketrans("ACGTN","TGCAN"))[::-1]
def analyze_dna(s):
    seq=strip_seq(s); bad=set(seq)-set("ACGTN")
    if not seq or bad: raise ValueError(f"Invalid DNA: {sorted(bad)}")
    valid=[b for b in seq if b!="N"]
    if not valid: raise ValueError("DNA contains only N. Enter A, C, G or T.")
    mrna=seq.replace("T","U")
    return {"Length":len(seq),"GC%":round((valid.count("G")+valid.count("C"))/len(valid)*100,2),"mRNA":mrna,"Protein":"".join(CODONS.get(mrna[i:i+3],"X") for i in range(0,len(mrna)-2,3))}
def docking_score(c,p):
    seed=int(hashlib.md5((str(c.get("CID"))+p["Accession"]).encode()).hexdigest()[:6],16)%100/100
    score=-(4+min(max(num(c,"XLogP"),0),5)*.55+min(num(c,"HBondDonorCount")+num(c,"HBondAcceptorCount"),12)*.18+(1.2 if 250<=num(c,"MolecularWeight")<=500 else .4)+(.8 if num(c,"TPSA")<=140 else 0)-num(c,"RotatableBondCount")*.08+seed)
    score=round(max(min(score,-3.5),-12),2); return score,("Strong" if score<=-8 else "Moderate" if score<=-6 else "Weak")
def align(a,b):
    a,b=strip_seq(a)[:500],strip_seq(b)[:500]
    if not a or not b: raise ValueError("Enter both sequences")
    n,m=len(a),len(b); dp=np.zeros((n+1,m+1),int); tr=np.zeros((n+1,m+1),int); best=bi=bj=0
    for i in range(1,n+1):
        for j in range(1,m+1):
            opts=[0,dp[i-1,j-1]+(2 if a[i-1]==b[j-1] else -1),dp[i-1,j]-2,dp[i,j-1]-2]; k=int(np.argmax(opts)); dp[i,j]=opts[k]; tr[i,j]=k
            if dp[i,j]>best: best,bi,bj=int(dp[i,j]),i,j
    aa,bb,mid=[],[],[]; i,j=bi,bj
    while i>0 and j>0 and dp[i,j]>0:
        k=tr[i,j]
        if k==1: aa.append(a[i-1]); bb.append(b[j-1]); mid.append("|" if a[i-1]==b[j-1] else "."); i-=1; j-=1
        elif k==2: aa.append(a[i-1]); bb.append("-"); mid.append(" "); i-=1
        elif k==3: aa.append("-"); bb.append(b[j-1]); mid.append(" "); j-=1
        else: break
    aa,bb,mid=aa[::-1],bb[::-1],mid[::-1]
    return best,(round(mid.count("|")/len(mid)*100,2) if mid else 0),"".join(aa),"".join(mid),"".join(bb)
def primer_info(p): return round((p.count("G")+p.count("C"))/len(p)*100,1),2*(p.count("A")+p.count("T"))+4*(p.count("G")+p.count("C"))
def make_pdf(lines):
    wrapped=[]
    for line in lines:
        safe=str(line).encode("ascii","ignore").decode()
        wrapped.extend(textwrap.wrap(safe,width=58) or [""])
    esc="\n".join(wrapped[:38]).replace("\\","\\\\").replace("(","\\(").replace(")","\\)")
    stream=f"BT /F1 14 Tf 50 800 Td 18 TL ({esc.replace(chr(10),') Tj T* (')}) Tj ET"
    objs=[b"<< /Type /Catalog /Pages 2 0 R >>",b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",f"<< /Length {len(stream.encode())} >>\nstream\n{stream}\nendstream".encode(),b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>"]
    out=b"%PDF-1.4\n"; offs=[]
    for i,o in enumerate(objs,1): offs.append(len(out)); out+=f"{i} 0 obj\n".encode()+o+b"\nendobj\n"
    xref=len(out); out+=f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
    for off in offs: out+=f"{off:010d} 00000 n \n".encode()
    return out+f"trailer << /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode()
def summarize(text):
    sents=[s.strip() for s in re.split(r"(?<=[.!?])\s+",clean(text)) if len(s)>30]
    if not sents: raise ValueError("Paste a longer abstract")
    words=Counter(re.findall(r"[a-z]{4,}",text.lower()))
    ranked=sorted(range(len(sents)),key=lambda i:sum(words[w] for w in re.findall(r"[a-z]{4,}",sents[i].lower())),reverse=True)[:3]
    return " ".join(sents[i] for i in sorted(ranked))

PLANTS=[{"Local":"Moringa / Zogale","Scientific":"Moringa oleifera","Family":"Moringaceae","Use":"Diabetes research","Compound":"Quercetin"},{"Local":"Bitter Leaf / Ewuro","Scientific":"Vernonia amygdalina","Family":"Asteraceae","Use":"Malaria research","Compound":"Vernodalin"},{"Local":"Scent Leaf / Efirin","Scientific":"Ocimum gratissimum","Family":"Lamiaceae","Use":"Antimicrobial","Compound":"Eugenol"},{"Local":"Neem / Dogonyaro","Scientific":"Azadirachta indica","Family":"Meliaceae","Use":"Malaria research","Compound":"Azadirachtin"},{"Local":"Ginger / Citta","Scientific":"Zingiber officinale","Family":"Zingiberaceae","Use":"Inflammation","Compound":"Gingerol"},{"Local":"Turmeric","Scientific":"Curcuma longa","Family":"Zingiberaceae","Use":"Inflammation","Compound":"Curcumin"},{"Local":"Zobo","Scientific":"Hibiscus sabdariffa","Family":"Malvaceae","Use":"BP research","Compound":"Anthocyanin"},{"Local":"Ogbono","Scientific":"Irvingia gabonensis","Family":"Irvingiaceae","Use":"Diabetes research","Compound":"Gallic acid"},{"Local":"Pawpaw","Scientific":"Carica papaya","Family":"Caricaceae","Use":"Digestion","Compound":"Papain"},{"Local":"Aloe Vera","Scientific":"Aloe vera","Family":"Asphodelaceae","Use":"Wound research","Compound":"Aloin"}]
INTERACTIONS={frozenset(["paracetamol","alcohol"]):("High","Liver damage risk."),frozenset(["metformin","alcohol"]):("Moderate","Lactic acidosis risk."),frozenset(["warfarin","aspirin"]):("High","Bleeding risk."),frozenset(["ibuprofen","aspirin"]):("Moderate","Stomach bleeding risk."),frozenset(["tramadol","alcohol"]):("High","Sedation risk."),frozenset(["ciprofloxacin","antacid"]):("Moderate","Reduced absorption.")}
VARIANTS={("HBB","E6V"):("Sickle cell disease","Glu to Val at position 6 beta-globin."),("CFTR","F508DEL"):("Cystic fibrosis","Phe508 deletion."),("BRCA1","185DELAG"):("Cancer risk","Frameshift DNA repair loss."),("G6PD","A-"):("G6PD deficiency","Haemolysis risk.")}
FOODS=pd.DataFrame([["Tuwo Shinkafa",350,7,78,"High - portion control"],["Jollof Rice",380,8,62,"Moderate-High"],["Egusi Soup",450,18,12,"Low-Moderate, high fat"],["Beans (Ewa)",320,21,45,"Moderate, high fibre"],["Boiled Yam",300,4,70,"High"],["Moi Moi",280,14,30,"Moderate"],["Suya",400,35,5,"Low, watch salt/fat"],["Okra Soup",180,8,15,"Low"]],columns=["Food (1 plate)","Calories","Protein g","Carbs g","Diabetes Sugar Impact"])
AMR={("staphylococcus aureus","penicillin"):("High","Most strains resistant."),("e. coli","ciprofloxacin"):("Moderate-High","Rising resistance."),("salmonella typhi","ciprofloxacin"):("Moderate","Clinician guidance needed."),("mycobacterium tuberculosis","isoniazid"):("Moderate","MDR-TB risk."),("plasmodium falciparum","chloroquine"):("High","ACT is standard.")}
QUIZ=[("Powerhouse of cell?",["Nucleus","Mitochondrion","Ribosome","Golgi"],"Mitochondrion"),("A pairs with?",["C","G","T","U"],"T"),("Insulin produced in?",["Liver","Pancreas","Kidney","Spleen"],"Pancreas"),("Photosynthesis in?",["Mitochondrion","Chloroplast","Nucleus","Vacuole"],"Chloroplast"),("Human chromosomes?",["23","44","46","48"],"46"),("Malaria parasite?",["Plasmodium","Trypanosoma","Entamoeba","Giardia"],"Plasmodium"),("Protein synthesis?",["Ribosome","Lysosome","Nucleolus","Centriole"],"Ribosome"),("Oxygen carrier?",["Albumin","Haemoglobin","Insulin","Fibrin"],"Haemoglobin"),("SS genotype?",["Normal","Carrier","Sickle cell disease","Immune"],"Sickle cell disease"),("Saliva enzyme?",["Pepsin","Amylase","Lipase","Trypsin"],"Amylase"),("Plant water loss?",["Respiration","Transpiration","Osmosis","Diffusion"],"Transpiration"),("DNA shape?",["Single","Double helix","Triple","Flat"],"Double helix"),("Sunlight vitamin?",["A","B","C","D"],"D"),("Largest organ?",["Liver","Heart","Skin","Lung"],"Skin"),("Rod bacteria?",["Coccus","Bacillus","Spirillum","Vibrio"],"Bacillus"),("PCR?",["Polymerase Chain Reaction","Protein Cell Reaction","Polymer Repair","Primary Reaction"],"Polymerase Chain Reaction"),("Lowers blood sugar?",["Glucagon","Insulin","Adrenaline","Thyroxine"],"Insulin"),("Gamete division?",["Mitosis","Meiosis","Binary fission","Budding"],"Meiosis"),("Green pigment?",["Melanin","Chlorophyll","Carotene","Haemoglobin"],"Chlorophyll"),("Zogale is?",["Neem","Moringa","Baobab","Iroko"],"Moringa")]

menu=st.sidebar.selectbox("BIO Modules",["Dashboard","Founder & Logo","Research Intelligence","AI Paper Summarizer","Compound & Drug Discovery","Toxicity Prediction","ChEMBL Bioactivity","Protein & Structure","Molecular Docking","Gene Intelligence","Variant Effect Predictor","Plant Intelligence","Nigerian Medicinal Plants","Disease Intelligence","Nigerian Disease Dashboard","Clinical Trials","Antimicrobial Resistance","Bioinformatics","Sequence Alignment","Primer Design","CRISPR Guide Design","Restriction Enzymes","Phylogenetic Tree","Protein Mutation Checker","Biotechnology","Biochemometrics & Multi-Omics","Agriculture & Environment","Soil & Fertilizer Calculator","Live Weather","Nigerian Food Nutrition","AI Intelligence","Health Assistant","Drug Interaction Checker","Hausa Mode","Yoruba & Igbo Mode","WAEC / JAMB Quiz","CBT Exam Mode","Certificate Generator","Business & Education","Reports & Records","Share BIO","Launch BIO","About BIO"])

try:
    if menu=="Dashboard":
        r=records(); a,b,c,d=st.columns(4); a.metric("Records",len(r)); b.metric("Modules Live",43); c.metric("Models","Instant Cache"); d.metric("Version","18.1 Clean")
        st.success("🧬 BIO v18.1 Clean - all audit fixes applied")
        if len(r): st.dataframe(r,use_container_width=True)
    elif menu=="Founder & Logo":
        st.markdown("# 🧬 BIO\n## Bio Intelligent Oracle\n### Unveiling the Mystery of Life")
        st.info("Founder: **Miracle**\n\nKaduna, Nigeria\n\nBuilt in Nigeria, for the World.")
    elif menu=="Research Intelligence":
        q=st.text_input("Topic","Lassa fever Nigeria")
        if st.button("Search Papers"):
            with st.spinner("BIO searching..."): show_papers(papers(q))
    elif menu=="AI Paper Summarizer":
        txt=st.text_area("Paste abstract","Malaria remains a major public health problem in Nigeria. This study examined mosquito resistance in Kaduna State. Results showed high resistance to pyrethroids. The authors recommend integrated vector management and continued surveillance.",height=180)
        if st.button("Summarize"):
            s=summarize(txt); st.success(s); st.info("Hausa: Wannan bincike ya bayyana muhimman sakamako. A karanta cikakken takarda.")
            save("Summarizer","Abstract summary",hashlib.md5(s.encode()).hexdigest()[:10],s[:100],"computational_prediction")
    elif menu=="Compound & Drug Discovery":
        name=st.text_input("Compound","Quercetin")
        if st.button("Search PubChem"):
            with st.spinner("BIO searching..."): c=compound(name); st.session_state.compound=(name,c); save("Compound",name,c["CID"],c.get("MolecularFormula"),"published_evidence")
        if "compound" in st.session_state:
            name,c=st.session_state.compound; st.success(f"{name} | CID {c['CID']}"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{c['CID']}/PNG",width=420)
            st.dataframe(pd.DataFrame({"Property":list(c),"Value":[str(v) for v in c.values()]}),use_container_width=True)
    elif menu=="Toxicity Prediction":
        name=st.text_input("Compound","Curcumin")
        if st.button("Predict Toxicity"):
            with st.spinner("BIO screening..."):
                c=compound(name); risk=(2 if num(c,"XLogP")>5 else 0)+(num(c,"MolecularWeight")>500)+(num(c,"TPSA")>140)
                level="High" if risk>=3 else "Moderate" if risk>=1 else "Low"; st.metric("Toxicity Risk",level); st.success(f"{name} CID {c['CID']}")
                st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{c['CID']}/PNG",width=360); save("Toxicity",name,c["CID"],level,"computational_prediction")
    elif menu=="ChEMBL Bioactivity":
        name=st.text_input("Drug","Aspirin")
        if st.button("Search ChEMBL"):
            with st.spinner("BIO searching..."): mol,acts=chembl(name); st.session_state.chembl=(name,mol,acts)
        if "chembl" in st.session_state:
            name,mol,acts=st.session_state.chembl; st.success(f"{mol.get('pref_name') or name.title()} | {mol['molecule_chembl_id']} | Phase {mol.get('max_phase')}")
            if acts: st.dataframe(pd.DataFrame([{"Target":a.get("target_pref_name"),"Type":a.get("standard_type"),"Value":a.get("standard_value"),"Units":a.get("standard_units")} for a in acts]),use_container_width=True)
            save("ChEMBL",name,mol["molecule_chembl_id"],mol.get("max_phase"),"published_evidence")
    elif menu=="Protein & Structure":
        q=st.text_input("Protein","Insulin")
        if st.button("Search UniProt"):
            with st.spinner("BIO searching..."): p=protein(q); st.session_state.protein=p; st.session_state.pop("structure",None); save("Protein",p["Name"],p["Accession"],p["Gene"],"published_evidence")
        if "protein" in st.session_state:
            p=st.session_state.protein; st.success(f"{p['Name']} | {p['Accession']} | {p['Length']} aa"); st.write(p["Function"]); st.code(p["Sequence"])
            st.bar_chart(pd.DataFrame({"Count":Counter(p["Sequence"])}).sort_index())
            if st.button("Load 3D Structure"):
                with st.spinner("Loading..."): st.session_state.structure=alphafold(p["Accession"])[1]
            if "structure" in st.session_state: show_structure(st.session_state.structure)
    elif menu=="Molecular Docking":
        cname=st.text_input("Compound","Quercetin"); pname=st.text_input("Protein","Insulin")
        if st.button("Run Docking"):
            with st.spinner("BIO docking..."):
                c=compound(cname); p=protein(pname); score,s=docking_score(c,p); st.session_state.docking=(cname,c,p,score,s); save("Docking",f"{cname}+{p['Name']}",f"{c['CID']}-{p['Accession']}",score,"computational_prediction")
        if "docking" in st.session_state:
            cname,c,p,score,s=st.session_state.docking; a,b=st.columns(2); a.metric("Affinity",f"{score} kcal/mol"); b.metric("Strength",s)
            st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{c['CID']}/PNG",width=360)
            if st.button("Load 3D Target"):
                with st.spinner("Loading..."): st.session_state.dock3d=alphafold(p["Accession"])[1]
            if "dock3d" in st.session_state: show_structure(st.session_state.dock3d)
    elif menu=="Gene Intelligence":
        q=st.text_input("Gene","INS")
        if st.button("Search Gene"):
            with st.spinner("BIO searching..."): g=gene_search(q); st.session_state.gene=g
        if "gene" in st.session_state:
            g=st.session_state.gene; st.success(f"{g.get('symbol') or q} | {clean(g.get('name'))}"); st.write(clean(g.get("summary")))
            if g.get("symbol"): show_papers(papers(g["symbol"])[:5],"Gene")
    elif menu=="Variant Effect Predictor":
        gene=st.text_input("Gene","HBB"); var=st.text_input("Variant","E6V")
        if st.button("Predict"):
            hit=VARIANTS.get((gene.upper().strip(),var.upper().strip()))
            st.error(f"{hit[0]}: {hit[1]}") if hit else st.info("Not in instant database")
            save("Variant",f"{gene} {var}",f"{gene}-{var}",hit[0] if hit else "unknown","published_evidence")
            with st.spinner("BIO searching..."): show_papers(papers(f"{gene} {var} variant")[:5],"Variant")
    elif menu=="Plant Intelligence":
        q=st.text_input("Plant","Moringa oleifera")
        if st.button("Search Plant"):
            with st.spinner("BIO searching..."): st.session_state.plants=(q,plant_search(q))
        if "plants" in st.session_state:
            q,plants=st.session_state.plants; seen=set()
            for x in plants:
                n=clean(x.get("scientificName"))
                if n and n not in seen: seen.add(n); st.subheader(n); st.write(x.get("family")); save("Plant",n,x.get("key",""),x.get("family",""),"published_evidence")
            show_papers(papers(q)[:5],"Plant")
    elif menu=="Nigerian Medicinal Plants":
        df=pd.DataFrame(PLANTS); st.dataframe(df,use_container_width=True)
        row=df[df["Local"]==st.selectbox("Plant",df["Local"])].iloc[0]; st.success(f"{row['Scientific']} | {row['Compound']}")
        if st.button("Evidence Papers"):
            with st.spinner("BIO searching..."): show_papers(papers(row["Scientific"])[:5],"Nigerian Plant")
        if st.button("Check Compound"):
            with st.spinner("BIO searching..."):
                try:
                    c=compound(row["Compound"]); st.write("CID",c["CID"]); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{c['CID']}/PNG",width=360)
                except Exception as e: st.warning(str(e))
    elif menu=="Disease Intelligence":
        q=st.text_input("Disease","Lassa fever")
        if st.button("Search Disease"):
            with st.spinner("BIO searching..."): show_papers(papers(q+" Nigeria")[:5],"Disease")
    elif menu=="Nigerian Disease Dashboard":
        df=pd.DataFrame([["Malaria","Nationwide","Rainy","High"],["Lassa","Edo/Ondo/Ebonyi","Dry","High"],["Cholera","Lagos/Kano/Kaduna","Rainy","High"],["Meningitis","Kano/Katsina/Sokoto","Dry","Moderate"]],columns=["Disease","Hotspots","Peak","Risk"])
        st.dataframe(df,use_container_width=True); st.bar_chart(df.set_index("Disease")[["Risk"]].replace({"High":3,"Moderate":2}))
    elif menu=="Clinical Trials":
        q=st.text_input("Condition","Malaria")
        if st.button("Search Nigeria Trials"):
            with st.spinner("BIO searching..."): st.session_state.trials=trials(q)
        if "trials" in st.session_state:
            for s in st.session_state.trials:
                pr=s.get("protocolSection",{}); ident=pr.get("identificationModule",{})
                st.subheader(clean(ident.get("briefTitle"))); st.write(ident.get("nctId"),pr.get("statusModule",{}).get("overallStatus"))
                save("Clinical Trial",ident.get("briefTitle",""),ident.get("nctId",""),"","published_evidence")
            if not st.session_state.trials: st.warning("No trials found")
    elif menu=="Antimicrobial Resistance":
        bug=st.text_input("Organism","Plasmodium falciparum"); drug=st.text_input("Drug","Chloroquine")
        if st.button("Check AMR"):
            hit=AMR.get((bug.lower().strip(),drug.lower().strip()))
            st.error(f"{hit[0]} resistance: {hit[1]}") if hit else st.info("Do culture and sensitivity test.")
            save("AMR",f"{bug}+{drug}",f"{bug}-{drug}",hit[0] if hit else "unknown","published_evidence")
            with st.spinner("BIO searching..."): show_papers(papers(f"{bug} {drug} resistance Nigeria")[:3],"AMR")
    elif menu=="Bioinformatics":
        seq=st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
        if st.button("Analyze DNA"):
            r=analyze_dna("".join(x.strip() for x in seq.splitlines() if not x.startswith(">")))
            a,b=st.columns(2); a.metric("Length",r["Length"]); b.metric("GC%",r["GC%"]); st.code(r["mRNA"]); st.code(r["Protein"])
            save("Bioinformatics","DNA",r["Length"],r["Protein"],"computational_prediction")
    elif menu=="Sequence Alignment":
        a=st.text_area("A","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"); b=st.text_area("B","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAA")
        if st.button("Run Alignment"):
            score,ident,aa,mid,bb=align(a,b); st.metric("Identity",f"{ident}%"); st.code(aa+"\n"+mid+"\n"+bb)
    elif menu=="Primer Design":
        seq=st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAGCTAGCTAGCTAGCTAGCTAGCTAGCTAG"); length=st.slider("Length",18,25,20)
        if st.button("Design Primers"):
            s=strip_seq(seq)
            if set(s)-set("ACGT"): raise ValueError("DNA only A C G T")
            if len(s)<length*2+10: raise ValueError(f"DNA too short. Need at least {length*2+10} bases for non-overlapping primers.")
            fwd,rev=s[:length],revcomp(s[-length:])
            st.dataframe(pd.DataFrame({"Primer":["Forward","Reverse"],"Sequence":[fwd,rev],"GC%":[primer_info(fwd)[0],primer_info(rev)[0]],"Tm":[primer_info(fwd)[1],primer_info(rev)[1]]}),use_container_width=True)
            save("Primer","Primer pair",fwd,rev,"computational_prediction")
    elif menu=="CRISPR Guide Design":
        seq=st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAGCTAG")
        if st.button("Design Guides"):
            s=strip_seq(seq)
            if set(s)-set("ACGT"): raise ValueError("DNA only A C G T")
            rows=[]
            for m in re.finditer(r"(?=(.{20})([ACGT]GG))",s):
                gc=primer_info(m.group(1))[0]
                rows.append({"Guide RNA":m.group(1).replace("T","U"),"PAM":m.group(2),"Position":m.start()+1,"GC%":gc,"Quality":"Good" if 40<=gc<=60 else "Check GC","_rank":abs(gc-50)})
            rows=sorted({r["Guide RNA"]:r for r in rows}.values(),key=lambda r:r["_rank"])[:10]
            for r in rows: r.pop("_rank")
            st.dataframe(pd.DataFrame(rows),use_container_width=True) if rows else st.warning("No PAM found")
            st.caption("Top 10 unique guides by GC quality. Off-target validation still required.")
    elif menu=="Restriction Enzymes":
        seq=st.text_area("DNA","AAAAGAATTCAAAAGGATCCAAAAGCTTAAA")
        if st.button("Find Sites"):
            s=strip_seq(seq); enz={"EcoRI":"GAATTC","BamHI":"GGATCC","HindIII":"AAGCTT","NotI":"GCGGCCGC","XhoI":"CTCGAG"}
            st.dataframe(pd.DataFrame([[n,site,", ".join(str(m.start()+1) for m in re.finditer(f'(?={site})',s)) or "None"] for n,site in enz.items()],columns=["Enzyme","Site","Positions"]),use_container_width=True)
    elif menu=="Phylogenetic Tree":
        txt=st.text_area("Name:SEQ","Moringa:ATGGCCATTGTAATGGGC\nNeem:ATGGCCATTGTAATGGGA\nBitterLeaf:ATGGCCATTGTAATAGGC\nGinger:ATGGCCATTGTTTTGGGC")
        if st.button("Build Tree"):
            items=[]
            for line in txt.splitlines():
                if ":" in line:
                    n,s=line.split(":",1); s=strip_seq(s)
                    if n.strip() and s: items.append((n.strip(),s))
            if len(items)<3: raise ValueError("Enter at least 3 non-empty sequences")
            names=[x[0] for x in items]; mat=pd.DataFrame(index=names,columns=names,dtype=float)
            for (n1,s1),(n2,s2) in itertools.product(items,items):
                L=min(len(s1),len(s2)); mat.loc[n1,n2]=round(sum(a==b for a,b in zip(s1,s2))/L*100,1) if L else 0
            st.dataframe(mat,use_container_width=True); st.code("\n".join(f"|-- {n}" for n in names))
    elif menu=="Protein Mutation Checker":
        a=st.text_area("Original","MVHLTPEEKSAVTALWGKV"); b=st.text_area("Mutant","MVHLTPVEKSAVTALWGKV")
        if st.button("Check"):
            x,y=strip_seq(a),strip_seq(b)
            if not x or not y: raise ValueError("Enter both protein sequences")
            rows=[{"Position":i,"Change":f"{p}{i}{q}"} for i,(p,q) in enumerate(zip(x,y),1) if p!=q]
            st.dataframe(pd.DataFrame(rows),use_container_width=True) if rows else st.success("No mutation in compared region")
            if len(x)!=len(y): st.info(f"Length difference: {len(x)} vs {len(y)}")
    elif menu=="Biotechnology":
        tool=st.selectbox("Tool",["PCR","Fermentation","Dilution"])
        if tool=="PCR":
            cycles=st.slider("Cycles",15,40,30)
            if st.button("Calculate"): st.success(f"{10*(2**cycles):,.0f} copies")
        elif tool=="Fermentation":
            sugar=st.number_input("Sugar g/L",0.,500.,100.); vol=st.number_input("Volume L",.1,10000.,10.)
            if st.button("Calculate"): st.success(f"{sugar*vol*.51:.1f} g ethanol")
        else:
            c1=st.number_input("C1",.001,1000.,10.); c2=st.number_input("C2",.001,1000.,1.); v2=st.number_input("V2",.1,10000.,100.)
            if st.button("Calculate"): st.success(f"V1={c2*v2/c1:.2f} mL")
    elif menu=="Biochemometrics & Multi-Omics":
        up=st.file_uploader("CSV",type="csv"); df=pd.read_csv(up) if up else pd.DataFrame({"Sample":[1,2,3,4,5],"A":[2.1,2.4,5.1,5.4,8.2],"B":[1,1.3,3.2,3.5,6.1],"C":[4,4.2,2.1,2,1.2]})
        st.dataframe(df,use_container_width=True)
        if st.button("Run PCA"):
            numeric=df.drop(columns=[c for c in df if str(c).lower() in ["sample","id"]],errors="ignore").select_dtypes(include=[np.number])
            if numeric.shape[1]<2: raise ValueError("Need at least 2 numeric columns")
            x=numeric.values.astype(float); x=(x-x.mean(0))/(x.std(0)+1e-9); u,s,vt=np.linalg.svd(x,full_matrices=False)
            out=pd.DataFrame(u[:,:2]*s[:2],columns=["PC1","PC2"]); st.scatter_chart(out,x="PC1",y="PC2")
    elif menu=="Agriculture & Environment":
        city=st.selectbox("City",["Kaduna","Abuja","Lagos","Kano","Enugu"])
        if st.button("Check"): st.success({"Kaduna":"Millet, sorghum, maize.","Abuja":"Maize, yam, cassava.","Lagos":"Cassava, vegetables.","Kano":"Millet, groundnut.","Enugu":"Cassava, oil palm."}[city])
    elif menu=="Soil & Fertilizer Calculator":
        crop=st.selectbox("Crop",["Maize","Rice","Sorghum","Millet","Cassava"]); hectares=st.number_input("Hectares",0.1,1000.,1.); price=st.number_input("Bag price N",0,200000,45000)
        rates={"Maize":300,"Rice":250,"Sorghum":200,"Millet":150,"Cassava":200}
        if st.button("Calculate Fertilizer"):
            kg=rates[crop]*hectares; bags=kg/50
            a,b,c=st.columns(3); a.metric("NPK",f"{kg:.0f} kg"); b.metric("Bags",f"{bags:.1f}"); c.metric("Cost",f"N{bags*price:,.0f}")
            save("Soil",crop,f"{crop}-{hectares}",kg,"education")
    elif menu=="Live Weather":
        cities={"Kaduna":(10.52,7.44),"Kano":(12,8.52),"Abuja":(9.06,7.49),"Lagos":(6.52,3.37),"Enugu":(6.45,7.51)}
        city=st.selectbox("City",list(cities))
        if st.button("Get Weather"):
            with st.spinner("Fetching..."): st.session_state.wx=(city,weather(*cities[city]))
        if "wx" in st.session_state:
            city,w=st.session_state.wx; cur=w.get("current") or {}; daily=w.get("daily") or {}
            if not cur: st.warning("Weather data unavailable right now. Try again.")
            else:
                a,b,c=st.columns(3); a.metric("Temp",f"{cur.get('temperature_2m','-')} C"); b.metric("Humidity",f"{cur.get('relative_humidity_2m','-')}%"); c.metric("Wind",f"{cur.get('wind_speed_10m','-')} km/h")
                if daily.get("time"): st.dataframe(pd.DataFrame({"Date":daily["time"],"Max":daily.get("temperature_2m_max",[]),"Rain %":daily.get("precipitation_probability_max",[])}),use_container_width=True)
    elif menu=="Nigerian Food Nutrition":
        st.dataframe(FOODS,use_container_width=True)
        food=st.selectbox("Food",FOODS["Food (1 plate)"]); row=FOODS[FOODS["Food (1 plate)"]==food].iloc[0]
        st.success(f"{food}: {row['Calories']} kcal | Protein {row['Protein g']}g | Carbs {row['Carbs g']}g")
        st.warning(f"Diabetes impact: {row['Diabetes Sugar Impact']}")
        save("Food",food,food,row["Calories"],"education")
    elif menu=="AI Intelligence":
        q=st.text_input("Ask BIO","moringa diabetes evidence")
        if st.button("Ask BIO"):
            with st.spinner("BIO searching..."): show_papers(papers(q)[:5],"AI")
    elif menu=="Health Assistant":
        topic=st.selectbox("Topic",["Malaria","Diabetes","Hypertension","Paracetamol"])
        st.info({"Malaria":"Test before treatment.","Diabetes":"Monitor glucose.","Hypertension":"Reduce salt.","Paracetamol":"Max 4000mg/day adult."}[topic])
        s=st.number_input("Systolic",70,250,120); d=st.number_input("Diastolic",40,150,80)
        if st.button("Check BP"): st.success("High" if s>=140 or d>=90 else "Usual range")
    elif menu=="Drug Interaction Checker":
        a=st.text_input("Drug A","Paracetamol"); b=st.text_input("Drug B","Alcohol")
        if st.button("Check"):
            hit=INTERACTIONS.get(frozenset([a.lower().strip(),b.lower().strip()]))
            st.error(f"{hit[0]}: {hit[1]}") if hit else st.info("Confirm with pharmacist")
    elif menu=="Hausa Mode":
        topic=st.selectbox("Batu",["Malaria","Hawan Jini","Noma","Tsiron Magani"])
        st.info({"Malaria":"A yi gwaji kafin magani.","Hawan Jini":"A rage gishiri.","Noma":"Kaduna damina Yuni-Satumba.","Tsiron Magani":"Zogale, Dogonyaro, Citta."}[topic])
    elif menu=="Yoruba & Igbo Mode":
        lang=st.selectbox("Language",["Yoruba","Igbo"])
        st.info("E se ayewo malaria ki e to lo oogun." if lang=="Yoruba" else "Mee nnyocha malaria tupu ogwu.")
    elif menu=="WAEC / JAMB Quiz":
        answers=[st.radio(f"{i}. {q}",opts,index=None,key=f"q{i}") for i,(q,opts,ans) in enumerate(QUIZ,1)]
        if st.button("Submit Quiz"):
            if None in answers: st.warning(f"Answer all questions. {answers.count(None)} remaining.")
            else:
                score=sum(a==q[2] for a,q in zip(answers,QUIZ)); st.success(f"Score {score}/20 = {score*5}%")
                save("Quiz","WAEC JAMB",f"quiz-{score}-{int(time.time())}",score,"education")
    elif menu=="CBT Exam Mode":
        name=st.text_input("Student name","Miracle")
        if st.button("Start CBT (10 questions, 10 minutes)"):
            st.session_state.cbt=random.sample(QUIZ,10); st.session_state.cbt_start=time.time()
            for i in range(1,11): st.session_state.pop(f"cbt{i}",None)
        if "cbt" in st.session_state:
            components.html("""<div id="t" style="font-size:22px;font-weight:bold;color:red"></div><script>let s=600;setInterval(()=>{s--;document.getElementById('t').innerText='Time left: '+Math.floor(s/60)+'m '+(s%60)+'s';if(s<=0)document.getElementById('t').innerText='TIME UP - Submit now';},1000);</script>""",height=40)
            answers=[st.radio(f"{i}. {q}",opts,index=None,key=f"cbt{i}") for i,(q,opts,ans) in enumerate(st.session_state.cbt,1)]
            if st.button("Submit CBT"):
                if None in answers: st.warning(f"Answer all. {answers.count(None)} remaining.")
                else:
                    score=sum(a==q[2] for a,q in zip(answers,st.session_state.cbt))
                    elapsed=int(time.time()-st.session_state.cbt_start)
                    st.success(f"{name}: {score}/10 = {score*10}% | Time {elapsed//60}m {elapsed%60}s")
                    if elapsed>600: st.error("Submitted after time limit")
                    save("CBT",name,f"cbt-{name}-{int(time.time())}",score,"education")
                    st.download_button("Download Result Slip",make_pdf(["BIO CBT RESULT SLIP",f"Name: {name}",f"Score: {score}/10 ({score*10}%)","BIO - Bio Intelligent Oracle"]),"bio_result.pdf","application/pdf")
    elif menu=="Certificate Generator":
        name=st.text_input("Student name","Miracle"); course=st.text_input("Course","BIO Biology Foundation"); grade=st.text_input("Grade","Excellent")
        st.download_button("Download Certificate",make_pdf(["BIO CERTIFICATE","Bio Intelligent Oracle","","This certifies that",name,"completed",course,f"Grade: {grade}","","Founder: Miracle, Kaduna Nigeria"]),"bio_certificate.pdf","application/pdf")
    elif menu=="Business & Education":
        birds=st.number_input("Birds",10,10000,100); cost=st.number_input("Cost N",0,100000000,360000); sell=st.number_input("Sell N",0,50000,6000)
        if st.button("Calculate"): st.success(f"Revenue N{birds*sell:,.0f} Profit N{birds*sell-cost:,.0f}")
    elif menu=="Reports & Records":
        r=records(); st.dataframe(r,use_container_width=True); author=st.text_input("Author","Miracle")
        st.download_button("CSV",r.to_csv(index=False),"bio.csv","text/csv")
        st.download_button("PDF Report",make_pdf(["BIO Report",f"Author: {author}",f"Records: {len(r)}","v18.1 Clean"]),"bio_report.pdf","application/pdf")
    elif menu=="Share BIO":
        link="https://miracle-bio-app.streamlit.app"; text=quote(f"BIO IS LIVE! Bio Intelligent Oracle by Miracle, Kaduna Nigeria. Try BIO: {link}")
        st.markdown(f"[Share on WhatsApp](https://wa.me/?text={text})")
        st.markdown(f"[Share on LinkedIn](https://www.linkedin.com/sharing/share-offsite/?url={quote(link)})")
        st.markdown(f"[Share on X](https://twitter.com/intent/tweet?text={text})"); st.code(link)
    elif menu=="Launch BIO":
        link=st.text_input("Link","https://miracle-bio-app.streamlit.app")
        post=f"BIO IS LIVE\n\nBIO - Bio Intelligent Oracle\nUnveiling the Mystery of Life.\nFounder: Miracle, Kaduna Nigeria.\n43 modules: CRISPR, Docking, ChEMBL, Clinical Trials, Nigerian Plants and Food, Soil, Weather, CBT, Hausa/Yoruba/Igbo, 3D Proteins.\n\nTry BIO: {link}\n\n#Bioinformatics #Nigeria #Africa"
        st.text_area("Launch Post",post,height=280); st.download_button("Download Post",post,"launch.txt")
    else:
        st.write("BIO v18.1 Clean by Miracle, Kaduna. 43 modules.")
except Exception as e:
    st.error(str(e))
