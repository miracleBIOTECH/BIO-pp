import streamlit as st, urllib.parse, urllib.request, json, re, html
import pandas as pd
st.set_page_config(page_title="BIO", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
if "history" not in st.session_state: st.session_state.history=[]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/2.6"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t):
    t=html.unescape(html.unescape(t or ""))
    return re.sub(r"<[^>]+>","",t).strip()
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
ANS={
"malaria":{"Pidgin":"Malaria na zazzabin cizon sauro. Parasite Plasmodium, mosquito carry am. Test before treatment, sleep under net.","Hausa":"Malaria ita ce zazzabin cizon sauro. Kwayar Plasmodium ce, sauro ke yada ta. A yi gwaji kafin magani, a kwanta cikin gidan sauro.","English":"Malaria is caused by Plasmodium parasites transmitted by mosquitoes. Test before treatment and sleep under a net.","Yoruba":"Malaria je iba ti efon n tan ka, kokoro Plasmodium ni o n fa a. Se ayewo ki o to lo oogun, sun abe apo efon.","Igbo":"Malaria bu iba nke anwuta na-ebu, nje Plasmodium na-akpata ya. Nyochaa tupu ogwu, rahua n'ime ugbu anwuta."},
"cholera":{"Pidgin":"Cholera na amai da gudawa from dirty water/food, bacteria Vibrio cholerae. Drink ORS, clean water, go hospital quick.","Hausa":"Cholera ita ce amai da gudawa daga ruwan sha ko abinci mai datti, kwayar Vibrio cholerae. A sha ORS, ruwa mai tsafta, a je asibiti da wuri.","English":"Cholera is severe diarrhoea and vomiting from contaminated water/food, caused by Vibrio cholerae. Take ORS, clean water, go to hospital quickly.","Yoruba":"Cholera je igbe gbuuru ati eebi lati omi tabi ounje eleri, kokoro Vibrio cholerae. Mu ORS, omi mimo, lo ile iwosan ni kiakia.","Igbo":"Cholera bu afọ ọsịsa na agbọ site na mmiri maobu nri ruru unyi, nje Vibrio cholerae. Nuo ORS, mmiri di ocha, gaa ulo ogwu ngwa."},
"typhoid":{"Pidgin":"Typhoid na zazzabin typhoid from Salmonella typhi, dirty water/food. Test for hospital.","Hausa":"Typhoid zazzabi ne daga Salmonella typhi. A yi gwaji a asibiti.","English":"Typhoid fever is caused by Salmonella typhi from contaminated water/food. Get tested.","Yoruba":"Typhoid je iba lati Salmonella typhi, omi tabi ounje eleri. Se ayewo ni ile iwosan.","Igbo":"Typhoid bu ahu oku site na Salmonella typhi. Nyochaa n'ulo ogwu."},
"hepatitis":{"Pidgin":"Hepatitis na inflammation for liver, eye fit yellow. Vaccine dey for hepatitis B.","Hausa":"Hepatitis kumburin hanta ne, ido na iya yin rawaya. Akwai rigakafin hepatitis B.","English":"Hepatitis is liver inflammation, eyes may turn yellow. Hepatitis B vaccine exists.","Yoruba":"Hepatitis je wiwu edo, oju le di ofeefee. Ajesara hepatitis B wa.","Igbo":"Hepatitis bu mbufụt imeju, anya nwere ike icha odo. Ogwu mgbochi hepatitis B di."},
"dna":{"Pidgin":"DNA na instruction book for body. A-T, G-C. E make mRNA, mRNA make protein.","Hausa":"DNA littafin umarni ne na jiki. A-T, G-C.","English":"DNA is the instruction book of the body. A-T, G-C. It makes mRNA, mRNA makes protein.","Yoruba":"DNA je iwe ilana ara. A-T, G-C. O n se mRNA, mRNA n se protein.","Igbo":"DNA bu akwukwo ntuziaka ahu. A-T, G-C. O na-eme mRNA, mRNA na-eme protein."},
"diabetes":{"Pidgin":"Diabetes na sugar disease, insulin no work well. Check sugar, see doctor.","Hausa":"Diabetes cutar suga ce. A duba suga, a ga likita.","English":"Diabetes is a sugar disease where insulin does not work well.","Yoruba":"Diabetes je arun suga, insulin ko sise daradara. Wo dokita.","Igbo":"Diabetes bu oria shuga, insulin anaghi aru oru nke oma. Hu dokita."},
"lassa":{"Pidgin":"Lassa fever from rat contamination. Go hospital early.","Hausa":"Zazzabin Lassa daga bera ne. A je asibiti da wuri.","English":"Lassa fever comes from rat contamination. Go to hospital early.","Yoruba":"Iba Lassa lati eku ni. Lo ile iwosan ni kutukutu.","Igbo":"Ahu oku Lassa sitere na oke. Gaa ulo ogwu n'oge."},
"cancer":{"Pidgin":"Cancer na cell wey grow without control. Early test important.","Hausa":"Cancer kwayar halitta ce da ke girma ba tare da iko ba.","English":"Cancer is cells growing without control. Early testing is important.","Yoruba":"Cancer je selu ti o n dagba lai si ijanu. Ayewo kutukutu se pataki.","Igbo":"Cancer bu mkpụrụ ndụ na-eto na-enweghi njikwa. Nnyocha n'oge di mkpa."}}
def ask_bio(q,lang):
    q=q.lower()
    for k in ANS:
        if k in q: return ANS[k][lang]
    if "protein" in q or "insulin" in q: return "Protein na worker for body. Insulin control sugar. UniProt P01308, length 110."
    if "quercetin" in q: return "Quercetin na plant compound for Moringa, onion, apple. C15H10O7, ADMET 100 prediction."
    if "curcumin" in q: return "Curcumin na turmeric yellow compound. C21H20O6."
    if "moringa" in q: return "Moringa oleifera, zogale. Get quercetin, vitamins."
    if "neem" in q or "dogonyaro" in q: return "Neem na dogonyaro, Azadirachta indica. Compound azadirachtin."
    if "admet" in q: return "ADMET: Absorption, Distribution, Metabolism, Excretion, Toxicity. Prediction only."
    if "who" in q and "you" in q: return "Na BIO be this, Bio Intelligent Oracle. Built in Nigeria, for the World."
    return None
def topic_of(q): return re.sub(r"watin be|wetin be|watin|wetin|explain|what is|tell me about|menene|me ye|kini|gini bu|\?","",q.lower()).strip()
QUIZ=[("Wetin cause malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA base pair: A dey pair with?",["G","C","T","A"],"T"),("Quercetin dey inside which plant?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera danger pass na?",["Dehydration","Hair loss","Blindness","Cough"],"Dehydration"),("Insulin dey control?",["Blood sugar","Blood pressure","Temperature","Breathing"],"Blood sugar")]
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
PLANTS=[["Vernonia amygdalina","Bitter leaf","Vernodalin"],["Azadirachta indica","Neem","Azadirachtin"],["Artemisia annua","Sweet wormwood","Artemisinin"],["Curcuma longa","Turmeric","Curcumin"],["Moringa oleifera","Moringa","Quercetin"],["Zingiber officinale","Ginger","Gingerol"],["Allium sativum","Garlic","Allicin"],["Ocimum gratissimum","Scent leaf","Eugenol"],["Mangifera indica","Mango","Mangiferin"],["Psidium guajava","Guava","Quercetin"],["Carica papaya","Pawpaw","Carpaine"],["Anacardium occidentale","Cashew","Anacardic acid"],["Citrus sinensis","Orange","Hesperidin"],["Hibiscus sabdariffa","Zobo","Cyanidin"],["Parkia biglobosa","Locust bean","Catechin"],["Tamarindus indica","Tsamiya","Tartaric acid"],["Adansonia digitata","Baobab","Ascorbic acid"],["Khaya senegalensis","Mahogany","Limonin"],["Newbouldia laevis","Boundary tree","Lapachol"],["Gongronema latifolium","Utazi","Lupeol"]]
WORDS=[["Malaria","Zazzabin cizon sauro","Iba","Iba"],["Fever","Zazzabi","Iba","Ahu oku"],["Blood","Jini","Eje","Obara"],["Hospital","Asibiti","Ile iwosan","Ulo ogwu"],["Medicine","Magani","Oogun","Ogwu"],["Pain","Ciwo","Irora","Mgbu"],["Water","Ruwa","Omi","Mmiri"],["Doctor","Likita","Dokita","Dokita"],["Headache","Ciwon kai","Efori","Isi owuwa"],["Pregnancy","Ciki","Oyun","Ime"]]
DISEASES={"Malaria":("malaria Nigeria Plasmodium","Artemisinin"),"Diabetes":("diabetes Nigeria","Metformin"),"Cancer":("cancer Nigeria natural compound","Curcumin"),"Lassa Fever":("Lassa fever Nigeria","Ribavirin"),"Hypertension":("hypertension Nigeria","Amlodipine"),"Sickle Cell":("sickle cell Nigeria","Hydroxyurea"),"Cholera":("cholera Nigeria","ORS")}
menu=st.sidebar.selectbox("Menu",["Dashboard","Ask BIO","Quiz","Compound","Compare","Disease","Protein","DNA","Papers","African Plants","Languages","Data","Library","Health"])
if menu=="Dashboard":
    st.header("Welcome My King")
    a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("History",len(st.session_state.history)); c.metric("Version","2.6")
    st.info("Sources: PubChem, UniProt, Europe PMC")
    for h in st.session_state.history[-5:]: st.write("- "+h)
elif menu=="Ask BIO":
    st.header("Ask BIO - Smart")
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"])
    q=st.text_input("Your question","kini malaria")
    if st.button("Ask"):
        st.session_state.history.append(f"Ask ({lang}): "+q); ans=ask_bio(q,lang); topic=topic_of(q)
        if ans:
            st.success(ans); st.session_state.history.append("BIO: "+ans)
            st.write("Nigeria papers for:",topic)
            if show_papers(topic+" Nigeria")==0: show_papers(topic)
        else:
            st.info("BIO memory no get am, make I search live for: "+topic)
            try: show_compound(topic.title())
            except Exception:
                st.warning("No be compound. Na Nigeria papers be this:")
                if show_papers(topic+" Nigeria")==0: show_papers(topic)
    if st.session_state.history: st.download_button("Download History","\n".join(st.session_state.history),"BIO_History.txt")
elif menu=="Quiz":
    st.header("BIO Quiz - Student Mode")
    with st.form("quiz"):
        picks=[st.radio(f"{i+1}. {q}",opts,key=f"q{i}") for i,(q,opts,ans) in enumerate(QUIZ)]
        done=st.form_submit_button("Submit Quiz")
    if done:
        score=sum(1 for pick,(q,opts,ans) in zip(picks,QUIZ) if pick==ans)
        st.success(f"Score: {score}/5 = {score*2}/10")
        st.session_state.history.append(f"Quiz: {score}/5")
        for pick,(q,opts,ans) in zip(picks,QUIZ):
            st.write(("Correct: " if pick==ans else "Wrong: ")+q+" Answer: "+ans)
        if score==5: st.balloons()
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
            with x: st.bar_chart(df.set_index("Name")["ADMET"])
            with y: st.bar_chart(df.set_index("Name")["MW"])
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
        st.write("Length:",len(dna),"GC percent:",round((dna.count("G")+dna.count("C"))/len(dna)*100,2))
        st.code(dna.replace("T","U")); st.code("".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3)))
        st.code(dna.translate(str.maketrans("ATGC","TACG"))[::-1])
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




