import streamlit as st, urllib.parse, urllib.request, json, re, html
import pandas as pd, numpy as np

st.set_page_config(page_title="BIO", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")

if "lib" not in st.session_state:
    st.session_state.lib = []

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent":"BIO/2.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode())

def clean(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t or ""))

@st.cache_data(ttl=3600)
def pubchem(name):
    s = urllib.parse.quote(name.strip())
    props = "MolecularFormula,MolecularWeight,XLogP,HBondDonorCount,HBondAcceptorCount,RotatableBondCount,TPSA,SMILES,IUPACName"
    p = get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid = get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    return p, cid

def admet(p):
    score = 100
    if float(p["MolecularWeight"]) > 500: score -= 20
    if not 0 <= float(p.get("XLogP") or 0) <= 5: score -= 20
    if p["HBondDonorCount"] > 5: score -= 15
    if p["HBondAcceptorCount"] > 10: score -= 15
    if float(p.get("TPSA") or 999) > 140: score -= 15
    if p.get("RotatableBondCount",0) > 10: score -= 15
    return max(score,0)

def show_compound(name):
    p,cid = pubchem(name)
    st.success(f"{name} | CID {cid} | ADMET {admet(p)}/100")
    st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    for k,v in p.items():
        st.write(k, ":", v)
    st.info(f"Explain Simple: {name}, formula {p.get('MolecularFormula')}, ADMET {admet(p)}/100. Prediction only, no be drug proof.")
    st.session_state.lib.append({"name":name,"cid":cid,"formula":p.get("MolecularFormula"),"mw":p["MolecularWeight"],"admet":admet(p)})

@st.cache_data(ttl=3600)
def papers(q):
    return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]

def show_papers(q):
    for r in papers(q):
        st.subheader(clean(r.get("title")))
        st.write(clean(r.get("authorString")), r.get("pubYear",""))
        if r.get("doi"): st.write("https://doi.org/"+r["doi"])

PLANTS = [
["Vernonia amygdalina","Bitter leaf","Vernodalin"],
["Azadirachta indica","Neem","Azadirachtin"],
["Artemisia annua","Sweet wormwood","Artemisinin"],
["Curcuma longa","Turmeric","Curcumin"],
["Moringa oleifera","Moringa","Quercetin"],
["Zingiber officinale","Ginger","Gingerol"],
["Allium sativum","Garlic","Allicin"],
["Ocimum gratissimum","Scent leaf","Eugenol"],
["Mangifera indica","Mango","Mangiferin"],
]

WORDS = [
["Malaria","Zazzabin cizon sauro","Iba","Iba"],
["Fever","Zazzabi","Iba","Ahu oku"],
["Blood","Jini","Eje","Obara"],
["Hospital","Asibiti","Ile iwosan","Ulo ogwu"],
["Medicine","Magani","Oogun","Ogwu"],
["Pain","Ciwo","Irora","Mgbu"],
["Water","Ruwa","Omi","Mmiri"],
["Doctor","Likita","Dokita","Dokita"],
]

DISEASES = {
"Malaria":("malaria Nigeria Plasmodium","Artemisinin"),
"Diabetes":("diabetes Nigeria","Metformin"),
"Cancer":("cancer Nigeria natural compound","Curcumin"),
"Lassa Fever":("Lassa fever Nigeria","Ribavirin"),
"Hypertension":("hypertension Nigeria","Amlodipine"),
}

menu = st.sidebar.selectbox("Menu", ["Dashboard","Compound","Compare","Disease","Protein","DNA","Papers","African Plants","Languages","Data","Library","Health"])

if menu == "Dashboard":
    st.header("Welcome My King")
    st.write("Compound, Compare, Disease, Protein, DNA, Papers, Plants, Languages, Data")
    a,b,c = st.columns(3)
    a.metric("Saved", len(st.session_state.lib))
    b.metric("Live Sources", 3)
    c.metric("Version", "2.0")
    st.info("Sources: PubChem, UniProt, Europe PMC")

elif menu == "Compound":
    st.header("Compound Search")
    name = st.text_input("Compound name", "Quercetin")
    if st.button("Search"):
        try: show_compound(name)
        except Exception as e: st.error(str(e))

