import streamlit as st, urllib.parse, urllib.request, json, re
import pandas as pd, numpy as np
st.set_page_config(page_title="BIO",page_icon="🧬",layout="wide")
st.title("🧬 BIO – Bio Intelligent Oracle")
st.caption("Unveiling the Mystery of Life. | Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
def get_json(u):
    r=urllib.request.Request(u,headers={"User-Agent":"BIO/1.0"})
    with urllib.request.urlopen(r,timeout=25) as x: return json.loads(x.read().decode())
@st.cache_data(ttl=3600)
def pubchem(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,TPSA,SMILES,IUPACName,ExactMass"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    return p,cid
def admet(p):
    mw,logp,tpsa=float(p["MolecularWeight"]),float(p.get("XLogP") or 0),float(p.get("TPSA") or 999)
    return max(100-(20 if mw>500 else 0)-(20 if not 0<=logp<=5 else 0)-(15 if p["HBondDonorCount"]>5 else 0)-(15 if p["HBondAcceptorCount"]>10 else 0)-(15 if tpsa>140 else 0)-(15 if p.get("RotatableBondCount",0)>10 else 0),0)
@st.cache_data(ttl=3600)
def uniprot(q): return get_json(f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}&size=5&format=json&fields=accession,id,organism_name,length,sequence")["results"]
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
PLANTS=[("Vernonia amygdalina","Bitter leaf","Vernodalin"),("Azadirachta indica","Neem","Azadirachtin"),("Artemisia annua","Sweet wormwood","Artemisinin"),("Curcuma longa","Turmeric","Curcumin"),("Garcinia kola","Bitter kola","Kolaviron"),("Moringa oleifera","Moringa","Quercetin"),("Zingiber officinale","Ginger","Gingerol"),("Allium sativum","Garlic","Allicin"),("Carica papaya","Pawpaw","Papain"),("Ocimum gratissimum","Scent leaf","Eugenol"),("Mangifera indica","Mango","Mangiferin"),("Psidium guajava","Guava","Quercetin")]
DISEASES={"Malaria":("Plasmodium falciparum malaria Nigeria","Artemisinin"),"Diabetes":("Type 2 diabetes Nigeria","Metformin"),"Cancer":("Cancer Nigeria natural compound","Curcumin"),"Lassa Fever":("Lassa fever Nigeria","Ribavirin"),"Hypertension":("Hypertension Nigeria","Amlodipine"),"Sickle Cell":("Sickle cell disease Nigeria","Hydroxyurea")}
menu=st.sidebar.radio("Menu",["Dashboard","Compound","Compare Compounds","Disease","Protein","Bioinformatics","Research Papers","African Plants","Data Analysis","Library","Health"])
if menu=="Dashboard":
    st.header("Welcome My King 👑"); st.write("Real research tool: compound, protein, DNA, disease, papers, data.")
    a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("Live Sources",3); c.metric("Version","1.2")
    st.info("Sources: PubChem, UniProt, Europe PMC")
elif menu=="Compound":
    st.header("🔬 Compound - PubChem")
    name=st.text_input("Name",st.selectbox("Example",["Quercetin","Emodin","Curcumin","Artemisinin","Caffeine","Aspirin"]))
    if st.button("Search",type="primary"):
        try:
            p,cid=pubchem(name); st.success(f"{name} | CID {cid} | ADMET {admet(p)}/100")
            x,y=st.columns(2); x.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
            with y:
                for k,v in p.items(): st.write(f"**{k}:** {v}")
            st.info(f"Explain Simple: {name} formula na {p.get('MolecularFormula')}, weight {p['MolecularWeight']}. LogP {p.get('XLogP')} mean {'e fit enter body cell well' if 0<=float(p.get('XLogP') or 0)<=5 else 'absorption fit hard'}. ADMET {admet(p)}/100 na prediction, no be proof say na drug.")
            st.session_state.lib.append({"name":name,"cid":cid,"formula":p.get("MolecularFormula"),"mw":p["MolecularWeight"],"logp":p.get("XLogP"),"admet":admet(p)})
        except Exception as e: st.error(e)
elif menu=="Compare Compounds":
    st.header("⚖️ Compare Compounds"); a=st.text_input("Compound A","Quercetin"); b=st.text_input("Compound B","Curcumin")
    if st.button("Compare",type="primary"):
        try:
            rows=[]
            for n in [a,b]:
                p,cid=pubchem(n); rows.append({"Name":n,"CID":cid,"Formula":p.get("MolecularFormula"),"MW":float(p["MolecularWeight"]),"LogP":float(p.get("XLogP") or 0),"TPSA":float(p.get("TPSA") or 0),"ADMET":admet(p)})
            df=pd.DataFrame(rows); st.dataframe(df)
            x,y=st.columns(2)
            with x: st.write("ADMET Score"); st.bar_chart(df.set_index("Name")["ADMET"])
            with y: st.write("Molecular Weight"); st.bar_chart(df.set_index("Name")["MW"])
            if df.ADMET[0]==df.ADMET[1]: st.success(f"Tie! Both get ADMET {df.ADMET[0]}/100. Check LogP/TPSA decide.")
            else: st.success(f"Higher ADMET: {df.loc[df.ADMET.idxmax(),'Name']}")
        except Exception as e: st.error(e)
elif menu=="Disease":
    st.header("🦠 Disease Research"); d=st.selectbox("Disease",list(DISEASES))
    q,drug=DISEASES[d]; st.info(f"Related compound to research: {drug} — go Compound menu search am. No be prescription.")
    if st.button("Search Papers",type="primary"):
        for r in papers(q):
            st.subheader(r.get("title","")); st.write(r.get("authorString",""),r.get("pubYear",""))
            if r.get("doi"): st.write("https://doi.org/"+r["doi"])
elif menu=="Protein":
    st.header("🧫 Protein - UniProt"); q=st.text_input("Search","Insulin human")
    if st.button("Search",type="primary"):
        for r in uniprot(q):
            acc=r["primaryAccession"]; st.subheader(f"{acc} {r.get('uniProtkbId','')}")
            st.write(r.get("organism",{}).get("scientificName"),"Length",r.get("sequence",{}).get("length"))
            st.markdown(f"[UniProt](https://www.uniprot.org/uniprotkb/{acc}) | [AlphaFold 3D](https://alphafold.ebi.ac.uk/entry/{acc})")
            with st.expander("Sequence"): st.code(r.get("sequence",{}).get("value",""))
elif menu=="Bioinformatics":
    st.header("🧬 DNA Analysis"); raw=st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
    dna=re.sub(r">.*\n|[^ATGCatgc]","",raw).upper()
    if st.button("Analyze",type="primary") and dna:
        st.write("Length",len(dna),"GC%",round((dna.count("G")+dna.count("C"))/len(dna)*100,2))
        st.write("mRNA"); st.code(dna.replace("T","U"))
        st.write("Protein"); st.code("".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3)))
        st.write("Reverse Complement"); st.code(dna.translate(str.maketrans("ATGC","TACG"))[::-1])
