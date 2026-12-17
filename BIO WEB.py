import streamlit as st, urllib.parse, urllib.request, json, re, html
import pandas as pd, numpy as np
st.set_page_config(page_title="BIO",page_icon="🧬",layout="wide")
st.markdown("<style>.stButton>button{background:#0a7a42;color:white;border-radius:10px} h1{color:#0a7a42}</style>",unsafe_allow_html=True)
st.title("🧬 BIO – Bio Intelligent Oracle")
st.caption("Unveiling the Mystery of Life. | Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
def get_json(u):
    r=urllib.request.Request(u,headers={"User-Agent":"BIO/1.0"})
    with urllib.request.urlopen(r,timeout=25) as x: return json.loads(x.read().decode())
def clean(t): return html.unescape(re.sub(r"<[^>]+>","",t or ""))
@st.cache_data(ttl=3600)
def pubchem(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,TPSA,SMILES,IUPACName,ExactMass"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    return p,cid
def admet(p):
    mw,logp,tpsa=float(p["MolecularWeight"]),float(p.get("XLogP") or 0),float(p.get("TPSA") or 999)
    return max(100-(20 if mw>500 else 0)-(20 if not 0<=logp<=5 else 0)-(15 if p["HBondDonorCount"]>5 else 0)-(15 if p["HBondAcceptorCount"]>10 else 0)-(15 if tpsa>140 else 0)-(15 if p.get("RotatableBondCount",0)>10 else 0),0)
def show_compound(name):
    p,cid=pubchem(name); st.success(f"{name} | CID {cid} | ADMET {admet(p)}/100")
    x,y=st.columns(2); x.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    with y:
        for k,v in p.items(): st.write(f"**{k}:** {v}")
    st.info(f"Explain Simple: {name} formula {p.get('MolecularFormula')}, weight {p['MolecularWeight']}, LogP {p.get('XLogP')}. ADMET {admet(p)}/100 na prediction, no be proof say na drug.")
    st.session_state.lib.append({"name":name,"cid":cid,"formula":p.get("MolecularFormula"),"mw":p["MolecularWeight"],"logp":p.get("XLogP"),"admet":admet(p)})
@st.cache_data(ttl=3600)
def uniprot(q): return get_json(f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}&size=5&format=json&fields=accession,id,organism_name,length,sequence")["results"]
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    for r in papers(q):
        st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
        if r.get("doi"): st.write("https://doi.org/"+r["doi"])
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
PLANTS=[("Vernonia amygdalina","Bitter leaf","Vernodalin"),("Azadirachta indica","Neem","Azadirachtin"),("Artemisia annua","Sweet wormwood","Artemisinin"),("Curcuma longa","Turmeric","Curcumin"),("Garcinia kola","Bitter kola","Kolaviron"),("Moringa oleifera","Moringa","Quercetin"),("Zingiber officinale","Ginger","Gingerol"),("Allium sativum","Garlic","Allicin"),("Carica papaya","Pawpaw","Papain"),("Ocimum gratissimum","Scent leaf","Eugenol"),("Mangifera indica","Mango","Mangiferin"),("Psidium guajava","Guava","Quercetin")]
DISEASES={"Malaria":("Plasmodium falciparum malaria Nigeria","Artemisinin"),"Diabetes":("Type 2 diabetes Nigeria","Metformin"),"Cancer":("Cancer Nigeria natural compound","Curcumin"),"Lassa Fever":("Lassa fever Nigeria","Ribavirin"),"Hypertension":("Hypertension Nigeria","Amlodipine"),"Sickle Cell":("Sickle cell disease Nigeria","Hydroxyurea")}
WORDS=[("Malaria","Zazzabin cizon sauro","Iba","Ịba"),("Fever","Zazzabi","Iba","Ahụ ọkụ"),("Blood","Jini","Ẹjẹ","Ọbara"),("Hospital","Asibiti","Ile iwosan","Ụlọ ọgwụ"),("Medicine","Magani","Oogun","Ọgwụ"),("Pain","Ciwo","Irora","Mgbu"),("Water","Ruwa","Omi","Mmiri"),("Doctor","Likita","Dokita","Dọkịta")]
menu=st.sidebar.radio("Menu",["Dashboard","Compound","Compare Compounds","Disease","Protein","Bioinformatics","Research Papers","African Plants","Languages","Data Analysis","Library","Health"])
if menu=="Dashboard":
    st.header("Welcome My King 👑"); st.write("Compound, protein, DNA, disease, plants, languages, papers, data.")
    a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("Live Sources",3); c.metric("Version","1.3")
    st.info("Sources: PubChem, UniProt, Europe PMC")
elif menu=="Compound":
    st.header("🔬 Compound"); name









