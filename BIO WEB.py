import streamlit as st, urllib.parse, urllib.request, json, re, html
import pandas as pd
st.set_page_config(page_title="BIO", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
if "history" not in st.session_state: st.session_state.history=[]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/2.4"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t): return html.unescape(re.sub(r"<[^>]+>","",t or ""))
@st.cache_data(ttl=3600)
def pubchem(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,TPSA,SMILES,IUPACName"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    return p,cid
def admet(p):
    s=100
    if float(p["MolecularWeight"])>500: s-=20
    if not 0<=float(p.get("XLogP") or 0)<=5: s-=20
    if p["HBondDonorCount"]>5: s-=15
    if p["HBondAcceptorCount"]>10: s-=15
    if float(p.get("TPSA") or 999)>140: s-=15
    if p.get("RotatableBondCount",0)>10: s-=15
    return max(s,0)
def show_compound(name):
    p,cid=pubchem(name); score=admet(p); st.session_state.history.append("Compound: "+name)
    st.success(f"{name} | CID {cid} | ADMET {score}/100")
    st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    for k,v in p.items(): st.write(k,":",v)
    st.info(f"Explain Simple: {name}, formula {p.get('MolecularFormula')}, ADMET {score}/100. Prediction only.")
    st.download_button("Download Report",f"BIO Report\n{name}\nCID {cid}\nADMET {score}/100\n{p}",f"BIO_{name}.txt")
    st.session_state.lib.append({"name":name,"cid":cid,"formula":p.get("MolecularFormula"),"mw":p["MolecularWeight"],"admet":score})
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    st.session_state.history.append("Papers: "+q); res=papers(q)
    if not res: st.warning("No paper found for: "+q); return 0
    for r in res:
        st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
        if r.get("doi"): st.write("https://doi.org/"+r["doi"])
    return len(res)
def ask_bio(q):
    q=q.lower()
    if "malaria" in q: return "Malaria na zazzabin cizon sauro. Parasite Plasmodium, mosquito carry am. Test before treatment, sleep under net. Related compound: Artemisinin."
    if "cholera" in q: return "Cholera na amai da gudawa from dirty water/food, bacteria Vibrio cholerae. Danger na dehydration. Drink ORS, clean water, go hospital quick."
    if "typhoid" in q: return "Typhoid na zazzabin typhoid from Salmonella typhi, dirty water/food. Fever, belle pain. Test for hospital, no self-medicate."
    if "hepatitis" in q: return "Hepatitis na inflammation for liver, virus fit cause am, eye fit yellow. Test and vaccine dey for hepatitis B. See doctor."
    if "dna" in q: return "DNA na instruction book for body. A-T, G-C. E make mRNA, mRNA make protein. Go DNA menu test am."
    if "protein" in q or "insulin" in q: return "Protein na worker for body. Insulin control sugar. Human insulin UniProt P01308, length 110. Go Protein menu."
    if "quercetin" in q: return "Quercetin na plant compound for Moringa, onion, apple. Formula C15H10O7, ADMET 100 for BIO prediction. No be proven drug yet."
    if "curcumin" in q: return "Curcumin na turmeric yellow compound. Formula C21H20O6. Research dey, proof for human still dey grow."
    if "moringa" in q: return "Moringa oleifera, zogale for Hausa. Get quercetin, vitamins. Go African Plants search am live."
    if "neem" in q or "dogonyaro" in q: return "Neem na dogonyaro, Azadirachta indica. Compound azadirachtin."
    if "diabetes" in q: return "Diabetes na sugar disease, insulin no work well. Check sugar, exercise, see doctor."
    if "lassa" in q: return "Lassa fever from rat contamination. Go hospital early."
    if "cancer" in q: return "Cancer na cell wey grow without control. Early test important. No cure claim."
    if "admet" in q: return "ADMET na prediction: Absorption, Distribution, Metabolism, Excretion, Toxicity. Score 100 na good sign, no be guarantee."
    if "who" in q and "you" in q: return "Na BIO be this, Bio Intelligent Oracle. Built in Nigeria, for the World."
    return None
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
PLANTS=[["Vernonia amygdalina","Bitter leaf","Vernodalin"],["Azadirachta indica","Neem","Azadirachtin"],["Artemisia annua","Sweet wormwood","Artemisinin"],["Curcuma longa","Turmeric","Curcumin"],["Moringa oleifera","Moringa","Quercetin"],["Zingiber officinale","Ginger","Gingerol"],["Allium sativum","Garlic","Allicin"],["Ocimum gratissimum","Scent leaf","Eugenol"],["Mangifera indica","Mango","Mangiferin"],["Psidium guajava","Guava","Quercetin"],["Carica papaya","Pawpaw","Carpaine"],["Anacardium occidentale","Cashew","Anacardic acid"],["Citrus sinensis","Orange","Hesperidin"],["Hibiscus sabdariffa","Zobo","Cyanidin"],["Parkia biglobosa","Locust bean","Catechin"],["Tamarindus indica","Tsamiya","Tartaric acid"],["Adansonia digitata","Baobab","Ascorbic acid"],["Khaya senegalensis","Mahogany","Limonin"],["Newbouldia laevis","Boundary tree","Lapachol"],["Gongronema latifolium","Utazi","Lupeol"]]
WORDS=[["Malaria","Zazzabin cizon sauro","Iba","Iba"],["Fever","Zazzabi","Iba","Ahu oku"],["Blood","Jini","Eje","Obara"],["Hospital","Asibiti","Ile iwosan","Ulo ogwu"],["Medicine","Magani","Oogun","Ogwu"],["Pain","Ciwo","Irora","Mgbu"],["Water","Ruwa","Omi","Mmiri"],["Doctor","Likita","Dokita","Dokita"],["Headache","Ciwon kai","Efori","Isi owuwa"],["Pregnancy","Ciki","Oyun","Ime"]]
DISEASES={"Malaria":("malaria Nigeria Plasmodium","Artemisinin"),"Diabetes":("diabetes Nigeria","Metformin"),"Cancer":("cancer Nigeria natural compound","Curcumin"),"Lassa Fever":("Lassa fever Nigeria","Ribavirin"),"Hypertension":("hypertension Nigeria","Amlodipine"),"Sickle Cell":("sickle cell Nigeria","Hydroxyurea"),"Cholera":("cholera Nigeria","ORS")}
menu=st.sidebar.selectbox("Menu",["Dashboard","Ask BIO","Compound","Compare","Disease","Protein","DNA","Papers","African Plants","Languages","Data","Library","Health"])
if menu=="Dashboard":
    st.header("Welcome My King"); st.write("Ask BIO, Compound, Compare, Disease, Protein, DNA, Papers, Plants, Languages, Data")
    a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("History",len(st.session_state.history)); c.metric("Version","2.4")
    st.info("Sources: PubChem, UniProt, Europe PMC")
    for h in st.session_state.history[-5:]: st.write("- "+h)
elif menu=="Ask BIO":
    st.header("Ask BIO - Smart"); st.write("Try: watin be cholera, explain aspirin")
    q=st.text_input("Your question","watin be cholera")
    if st.button("Ask"):
        st.session_state.history.append("Ask: "+q); ans=ask_bio(q)
        if ans:
            st.success(ans)
            topic=re.sub(r"watin be|wetin be|watin|wetin|explain|what is|tell me about|\?","",q.lower()).strip()
            st.write("Nigeria papers for:",topic)
            if show_papers(topic+" Nigeria")==0: show_papers(topic)
        else:
            topic=re.sub(r"watin be|wetin be|watin|wetin|explain|what is|tell me about|\?","",q.lower()).strip()
            st.info("BIO memory no get am, make I search live for: "+topic)
            try: show_compound(topic.title())
            except Exception:
                st.warning("No be compound. Na Nigeria papers be this:")
                if show_papers(topic+" Nigeria")==0: show_papers(topic)
elif menu=="Compound":
    st.header("Compound Search"); name=st.text_input("Compound name","Quercetin")
    if st.button("Search"):
        try: show_compound(name)
        except Exception as e: st.error(str(e))
elif menu=="Compare":
    st.header("Compare Compounds"); a=st.text_input("Compound A","Quercetin"); b=st.text_input("Compound B","Curcumin")
    if st.button("Compare"):
        try:
            rows=[]
            for n in [a,b]:
                p,cid=pubchem(n); rows.append({"Name":n,"CID":cid,"Formula":p.get("MolecularFormula"),"MW":float(p["MolecularWeight"]),"LogP":float(p.get("XLogP") or 0),"TPSA":float(p.get("TPSA") or 0),"ADMET":admet(p)})
            df=pd.DataFrame(rows); st.dataframe(df); x,y=st.columns(2)
            with x: st.write("ADMET"); st.bar_chart(df.set_index("Name")["ADMET"])
            with y: st.write("Molecular Weight"); st.bar_chart(df.set_index("Name")["MW"])
            st.success("Tie! Both ADMET "+str(df.ADMET[0])+"/100" if df.ADMET[0]==df.ADMET[1] else "Higher ADMET: "+df.loc[df.ADMET.idxmax(),"Name"])
        except Exception as e: st.error(str(e))
elif menu=="Disease":
    st.header("Disease Research"); d=st.selectbox("Disease",list(DISEASES.keys())); q,drug=DISEASES[d]
    st.info("Related compound: "+drug+". No be prescription.")
    if st.button("Search Papers"): show_papers(q)
elif menu=="Protein":
    st.header("Protein Search - UniProt"); q=st.text_input("Protein","Insulin human")
    if st.button("Search"):
        url=f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}&size=5&format=json&fields=accession,id,organism_name,length,sequence"
        for r in get_json(url)["results"]:
            acc=r["primaryAccession"]; st.subheader(acc+" "+r.get("uniProtkbId",""))
            st.write(r.get("organism",{}).get("scientificName"),"Length",r.get("sequence",{}).get("length"))
            st.write("UniProt: https://www.uniprot.org/uniprotkb/"+acc); st.write("AlphaFold: https://alphafold.ebi.ac.uk/entry/"+acc)
            st.code(r.get("sequence",{}).get("value",""))
elif menu=="DNA":
    st.header("DNA Analysis"); raw=st.text_area("DNA sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"); dna=re.sub(r"[^ATGCatgc]","",raw).upper()
    if st.button("Analyze") and dna:
        st.write("Length:",len(dna)); st.write("GC percent:",round((dna.count("G")+dna.count("C"))/len(dna)*100,2))
        st.write("mRNA:"); st.code(dna.replace("T","U"))
        st.write("Protein:"); st.code("".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3)))
        st.write("Reverse complement:"); st.code(dna.translate(str.maketrans("ATGC","TACG"))[::-1])
