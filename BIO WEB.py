import sqlite3, re, time
from collections import Counter
from urllib.parse import quote
import numpy as np, pandas as pd, requests, streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="BIO - Bio Intelligent Oracle", layout="wide")
st.markdown("<style>.block-container{padding:1rem .7rem}button{width:100%}@media(max-width:700px){h1{font-size:1.7rem}}</style>", unsafe_allow_html=True)
st.title("BIO - Bio Intelligent Oracle")
st.caption("Unveiling the Mystery of Life. Built in Nigeria, for the World. v14.0 Instant")

HEADERS = {"User-Agent": "Mozilla/5.0 BIO/14.0"}

@st.cache_resource
def db():
    c = sqlite3.connect("bio.db", check_same_thread=False)
    c.execute("""CREATE TABLE IF NOT EXISTS records(
        id INTEGER PRIMARY KEY, module TEXT, name TEXT, external_id TEXT,
        details TEXT, evidence TEXT, UNIQUE(module, external_id))""")
    c.commit(); return c

DB = db()

def clean(text):
    text = str(text or "").replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")
    text = re.sub(r"\\[a-zA-Z]+\{?", "", text)
    text = text.replace("}", "")
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", text)).strip()

def save(module, name, external_id, details, evidence):
    DB.execute("INSERT OR IGNORE INTO records(module,name,external_id,details,evidence) VALUES(?,?,?,?,?)",
               (module, clean(name), str(external_id), str(details), evidence)); DB.commit()

def records():
    return pd.read_sql("SELECT * FROM records ORDER BY id DESC", DB)

def get_json(url, params=None):
    r = requests.get(url, params=params, timeout=25, headers=HEADERS)
    r.raise_for_status(); return r.json()

def num(data, key):
    try: return float(data.get(key, 9999))
    except (TypeError, ValueError): return 9999

def clean_query(q):
    q = q.lower()
    for p in ["what is evidence for","what is the evidence for","tell me about","search for","please","?"]:
        q = q.replace(p, "")
    return " ".join(q.split()).strip()