elif menu == "Compare":
    st.header("Compare Compounds")
    a = st.text_input("Compound A", "Quercetin")
    b = st.text_input("Compound B", "Curcumin")
    if st.button("Compare"):
        try:
            rows=[]
            for n in [a,b]:
                p,cid = pubchem(n)
                rows.append({"Name":n,"CID":cid,"Formula":p.get("MolecularFormula"),"MW":float(p["MolecularWeight"]),"LogP":float(p.get("XLogP") or 0),"ADMET":admet(p)})
            df = pd.DataFrame(rows)
            st.dataframe(df)
            st.bar_chart(df.set_index("Name")["ADMET"])
            if df.ADMET[0] == df.ADMET[1]:
                st.success("Tie! Both ADMET " + str(df.ADMET[0]) + "/100")
            else:
                st.success("Higher ADMET: " + df.loc[df.ADMET.idxmax(),"Name"])
        except Exception as e: st.error(str(e))

elif menu == "Disease":
    st.header("Disease Research")
    d = st.selectbox("Disease", list(DISEASES.keys()))
    q,drug = DISEASES[d]
    st.info("Related compound to research: " + drug + ". No be prescription.")
    if st.button("Search Papers"):
        show_papers(q)

elif menu == "Protein":
    st.header("Protein Search - UniProt")
    q = st.text_input("Protein", "Insulin human")
    if st.button("Search"):
        url = f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}&size=5&format=json&fields=accession,id,organism_name,length,sequence"
        for r in get_json(url)["results"]:
            acc = r["primaryAccession"]
            st.subheader(acc + " " + r.get("uniProtkbId",""))
            st.write(r.get("organism",{}).get("scientificName"), "Length", r.get("sequence",{}).get("length"))
            st.write("https://www.uniprot.org/uniprotkb/" + acc)
            st.write("https://alphafold.ebi.ac.uk/entry/" + acc)
            st.code(r.get("sequence",{}).get("value",""))

elif menu == "DNA":
    st.header("DNA Analysis")
    raw = st.text_area("DNA sequence", "ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
    dna = re.sub(r"[^ATGCatgc]", "", raw).upper()
    if st.button("Analyze") and dna:
        st.write("Length:", len(dna))
        st.write("GC percent:", round((dna.count("G")+dna.count("C"))/len(dna)*100,2))
        st.write("mRNA:"); st.code(dna.replace("T","U"))
        st.write("Reverse complement:"); st.code(dna.translate(str.maketrans("ATGC","TACG"))[::-1])

elif menu == "Papers":
    st.header("Research Papers")
    q = st.text_input("Topic", "malaria Nigeria artemisinin")
    if st.button("Search"):
        show_papers(q)

elif menu == "African Plants":
    st.header("African Medicinal Plants")
    df = pd.DataFrame(PLANTS, columns=["Plant","Common Name","Compound"])
    st.dataframe(df)
    plant = st.selectbox("Select plant", df["Plant"].tolist())
    comp = df[df["Plant"]==plant]["Compound"].iloc[0]
    st.write("Compound:", comp)
    if st.button("Search Compound Live"):
        try: show_compound(comp)
        except Exception as e: st.error("No result for " + comp)

elif menu == "Languages":
    st.header("Nigerian Health Languages")
    df = pd.DataFrame(WORDS, columns=["English","Hausa","Yoruba","Igbo"])
    st.dataframe(df)
    st.info("BIO go speak our language, no be only English.")

elif menu == "Data":
    st.header("Data Analysis")
    f = st.file_uploader("Upload CSV or Excel", type=["csv","xlsx"])
    if f:
        df = pd.read_csv(f) if f.name.endswith("csv") else pd.read_excel(f)
        st.dataframe(df)
        st.write(df.describe(include="all"))
        num = df.select_dtypes(include="number")
        if len(num.columns) >= 2:
            st.dataframe(num.corr())
            st.line_chart(num)
    txt = st.text_input("Numbers", "10,12,11,13,20,22")
    if st.button("Quick Stats"):
        st.write(pd.Series([float(x) for x in txt.split(",")]).describe())

elif menu == "Library":
    st.header("Library")
    if st.session_state.lib:
        df = pd.DataFrame(st.session_state.lib)
        st.dataframe(df)
        st.download_button("Download CSV", df.to_csv(index=False), "BIO_Report.csv")
    else:
        st.info("Empty. Search compound first.")