elif menu=="Papers":
    st.header("Research Papers"); q=st.text_input("Topic","malaria Nigeria artemisinin")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants":
    st.header("African Medicinal Plants - 20"); df=pd.DataFrame(PLANTS,columns=["Plant","Common Name","Compound"]); st.dataframe(df)
    plant=st.selectbox("Select plant",df["Plant"].tolist()); comp=df[df["Plant"]==plant]["Compound"].iloc[0]; st.write("Compound:",comp)
    if st.button("Search Compound Live"):
        try: show_compound(comp)
        except Exception: st.error("No result for "+comp)
elif menu=="Languages":
    st.header("Nigerian Health Languages"); st.dataframe(pd.DataFrame(WORDS,columns=["English","Hausa","Yoruba","Igbo"]))
elif menu=="Data":
    st.header("Data Analysis"); f=st.file_uploader("Upload CSV or Excel",type=["csv","xlsx"])
    if f:
        df=pd.read_csv(f) if f.name.endswith("csv") else pd.read_excel(f); st.dataframe(df); st.write(df.describe(include="all"))
        num=df.select_dtypes(include="number")
        if len(num.columns)>=2: st.dataframe(num.corr()); st.line_chart(num)
    txt=st.text_input("Numbers","10,12,11,13,20,22")
    if st.button("Quick Stats"): st.write(pd.Series([float(x) for x in txt.split(",")]).describe())
elif menu=="Library":
    st.header("Library")
    if st.session_state.lib:
        df=pd.DataFrame(st.session_state.lib); st.dataframe(df); st.download_button("Download CSV",df.to_csv(index=False),"BIO_Report.csv")
    else: st.info("Empty")
else:
    st.header("Health Education"); st.warning("No diagnosis, no prescription. Emergency = hospital.")
    t=st.selectbox("Topic",["Malaria","Lassa Fever","Diabetes","Hypertension","Cholera"])
    st.write({"Malaria":"Test before treatment, use net.","Lassa Fever":"Avoid rat contamination, go hospital early.","Diabetes":"Check sugar, exercise, see doctor.","Hypertension":"Check BP, reduce salt.","Cholera":"ORS, clean water, hospital quick."}[t])