elif menu=="Research Papers":
    st.header("📚 Papers"); q=st.text_input("Topic","Malaria Nigeria artemisinin")
    if st.button("Search",type="primary"):
        for r in papers(q):
            st.subheader(r.get("title","")); st.write(r.get("authorString",""),r.get("pubYear",""))
            if r.get("doi"): st.write("https://doi.org/"+r["doi"])
elif menu=="African Plants":
    st.header("🌿 African Medicinal Plants"); st.table(pd.DataFrame(PLANTS,columns=["Plant","Common Name","Compound"]))
elif menu=="Data Analysis":
    st.header("📊 Data Analysis"); f=st.file_uploader("CSV/Excel",type=["csv","xlsx"])
    if f:
        df=pd.read_csv(f) if f.name.endswith("csv") else pd.read_excel(f); st.dataframe(df); st.write(df.describe(include="all"))
        num=df.select_dtypes(include="number")
        if len(num.columns)>=2:
            st.dataframe(num.corr()); st.line_chart(num)
            X=((num-num.mean())/num.std().replace(0,1)).dropna()
            if len(X)>2:
                u,s,vt=np.linalg.svd(X,full_matrices=False); st.write("PCA Variance %",np.round(s**2/np.sum(s**2)*100,2)); st.scatter_chart(pd.DataFrame({"PC1":u[:,0]*s[0],"PC2":u[:,1]*s[1]}))
    txt=st.text_input("Numbers","10,12,11,13,20,22")
    if st.button("Quick Stats"): st.write(pd.Series([float(x) for x in txt.split(",")]).describe())
elif menu=="Library":
    st.header("📁 Library")
    if st.session_state.lib:
        df=pd.DataFrame(st.session_state.lib); st.dataframe(df); st.download_button("Download CSV",df.to_csv(index=False),"BIO_Report.csv")
    else: st.info("Empty")
else:
    st.header("❤️ Health"); st.warning("No diagnosis, no prescription. Emergency = hospital.")
    t=st.selectbox("Topic",["Malaria","Lassa Fever","Diabetes","Hypertension"])
    st.write({"Malaria":"Test before treatment, use net.","Lassa Fever":"Avoid rat contamination, go hospital early.","Diabetes":"Check sugar, exercise, see doctor.","Hypertension":"Check BP, reduce salt."}[t])