@st.cache_data(ttl=86400, show_spinner=False)
def papers(query):
    q = clean_query(query)
    if not q: raise ValueError("Enter a research topic")
    err = None
    for _ in range(3):
        try:
            d = get_json("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                         {"query":q,"format":"json","pageSize":10,"resultType":"core"})
            return [{"ID":x.get("id",""),"Title":clean(x.get("title")),
                     "Authors":clean(x.get("authorString")),"Year":x.get("pubYear",""),
                     "DOI":x.get("doi",""),"Abstract":clean(x.get("abstractText"))}
                    for x in d.get("resultList",{}).get("result",[]) if x.get("title")]
        except Exception as e:
            err = e; time.sleep(2)
    raise RuntimeError(f"Europe PMC busy. Wait 1 minute. {err}")

def show_papers(items, module="Research"):
    if not items: st.warning("No papers found."); return
    for p in items:
        save(module, p["Title"], p["ID"], p["DOI"], "published_evidence")
        st.subheader(p["Title"]); st.write(p["Authors"], p["Year"], "DOI:", p["DOI"])
        with st.expander("Abstract"): st.write(p["Abstract"] or "No abstract returned.")

@st.cache_data(ttl=86400, show_spinner=False)
def compound(name):
    props = "MolecularFormula,MolecularWeight,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,IUPACName"
    d = get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{quote(name.strip().lower())}/property/{props}/JSON")
    rows = d.get("PropertyTable",{}).get("Properties",[])
    if not rows: raise ValueError("Compound not found in PubChem")
    return rows[0]

@st.cache_data(ttl=86400, show_spinner=False)
def protein(query):
    d = get_json("https://rest.uniprot.org/uniprotkb/search",
                 {"query":f"{query.strip()} AND organism_id:9606","format":"json","size":1,
                  "fields":"accession,protein_name,gene_names,organism_name,length,cc_function,sequence"})
    if not d.get("results"): raise ValueError("Protein not found in UniProt")
    x = d["results"][0]; seq = x.get("sequence",{}).get("value","")
    desc = x.get("proteinDescription",{})
    name = (desc.get("recommendedName",{}).get("fullName",{}).get("value")
            or (desc.get("submissionNames",[{}])[0].get("fullName",{}).get("value"))
            or x.get("primaryAccession","Protein"))
    fn = ""
    for c in x.get("comments",[]):
        if c.get("commentType")=="FUNCTION" and c.get("texts"):
            fn = c["texts"][0].get("value",""); break
    genes = x.get("genes",[])
    return {"Accession":x["primaryAccession"],"Name":name,
            "Gene":genes[0].get("geneName",{}).get("value","") if genes else "",
            "Organism":x.get("organism",{}).get("scientificName",""),
            "Length":len(seq),"Function":fn,"Sequence":seq}

@st.cache_data(ttl=86400, show_spinner=False)
def alphafold(accession):
    for version in ["v6","v4","v3"]:
        url = f"https://alphafold.ebi.ac.uk/files/AF-{accession}-F1-model_{version}.pdb"
        r = requests.get(url, timeout=25, headers=HEADERS)
        if r.ok and "ATOM" in r.text:
            return {"uniprotAccession":accession,
                    "uniprotDescription":"AlphaFold predicted structure",
                    "pdbUrl":url}, r.text
    raise ValueError(f"No AlphaFold structure found for {accession}")

@st.cache_data(ttl=86400, show_spinner=False)
def gene_search(symbol):
    d = get_json("https://mygene.info/v3/query",
                 {"q":f"symbol:{symbol.strip()} AND taxid:9606",
                  "fields":"symbol,name,summary,entrezgene,type_of_gene","size":1})
    if not d.get("hits"): raise ValueError("Gene not found")
    return d["hits"][0]

@st.cache_data(ttl=86400, show_spinner=False)
def plant_search(name):
    d = get_json("https://api.gbif.org/v1/species/search", {"q":name.strip(),"limit":5})
    if not d.get("results"): raise ValueError("Plant not found in GBIF")
    return d["results"]

def show_structure(pdb_text):
    safe = pdb_text.replace("`","").replace("${","")
    components.html(f"""
    <script src="https://3Dmol.org/build/3Dmol-min.js"></script>
    <div id="v" style="width:100%;height:520px;position:relative"></div>
    <script>
    let v=$3Dmol.createViewer("v",{{backgroundColor:"white"}});
    v.addModel(`{safe}`,"pdb");
    v.setStyle({{}},{{cartoon:{{color:"spectrum",thickness:1.2}}}});
    v.zoomTo(); v.zoom(1.4); v.spin("y",1); v.render();
    </script>""", height=540)

CODONS = {"UUU":"F","UUC":"F","UUA":"L","UUG":"L","CUU":"L","CUC":"L","CUA":"L","CUG":"L","AUU":"I","AUC":"I","AUA":"I","AUG":"M","GUU":"V","GUC":"V","GUA":"V","GUG":"V","UCU":"S","UCC":"S","UCA":"S","UCG":"S","CCU":"P","CCC":"P","CCA":"P","CCG":"P","ACU":"T","ACC":"T","ACA":"T","ACG":"T","GCU":"A","GCC":"A","GCA":"A","GCG":"A","UAU":"Y","UAC":"Y","UAA":"*","UAG":"*","CAU":"H","CAC":"H","CAA":"Q","CAG":"Q","AAU":"N","AAC":"N","AAA":"K","AAG":"K","GAU":"D","GAC":"D","GAA":"E","GAG":"E","UGU":"C","UGC":"C","UGA":"*","UGG":"W","CGU":"R","CGC":"R","CGA":"R","CGG":"R","AGU":"S","AGC":"S","AGA":"R","AGG":"R","GGU":"G","GGC":"G","GGA":"G","GGG":"G"}

@st.cache_data(show_spinner=False)
def analyze_dna(s):
    seq = "".join(s.upper().split()); bad = set(seq)-set("ACGTN")
    if not seq or bad: raise ValueError(f"Invalid DNA characters: {sorted(bad)}")
    mrna = seq.replace("T","U"); valid = [b for b in seq if b!="N"]
    if not valid: raise ValueError("DNA contains only N")
    return {"Length":len(seq),"GC%":round((valid.count("G")+valid.count("C"))/len(valid)*100,2),
            "Composition":dict(Counter(seq)),
            "Reverse Complement":seq.translate(str.maketrans("ACGTN","TGCAN"))[::-1],
            "mRNA":mrna,"Protein":"".join(CODONS.get(mrna[i:i+3],"X") for i in range(0,len(mrna)-2,3))}

menu = st.sidebar.selectbox("BIO Modules",[
 "Dashboard","Research Intelligence","Compound & Drug Discovery","Protein & Structure",
 "Gene Intelligence","Plant Intelligence","Disease Intelligence","Bioinformatics",
 "Biotechnology","Biochemometrics & Multi-Omics","Agriculture & Environment",
 "AI Intelligence","Health Assistant","Business & Education","Reports & Records",
 "Launch BIO","About BIO"])

try:
    if menu=="Dashboard":
        r=records(); a,b,c,d=st.columns(4)
        a.metric("Records",len(r)); b.metric("Modules Live",17)
        c.metric("Models","Instant Cache"); d.metric("Version","14.0")
        st.dataframe(pd.DataFrame({
            "Instant Model":["Europe PMC","PubChem ADMET","UniProt","AlphaFold 3D","MyGene","GBIF Plant","PCA","DNA Translation","PCR","BP Checker","Poultry Profit"],
            "Status":["Live"]*11}),use_container_width=True)
        if len(r): st.dataframe(r,use_container_width=True)

    elif menu=="Research Intelligence":
        q=st.text_input("Topic","Lassa fever Nigeria")
        if st.button("Search Papers"):
            with st.spinner("BIO searching..."): show_papers(papers(q))

    elif menu=="Compound & Drug Discovery":
        name=st.text_input("Compound","Quercetin")
        if st.button("Search PubChem"):
            with st.spinner("BIO searching..."):
                c=compound(name); st.session_state.compound=(name,c)
                save("Compound",name,c["CID"],c.get("MolecularFormula"),"published_evidence")
        if "compound" in st.session_state:
            name,c=st.session_state.compound
            st.success(f"{name} | PubChem CID {c['CID']}")
            st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{c['CID']}/PNG",width=420)
            st.dataframe(pd.DataFrame({"Property":list(c.keys()),"Value":[str(v) for v in c.values()]}),use_container_width=True)
            checks={"MW <=500":num(c,"MolecularWeight")<=500,"LogP <=5":num(c,"XLogP")<=5,
                    "HBD <=5":num(c,"HBondDonorCount")<=5,"HBA <=10":num(c,"HBondAcceptorCount")<=10,
                    "TPSA <=140":num(c,"TPSA")<=140}
            st.dataframe(pd.DataFrame({"ADMET Screen":list(checks),"Pass":list(checks.values())}),use_container_width=True)
            st.warning(f"Violations: {list(checks.values()).count(False)}. Computational prediction, requires experimental validation.")

    elif menu=="Protein & Structure":
        q=st.text_input("Protein","Insulin")
        if st.button("Search UniProt"):
            with st.spinner("BIO searching..."):
                p=protein(q); st.session_state.protein=p; st.session_state.pop("structure",None)
                save("Protein",p["Name"],p["Accession"],p["Gene"],"published_evidence")
        if "protein" in st.session_state:
            p=st.session_state.protein
            st.success(f"{p['Name']} | {p['Accession']} | {p['Length']} aa")
            st.write(p["Gene"],p["Organism"]); st.write(p["Function"]); st.code(p["Sequence"])
            st.bar_chart(pd.DataFrame({"Count":Counter(p["Sequence"])}).sort_index())
            st.download_button("Download FASTA",f">{p['Accession']}\n{p['Sequence']}\n",p["Accession"]+".fasta")
            st.subheader("3D Protein Structure: AlphaFold")
            if st.button("Load 3D Structure"):
                with st.spinner("Loading AlphaFold structure..."):
                    meta,pdb=alphafold(p["Accession"]); st.session_state.structure=(meta,pdb)
                    save("Protein Structure",p["Name"],p["Accession"],meta.get("pdbUrl",""),"computational_prediction")
            if "structure" in st.session_state:
                meta,pdb=st.session_state.structure
                st.success(f"AlphaFold: {meta.get('uniprotAccession')} | {clean(meta.get('uniprotDescription'))}")
                show_structure(pdb)
                st.caption("Blue N-terminus to red C-terminus. Drag to rotate, scroll to zoom.")
                st.download_button("Download PDB Structure",pdb,p["Accession"]+"_alphafold.pdb","chemical/x-pdb")

    elif menu=="Gene Intelligence":
        q=st.text_input("Gene symbol","INS")
        if st.button("Search Gene"):
            with st.spinner("BIO searching..."):
                g=gene_search(q); st.session_state.gene=g
                save("Gene",g.get("name",q),g.get("entrezgene",q),g.get("symbol",q),"published_evidence")
        if "gene" in st.session_state:
            g=st.session_state.gene
            st.success(f"{g.get('symbol')} | {clean(g.get('name'))}")
            st.write("Entrez ID:",g.get("entrezgene")); st.write("Type:",g.get("type_of_gene"))
            st.write(clean(g.get("summary")) or "No summary returned.")
            st.subheader("Latest Gene Papers"); show_papers(papers(g.get("symbol",""))[:5],"Gene Research")

    elif menu=="Plant Intelligence":
        q=st.text_input("Plant common or scientific name","Moringa oleifera")
        if st.button("Search Plant"):
            with st.spinner("BIO searching..."): st.session_state.plants=(q,plant_search(q))
        if "plants" in st.session_state:
            q,plants=st.session_state.plants; seen=set()
            for x in plants:
                name=clean(x.get("scientificName"))
                if not name or name in seen: continue
                seen.add(name); genus=x.get("genus") or name.split()[0]
                st.subheader(name)
                st.write("Family:",x.get("family"),"| Genus:",genus,"| Rank:",x.get("rank"))
                save("Plant",name,x.get("key",""),x.get("family",""),"published_evidence")
            st.subheader("Medicinal Evidence Papers"); show_papers(papers(q)[:5],"Plant Research")

    elif menu=="Disease Intelligence":
        q=st.text_input("Disease","Lassa fever")
        if st.button("Search Disease"): st.session_state.disease=q
        if "disease" in st.session_state:
            st.info("Disease education and published evidence only. BIO does not diagnose or prescribe.")
            with st.spinner("BIO searching..."):
                show_papers(papers(st.session_state.disease+" Nigeria")[:5],"Disease")

    elif menu=="Bioinformatics":
        seq=st.text_area("DNA / FASTA sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
        if st.button("Analyze DNA"):
            raw="".join(x.strip() for x in seq.splitlines() if not x.startswith(">"))
            r=analyze_dna(raw); a,b=st.columns(2)
            a.metric("Length",r["Length"]); b.metric("GC Content",f"{r['GC%']}%")
            st.write(r["Composition"]); st.code("Reverse Complement: "+r["Reverse Complement"])
            st.code("mRNA: "+r["mRNA"]); st.code("Protein: "+r["Protein"])
            save("Bioinformatics","DNA",r["Length"],r["Protein"],"computational_prediction")

    elif menu=="Biotechnology":
        tool=st.selectbox("Tool",["PCR Calculator","Fermentation Calculator","Gel Band Checker","Dilution C1V1=C2V2"])
        if tool=="PCR Calculator":
            cycles=st.slider("Cycles",15,40,30); copies=st.number_input("Starting copies",1,1000000,10)
            if st.button("Calculate PCR"): st.success(f"Theoretical copies: {copies*(2**cycles):,.0f}")
        elif tool=="Fermentation Calculator":
            sugar=st.number_input("Sugar g/L",0.0,500.0,100.0); vol=st.number_input("Volume L",0.1,10000.0,10.0)
            if st.button("Calculate Ethanol"): st.success(f"Theoretical ethanol: {sugar*vol*0.51:.1f} g")
        elif tool=="Gel Band Checker":
            bp=st.number_input("Band size bp",50,20000,500)
            if st.button("Interpret Band"): st.info(f"{bp} bp band. Compare with ladder and expected amplicon.")
        else:
            c1=st.number_input("C1",0.001,1000.0,10.0); c2=st.number_input("C2",0.001,1000.0,1.0); v2=st.number_input("V2 mL",0.1,10000.0,100.0)
            if st.button("Calculate Dilution"): st.success(f"Use V1 = {c2*v2/c1:.2f} mL stock, make up to {v2} mL.")

    elif menu=="Biochemometrics & Multi-Omics":
        up=st.file_uploader("Upload CSV",type="csv")
        df=pd.read_csv(up) if up else pd.DataFrame({"Sample":[1,2,3,4,5],"Metabolite_A":[2.1,2.4,5.1,5.4,8.2],"Metabolite_B":[1.0,1.3,3.2,3.5,6.1],"Protein_C":[4.0,4.2,2.1,2.0,1.2]})
        st.dataframe(df,use_container_width=True)
        numeric=df.drop(columns=[c for c in df.columns if str(c).lower() in ["sample","id","index"]],errors="ignore").select_dtypes(include=[np.number])
        if st.button("Run PCA"):
            if numeric.shape[1]<2: raise ValueError("CSV needs at least 2 numeric columns")
            x=numeric.values.astype(float); x=(x-x.mean(0))/(x.std(0)+1e-9)
            u,s,vt=np.linalg.svd(x,full_matrices=False)
            out=pd.DataFrame(u[:,:2]*s[:2],columns=["PC1","PC2"])
            st.dataframe(out); st.scatter_chart(out,x="PC1",y="PC2")
            st.write("Explained variance ratio:",np.round(s**2/np.sum(s**2),3).tolist()); st.write(numeric.describe())

    elif menu=="Agriculture & Environment":
        city=st.selectbox("City",["Kaduna","Abuja","Lagos","Kano","Enugu","Port Harcourt"])
        data={"Kaduna":["North West","June-September","Millet sorghum maize","Drought"],
              "Abuja":["North Central","April-October","Maize yam cassava","Flood"],
              "Lagos":["South West","March-November","Cassava vegetables","Flood"],
              "Kano":["North West","June-September","Millet groundnut","Drought"],
              "Enugu":["South East","March-November","Cassava oil palm","Erosion"],
              "Port Harcourt":["South South","February-December","Oil palm fish","Flood pollution"]}
        if st.button("Check Climate"):
            st.dataframe(pd.DataFrame({"Item":["City","Zone","Rain Season","Best Production","Risk"],"Result":[city]+data[city]}),use_container_width=True)
        animal=st.selectbox("Animal",["Goat","Chicken","Catfish"])
        if st.button("Check Animal"):
            st.success({"Goat":"Capra aegagrus hircus. Deworm, vaccinate PPR, dry house.",
                        "Chicken":"Gallus gallus domesticus. Vaccinate Newcastle, clean litter.",
                        "Catfish":"Clarias gariepinus. Monitor water quality and feeding."}[animal])

    elif menu=="AI Intelligence":
        q=st.text_input("Ask BIO","What is evidence for moringa and diabetes?")
        if st.button("Ask BIO"):
            st.info(f"Searching published evidence for: {clean_query(q)}")
            with st.spinner("BIO searching..."): show_papers(papers(q)[:5],"AI")
            st.caption("Evidence level: published evidence. Read full paper before conclusion.")

    elif menu=="Health Assistant":
        topic=st.selectbox("Health Education",["Malaria","Diabetes","Hypertension","Paracetamol Safety","Genotype"])
        st.info({"Malaria":"Fever, chills, headache. Test before treatment. Seek care urgently for convulsions, vomiting, weakness or confusion.",
                 "Diabetes":"Monitor glucose, medication adherence, diet, activity and foot care with clinician guidance.",
                 "Hypertension":"Check BP regularly, reduce salt, exercise, avoid smoking, take prescribed medicine consistently.",
                 "Paracetamol Safety":"Adult maximum commonly 4000 mg/day from all sources. Overdose can damage liver.",
                 "Genotype":"AA, AS, SS counselling should be with a qualified healthcare professional."}[topic])
        st.warning("Education only. BIO does not diagnose or prescribe.")
        s=st.number_input("Systolic",70,250,120); d=st.number_input("Diastolic",40,150,80)
        if st.button("Check BP Category"):
            st.success("High range: seek medical advice" if s>=140 or d>=90 else "Elevated: monitor" if s>=130 or d>=85 else "Within usual range")

    elif menu=="Business & Education":
        birds=st.number_input("Poultry birds",10,10000,100); cost=st.number_input("Total cost N",0,100000000,360000)
        sell=st.number_input("Sell price per bird N",0,50000,6000)
        if st.button("Calculate Poultry Profit"): st.success(f"Revenue N{birds*sell:,.0f} Profit N{birds*sell-cost:,.0f}")
        ans=st.radio("Quiz: Insulin gene?",["INS","HBB","BRCA1","TP53"])
        if st.button("Submit Quiz"): st.success("Correct" if ans=="INS" else "Wrong. Answer: INS")

    elif menu=="Reports & Records":
        r=records(); st.dataframe(r,use_container_width=True)
        st.download_button("Download CSV Report",r.to_csv(index=False),"bio_report.csv","text/csv")
        st.download_button("Download Markdown Report",
            f"# BIO Report\n\nUnveiling the Mystery of Life.\n\nRecords: {len(r)}\n\nLimitations: Computational predictions require experimental validation.\n",
            "bio_report.md","text/markdown")

    elif menu=="Launch BIO":
        link=st.text_input("BIO app link","https://miracle-bio-app.streamlit.app")
        post=f"""BIO IS LIVE

BIO - Bio Intelligent Oracle
Unveiling the Mystery of Life.

Built in Nigeria, for the World.

Search compounds, proteins and 3D structures, genes, plants, diseases, DNA, African research papers, agriculture, biotechnology, biochemometrics and health education in one platform.

Try BIO: {link}

#Bioinformatics #Biotechnology #Nigeria #Africa #Research #DrugDiscovery"""
        st.text_area("WhatsApp / LinkedIn Announcement",post,height=300)
        st.download_button("Download Launch Post",post,"bio_launch_post.txt","text/plain")

    else:
        st.write("BIO integrates biomedical, biotechnology, bioinformatics, protein structure, gene, plant, disease, drug discovery, agriculture, environment, biochemometrics, AI and African research priorities.")
        st.write("Evidence levels: established, published, computational prediction, hypothesis, unverified.")
        st.write("Streamlit storage is temporary. Export reports regularly.")

except Exception as e:
    st.error(str(e))
