import streamlit as st, urllib.parse, urllib.request, json, re, html, random
import pandas as pd
st.set_page_config(page_title="BIO", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
if "lib" not in st.session_state: st.session_state.lib=[]
if "history" not in st.session_state: st.session_state.history=[]
if "card" not in st.session_state: st.session_state.card=1
if "show" not in st.session_state: st.session_state.show=False
if "feedback" not in st.session_state: st.session_state.feedback=[]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/3.6"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t):
    t=html.unescape(html.unescape(t or "")); return re.sub(r"<[^>]+>","",t).strip()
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
    st.success(f"{name} | CID {cid} | ADMET {score}/100"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    for k,v in p.items(): st.write(k,":",v)
    st.download_button("Download Report",f"BIO {name} CID {cid} ADMET {score}/100 {p}",f"BIO_{name}.txt")
    st.session_state.lib.append({"name":name,"cid":cid,"formula":p.get("MolecularFormula"),"mw":p["MolecularWeight"],"admet":score})
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    res=papers(q)
    if not res: st.warning("No paper: "+q); return 0
    for r in res:
        st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
        if r.get("doi"): st.write("https://doi.org/"+r["doi"])
    return len(res)
ANS={
"malaria":{"Pidgin":"Malaria Plasmodium, mosquito. Test before treatment.","Hausa":"Malaria zazzabin sauro.","English":"Malaria Plasmodium.","Yoruba":"Malaria iba efon.","Igbo":"Malaria iba anwuta."},
"cholera":{"Pidgin":"Cholera Vibrio. ORS.","Hausa":"Cholera gudawa.","English":"Cholera Vibrio.","Yoruba":"Cholera igbe.","Igbo":"Cholera afo."},
"typhoid":{"Pidgin":"Typhoid Salmonella typhi.","Hausa":"Typhoid Salmonella.","English":"Typhoid Salmonella.","Yoruba":"Typhoid Salmonella.","Igbo":"Typhoid Salmonella."},
"dna":{"Pidgin":"DNA instruction book A-T G-C.","Hausa":"DNA littafi.","English":"DNA book.","Yoruba":"DNA iwe.","Igbo":"DNA akwukwo."},
"diabetes":{"Pidgin":"Diabetes sugar disease.","Hausa":"Diabetes suga.","English":"Diabetes sugar.","Yoruba":"Diabetes suga.","Igbo":"Diabetes shuga."},
"hiv":{"Pidgin":"HIV attack body defence.","Hausa":"HIV garkuwa.","English":"HIV immune.","Yoruba":"HIV agbara.","Igbo":"HIV nchekwa."},
"tuberculosis":{"Pidgin":"TB cough 2 weeks test.","Hausa":"TB tari 2.","English":"TB cough 2 weeks.","Yoruba":"TB iko 2.","Igbo":"TB ukwara 2."},
"ulcer":{"Pidgin":"Ulcer H. pylori.","Hausa":"Ulcer H. pylori.","English":"Ulcer H. pylori.","Yoruba":"Ulcer H. pylori.","Igbo":"Ulcer H. pylori."},
"genotype":{"Pidgin":"Genotype AA AS SS.","Hausa":"Genotype AA AS SS.","English":"Genotype AA AS SS.","Yoruba":"Genotype AA AS SS.","Igbo":"Genotype AA AS SS."},
"hypertension":{"Pidgin":"Hypertension silent killer. BP Checker dey menu, normal below 120/80.","Hausa":"Hypertension hawan jini.","English":"Hypertension high BP.","Yoruba":"Hypertension eje riru.","Igbo":"Hypertension obara."},
"bmi":{"Pidgin":"BMI normal 18.5-24.9.","Hausa":"BMI 18.5-24.9.","English":"BMI 18.5-24.9.","Yoruba":"BMI 18.5-24.9.","Igbo":"BMI 18.5-24.9."},
"water":{"Pidgin":"Water: about 33ml per kg. 70kg na 2.3 litres. Water Calculator dey menu.","Hausa":"Ruwa 33ml kowane kg.","English":"Water 33ml per kg.","Yoruba":"Omi 33ml fun kg.","Igbo":"Mmiri 33ml kwa kg."}}
def ask_bio(q,lang):
    q=q.lower()
    if " tb" in q: return ANS["tuberculosis"][lang]
    if "blood pressure" in q or " bp" in q: return ANS["hypertension"][lang]
    for k in ANS:
        if k in q: return ANS[k][lang]
    if "insulin" in q: return "Insulin P01308."
    if "quercetin" in q: return "Quercetin Moringa C15H10O7."
    return None
def topic_of(q): return re.sub(r"wetin be|wetin|what is|menene|kini|\?","",q.lower()).strip()
QUIZ1=[("Malaria cause?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A?",["G","C","T","A"],"T"),("Quercetin?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera danger?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
QUIZ2=[("ADMET A?",["Absorption","Antibody","Atom","Amino"],"Absorption"),("Curcumin?",["Turmeric","Garlic","Neem","Zobo"],"Turmeric"),("Dogonyaro?",["Azadirachta indica","Moringa","Curcuma","Allium"],"Azadirachta indica"),("Insulin ID?",["P01308","P68871","Q9","P04637"],"P01308"),("Artemisinin?",["Malaria","Cholera","Typhoid","Diabetes"],"Malaria")]
QUIZ3=[("Quercetin formula?",["C15H10O7","C21H20O6","C6H12O6","H2O"],"C15H10O7"),("Zobo?",["Hibiscus sabdariffa","Moringa","Neem","Turmeric"],"Hibiscus sabdariffa"),("DNA G?",["C","A","T","G"],"C"),("Vibrio?",["Cholera","Malaria","Typhoid","Lassa"],"Cholera"),("MW limit?",["500","100","1000","50"],"500")]
QUIZ4=[("AS+AS?",["AA","SS sickle cell","None","AB"],"SS sickle cell"),("TB weeks?",["2 weeks","2 days","6 months","1 year"],"2 weeks"),("HIV attack?",["Bone","Hair","Body defence / immune system","Teeth"],"Body defence / immune system"),("Ulcer?",["Plasmodium","H. pylori","Vibrio","Salmonella"],"H. pylori"),("Hypertension?",["Silent killer","Sugar","Cough","Rat"],"Silent killer")]
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
PLANTS=[["Vernonia amygdalina","Bitter leaf","Vernodalin"],["Azadirachta indica","Neem","Azadirachtin"],["Artemisia annua","Wormwood","Artemisinin"],["Curcuma longa","Turmeric","Curcumin"],["Moringa oleifera","Moringa","Quercetin"],["Zingiber officinale","Ginger","Gingerol"],["Allium sativum","Garlic","Allicin"],["Ocimum gratissimum","Scent leaf","Eugenol"],["Mangifera indica","Mango","Mangiferin"],["Psidium guajava","Guava","Quercetin"],["Carica papaya","Pawpaw","Carpaine"],["Anacardium occidentale","Cashew","Anacardic acid"],["Citrus sinensis","Orange","Hesperidin"],["Hibiscus sabdariffa","Zobo","Cyanidin"],["Parkia biglobosa","Locust bean","Catechin"],["Tamarindus indica","Tsamiya","Tartaric acid"],["Adansonia digitata","Baobab","Ascorbic acid"],["Khaya senegalensis","Mahogany","Limonin"],["Newbouldia laevis","Boundary tree","Lapachol"],["Gongronema latifolium","Utazi","Lupeol"]]
DISEASES={"Malaria":("malaria Nigeria","Artemisinin"),"Diabetes":("diabetes Nigeria","Metformin"),"Hypertension":("hypertension Nigeria","Amlodipine")}
menu=st.sidebar.selectbox("Menu",["Dashboard","About BIO","Share BIO","Feedback","Ask BIO","Quiz","Flashcards","BMI Calculator","BP Checker","Water Calculator","Compound","Compare","Disease","Protein","DNA","Papers","African Plants","Data","Library","Health"])
if menu=="Dashboard":
    a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("History",len(st.session_state.history)); c.metric("Version","3.6")
    st.success("BIO v3.6 Water Calculator don land. https://miracle-bio-app.streamlit.app/")
elif menu=="About BIO": st.success("Built in Nigeria, for the World. Ask, Quiz, BMI, BP, Water, ADMET")
elif menu=="Share BIO":
    msg="BIO v3.6 + Water Calculator\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Feedback":
    name=st.text_input("Name","My King"); rating=st.slider("Rate",1,5,5)
    if st.button("Submit Feedback"): st.success(f"Thank you {name} {rating}/5"); st.balloons()
elif menu=="Ask BIO":
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"]); q=st.text_input("Question","wetin be water")
    if st.button("Ask"):
        ans=ask_bio(q,lang)
        if ans: st.success(ans); show_papers(topic_of(q)+" Nigeria")
        else:
            try: show_compound(topic_of(q).title())
            except Exception: show_papers(topic_of(q))
elif menu=="Quiz":
    name=st.text_input("Name","My King"); level=st.selectbox("Level",["Level 1","Level 2","Level 3","Level 4"]); QUIZ={"Level 1":QUIZ1,"Level 2":QUIZ2,"Level 3":QUIZ3,"Level 4":QUIZ4}[level]
    with st.form("quiz"):
        picks=[st.radio(f"{i+1}. {q}",o,key=f"{level}{i}") for i,(q,o,a) in enumerate(QUIZ)]; done=st.form_submit_button("Submit Quiz")
    if done:
        score=sum(p==a for p,(q,o,a) in zip(picks,QUIZ)); st.success(f"{name} {score}/5 {level}")
        if score==5: st.balloons()
elif menu=="Flashcards":
    i=st.session_state.card%20; sci,common,comp=PLANTS[i]; st.subheader(common)
    if st.button("Show Answer"): st.success(sci+" | "+comp)
    if st.button("Next Card"): st.session_state.card+=1; st.rerun()
elif menu=="BMI Calculator":
    weight=st.number_input("Weight (kg)",30.0,200.0,70.0); height=st.number_input("Height (m)",1.0,2.5,1.75)
    if st.button("Calculate BMI"):
        bmi=weight/(height*height); cat="Normal" if 18.5<=bmi<25 else "Check range"
        st.success(f"BMI: {bmi:.1f} - {cat}")
elif menu=="BP Checker":
    st.header("BP Checker"); st.info("Example: 110 / 70 na normal. Normal na below 120 AND below 80.")
    sys=st.number_input("Systolic (top)",70,250,110); dia=st.number_input("Diastolic (bottom)",40,150,70)
    if st.button("Check BP"):
        if sys>=180 or dia>=120: cat="Crisis - Urgent"; pid="Go hospital now now."
        elif sys>=140 or dia>=90: cat="High Stage 2"; pid="See doctor quick."
        elif sys>=130 or dia>=80: cat="High Stage 1"; pid="BP don high small. Reduce salt."
        elif sys>=120: cat="Elevated"; pid="BP dey rise small."
        else: cat="Normal"; pid="BP balance well My King."
        st.success(f"BP: {sys}/{dia} - {cat}"); st.info(pid); st.warning("Education only.")
        st.download_button("Download BP Result",f"BP {sys}/{dia} {cat}","BIO_BP.txt")
elif menu=="Water Calculator":
    st.header("Water Calculator"); st.info("About 33ml water per kg body weight per day.")
    weight=st.number_input("Weight (kg)",30.0,200.0,70.0)
    hot=st.checkbox("Hot weather / exercise today?")
    if st.button("Calculate Water"):
        litres=weight*33/1000
        if hot: litres+=0.5
        sachets=litres/0.5; bottles=litres/0.75
        st.success(f"Water: {litres:.1f} litres per day")
        st.info(f"Na about {sachets:.1f} sachet water (50cl) or {bottles:.1f} bottles (75cl) My King. Drink small small, no force am one time.")
        st.warning("Education only. Kidney/heart condition? Ask doctor first.")
        st.session_state.history.append(f"Water {litres:.1f}L")
        st.download_button("Download Water Result",f"BIO Water\n{weight}kg = {litres:.1f} litres/day\n{sachets:.1f} sachets","BIO_Water.txt")
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Compare":
    a=st.text_input("A","Quercetin"); b=st.text_input("B","Curcumin")
    if st.button("Compare"):
        rows=[{"Name":n,"ADMET":admet(pubchem(n)[0])} for n in [a,b]]; df=pd.DataFrame(rows); st.dataframe(df); st.bar_chart(df.set_index("Name")["ADMET"])
elif menu=="Disease":
    d=st.selectbox("Disease",list(DISEASES)); st.info(DISEASES[d][1])
    if st.button("Papers"): show_papers(DISEASES[d][0])
elif menu=="Protein":
    q=st.text_input("Protein","Insulin human")
    if st.button("Search"):
        url=f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}&size=5&format=json&fields=accession,sequence"
        for r in get_json(url)["results"]: st.subheader(r["primaryAccession"]); st.code(r.get("sequence",{}).get("value",""))
elif menu=="DNA":
    dna=re.sub(r"[^ATGCatgc]","",st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")).upper()
    if st.button("Analyze"): st.code("".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3)))
elif menu=="Papers":
    q=st.text_input("Topic","water intake Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": st.dataframe(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Data":
    f=st.file_uploader("CSV",type=["csv","xlsx"])
    if f: st.dataframe(pd.read_csv(f) if f.name.endswith("csv") else pd.read_excel(f))
elif menu=="Library": st.dataframe(pd.DataFrame(st.session_state.lib)) if st.session_state.lib else st.info("Empty")
else: st.write("BP below 120/80, BMI 18.5-24.9, Water 33ml/kg")
