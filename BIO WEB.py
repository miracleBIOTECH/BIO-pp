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
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/3.5"})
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
    st.download_button("Download Report",f"BIO Report\n{name}\nCID {cid}\nADMET {score}/100\n{p}",f"BIO_{name}.txt")
    st.session_state.lib.append({"name":name,"cid":cid,"formula":p.get("MolecularFormula"),"mw":p["MolecularWeight"],"admet":score})
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    st.session_state.history.append("Papers: "+q); res=papers(q)
    if not res: st.warning("No paper found: "+q); return 0
    for r in res:
        st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
        if r.get("doi"): st.write("https://doi.org/"+r["doi"])
    return len(res)
ANS={
"malaria":{"Pidgin":"Malaria na zazzabin cizon sauro. Plasmodium. Test before treatment.","Hausa":"Malaria zazzabin cizon sauro ce.","English":"Malaria is Plasmodium.","Yoruba":"Malaria iba efon.","Igbo":"Malaria iba anwuta."},
"cholera":{"Pidgin":"Cholera Vibrio cholerae. ORS.","Hausa":"Cholera amai da gudawa.","English":"Cholera Vibrio.","Yoruba":"Cholera igbe gbuuru.","Igbo":"Cholera afo osisa."},
"typhoid":{"Pidgin":"Typhoid Salmonella typhi.","Hausa":"Typhoid Salmonella.","English":"Typhoid Salmonella.","Yoruba":"Typhoid Salmonella.","Igbo":"Typhoid Salmonella."},
"hepatitis":{"Pidgin":"Hepatitis liver inflammation.","Hausa":"Hepatitis hanta.","English":"Hepatitis liver.","Yoruba":"Hepatitis edo.","Igbo":"Hepatitis imeju."},
"dna":{"Pidgin":"DNA instruction book A-T G-C.","Hausa":"DNA littafi.","English":"DNA instruction book.","Yoruba":"DNA iwe ilana.","Igbo":"DNA akwukwo."},
"diabetes":{"Pidgin":"Diabetes sugar disease.","Hausa":"Diabetes suga.","English":"Diabetes sugar.","Yoruba":"Diabetes suga.","Igbo":"Diabetes shuga."},
"lassa":{"Pidgin":"Lassa from rat.","Hausa":"Lassa bera.","English":"Lassa rats.","Yoruba":"Lassa eku.","Igbo":"Lassa oke."},
"cancer":{"Pidgin":"Cancer uncontrolled growth.","Hausa":"Cancer girma.","English":"Cancer growth.","Yoruba":"Cancer dagba.","Igbo":"Cancer eto."},
"hiv":{"Pidgin":"HIV attack body defence. Test dey.","Hausa":"HIV garkuwa.","English":"HIV immune system.","Yoruba":"HIV agbara ara.","Igbo":"HIV nchekwa."},
"tuberculosis":{"Pidgin":"TB cough 2 weeks test.","Hausa":"TB tari makonni 2.","English":"TB cough 2 weeks.","Yoruba":"TB iko ose 2.","Igbo":"TB ukwara izu 2."},
"asthma":{"Pidgin":"Asthma breathing wahala.","Hausa":"Asthma numfashi.","English":"Asthma breathing.","Yoruba":"Asthma mimi.","Igbo":"Asthma iku ume."},
"ulcer":{"Pidgin":"Ulcer H. pylori doctor.","Hausa":"Ulcer H. pylori.","English":"Ulcer H. pylori.","Yoruba":"Ulcer H. pylori.","Igbo":"Ulcer H. pylori."},
"genotype":{"Pidgin":"Genotype AA AS SS. AS+AS fit born SS.","Hausa":"Genotype AA AS SS.","English":"Genotype AA AS SS.","Yoruba":"Genotype AA AS SS.","Igbo":"Genotype AA AS SS."},
"sickle":{"Pidgin":"Sickle cell SS.","Hausa":"Sickle SS.","English":"Sickle SS.","Yoruba":"Sickle SS.","Igbo":"Sickle SS."},
"hypertension":{"Pidgin":"Hypertension high BP silent killer. Try BP Checker for menu.","Hausa":"Hypertension hawan jini.","English":"Hypertension high BP.","Yoruba":"Hypertension eje riru.","Igbo":"Hypertension obara mgbali."},
"bmi":{"Pidgin":"BMI normal 18.5-24.9. BMI Calculator dey menu.","Hausa":"BMI normal 18.5-24.9.","English":"BMI normal 18.5-24.9.","Yoruba":"BMI normal 18.5-24.9.","Igbo":"BMI normal 18.5-24.9."}}
def ask_bio(q,lang):
    q=q.lower()
    if q.strip().endswith(" tb") or " tb " in q: return ANS["tuberculosis"][lang]
    if "blood pressure" in q or q.strip()=="bp" or " bp" in q: return ANS["hypertension"][lang]
    for k in ANS:
        if k in q: return ANS[k][lang]
    if "insulin" in q: return "Insulin P01308 length 110."
    if "quercetin" in q: return "Quercetin Moringa C15H10O7."
    if "moringa" in q: return "Moringa oleifera zogale."
    if "admet" in q: return "ADMET Absorption Distribution Metabolism Excretion Toxicity."
    return None
def topic_of(q): return re.sub(r"wetin be|wetin|what is|menene|kini|gini bu|\?","",q.lower()).strip()
QUIZ1=[("Wetin cause malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A pair?",["G","C","T","A"],"T"),("Quercetin dey?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera danger?",["Dehydration","Hair","Blind","Cough"],"Dehydration"),("Insulin control?",["Blood sugar","BP","Temp","Breath"],"Blood sugar")]
QUIZ2=[("ADMET A?",["Absorption","Antibody","Atom","Amino"],"Absorption"),("Curcumin?",["Turmeric","Garlic","Neem","Zobo"],"Turmeric"),("Dogonyaro?",["Azadirachta indica","Moringa oleifera","Curcuma longa","Allium sativum"],"Azadirachta indica"),("Insulin ID?",["P01308","P68871","Q9","P04637"],"P01308"),("Artemisinin treat?",["Malaria","Cholera","Typhoid","Diabetes"],"Malaria")]
QUIZ3=[("Quercetin formula?",["C15H10O7","C21H20O6","C6H12O6","H2O"],"C15H10O7"),("Zobo?",["Hibiscus sabdariffa","Moringa","Neem","Turmeric"],"Hibiscus sabdariffa"),("DNA G pair?",["C","A","T","G"],"C"),("Vibrio cause?",["Cholera","Malaria","Typhoid","Lassa"],"Cholera"),("Lipinski MW?",["500","100","1000","50"],"500")]
QUIZ4=[("AS+AS fit born?",["AA only","SS sickle cell","No pikin","AB"],"SS sickle cell"),("TB cough weeks?",["2 weeks","2 days","6 months","1 year"],"2 weeks"),("HIV attack?",["Bone","Hair","Body defence / immune system","Teeth"],"Body defence / immune system"),("Ulcer bacteria?",["Plasmodium","H. pylori","Vibrio","Salmonella"],"H. pylori"),("Hypertension call?",["Silent killer","Sugar","Cough","Rat fever"],"Silent killer")]
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
PLANTS=[["Vernonia amygdalina","Bitter leaf","Vernodalin"],["Azadirachta indica","Neem / Dogonyaro","Azadirachtin"],["Artemisia annua","Sweet wormwood","Artemisinin"],["Curcuma longa","Turmeric","Curcumin"],["Moringa oleifera","Moringa / Zogale","Quercetin"],["Zingiber officinale","Ginger","Gingerol"],["Allium sativum","Garlic","Allicin"],["Ocimum gratissimum","Scent leaf","Eugenol"],["Mangifera indica","Mango","Mangiferin"],["Psidium guajava","Guava","Quercetin"],["Carica papaya","Pawpaw","Carpaine"],["Anacardium occidentale","Cashew","Anacardic acid"],["Citrus sinensis","Orange","Hesperidin"],["Hibiscus sabdariffa","Zobo","Cyanidin"],["Parkia biglobosa","Locust bean","Catechin"],["Tamarindus indica","Tsamiya","Tartaric acid"],["Adansonia digitata","Baobab","Ascorbic acid"],["Khaya senegalensis","Mahogany","Limonin"],["Newbouldia laevis","Boundary tree","Lapachol"],["Gongronema latifolium","Utazi","Lupeol"]]
WORDS=[["Malaria","Zazzabin cizon sauro","Iba","Iba"],["Fever","Zazzabi","Iba","Ahu oku"],["Blood","Jini","Eje","Obara"],["Hospital","Asibiti","Ile iwosan","Ulo ogwu"],["Medicine","Magani","Oogun","Ogwu"]]
DISEASES={"Malaria":("malaria Nigeria","Artemisinin"),"Diabetes":("diabetes Nigeria","Metformin"),"Cancer":("cancer Nigeria","Curcumin"),"Hypertension":("hypertension Nigeria","Amlodipine"),"Sickle Cell":("sickle cell Nigeria","Hydroxyurea")}
menu=st.sidebar.selectbox("Menu",["Dashboard","About BIO","Share BIO","Feedback","Ask BIO","Quiz","Flashcards","BMI Calculator","BP Checker","Compound","Compare","Disease","Protein","DNA","Papers","African Plants","Languages","Data","Library","Health"])
if menu=="Dashboard":
    st.header("Welcome My King"); a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("History",len(st.session_state.history)); c.metric("Version","3.5")
    st.success("BIO v3.5 BP Checker don land. https://miracle-bio-app.streamlit.app/")
elif menu=="About BIO":
    st.header("About BIO"); st.success("Built in Nigeria, for the World."); st.write("Ask BIO, Quiz 1-4, BMI, BP, ADMET, Protein, DNA")
elif menu=="Share BIO":
    msg="BIO v3.5 Ask Pidgin/Hausa/Yoruba/Igbo + Quiz + BMI + BP\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Feedback":
    name=st.text_input("Name","My King"); rating=st.slider("Rate",1,5,5); best=st.selectbox("Best",["Ask BIO","Quiz","BMI Calculator","BP Checker","Flashcards","Compound"]); comment=st.text_area("Comment","BIO dey sweet!")
    if st.button("Submit Feedback"): st.session_state.feedback.append({"name":name,"rating":rating,"best":best,"comment":comment}); st.success("Thank you!"); st.balloons()
    if st.session_state.feedback: st.dataframe(pd.DataFrame(st.session_state.feedback))
elif menu=="Ask BIO":
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"]); q=st.text_input("Question","wetin be BP")
    if st.button("Ask"):
        ans=ask_bio(q,lang); topic=topic_of(q)
        if ans: st.success(ans); show_papers("hypertension Nigeria" if "bp" in q.lower() else topic+" Nigeria")
        else:
            try: show_compound(topic.title())
            except Exception: show_papers(topic)
elif menu=="Quiz":
    name=st.text_input("Name","My King"); level=st.selectbox("Level",["Level 1","Level 2","Level 3","Level 4"]); QUIZ={"Level 1":QUIZ1,"Level 2":QUIZ2,"Level 3":QUIZ3,"Level 4":QUIZ4}[level]
    with st.form("quiz"):
        picks=[st.radio(f"{i+1}. {q}",o,key=f"{level}{i}") for i,(q,o,a) in enumerate(QUIZ)]; done=st.form_submit_button("Submit Quiz")
    if done:
        score=sum(p==a for p,(q,o,a) in zip(picks,QUIZ)); st.success(f"{name} {score}/5 = {score*2}/10 {level}")
        if score==5: st.balloons()
        st.download_button("Certificate",f"{name} {score}/5 BIO {level}","BIO_Certificate.txt")
elif menu=="Flashcards":
    i=st.session_state.card%20; sci,common,comp=PLANTS[i]; st.info(f"Card {i+1}/20"); st.subheader(common)
    if st.button("Show Answer"): st.session_state.show=True
    if st.session_state.show: st.success(sci+" | "+comp)
    if st.button("Next Card"): st.session_state.card+=1; st.session_state.show=False; st.rerun()
    if st.button("Shuffle"): st.session_state.card=random.randint(0,19); st.session_state.show=False; st.rerun()
elif menu=="BMI Calculator":
    st.header("BMI Calculator"); weight=st.number_input("Weight (kg)",30.0,200.0,70.0); height=st.number_input("Height (m)",1.0,2.5,1.75)
    if st.button("Calculate BMI"):
        bmi=weight/(height*height); cat="Underweight" if bmi<18.5 else "Normal" if bmi<25 else "Overweight" if bmi<30 else "Obesity"
        st.success(f"BMI: {bmi:.1f} - {cat}"); st.warning("Education only, no be diagnosis.")
        st.download_button("Download BMI Result",f"BMI {bmi:.1f} {cat}","BIO_BMI.txt")
elif menu=="BP Checker":
    st.header("BP Checker - Blood Pressure")
    st.info("Example: 120 / 80 na normal. Rest 5 minutes before you check BP.")
    sys=st.number_input("Systolic (top number)",70,250,120)
    dia=st.number_input("Diastolic (bottom number)",40,150,80)
    if st.button("Check BP"):
        if sys>=180 or dia>=120: cat="Crisis - Urgent"; pid="BP too high My King. Go hospital now now, no wait."
        elif sys>=140 or dia>=90: cat="High Stage 2"; pid="BP high well well. See doctor quick, reduce salt."
        elif sys>=130 or dia>=80: cat="High Stage 1"; pid="BP don high small. See health worker, waka more, reduce salt."
        elif sys>=120: cat="Elevated"; pid="BP dey rise small. Healthy chop, exercise, check again."
        else: cat="Normal"; pid="BP balance well My King. Continue healthy life."
        st.success(f"BP: {sys}/{dia} - {cat}"); st.info(pid); st.warning("Education only, no be diagnosis. One reading no confirm hypertension.")
        st.session_state.history.append(f"BP {sys}/{dia} {cat}")
        st.download_button("Download BP Result",f"BIO BP\n{sys}/{dia} {cat}\n{pid}","BIO_BP.txt")
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Compare":
    a=st.text_input("A","Quercetin"); b=st.text_input("B","Curcumin")
    if st.button("Compare"):
        rows=[]
        for n in [a,b]:
            p,cid=pubchem(n); rows.append({"Name":n,"MW":float(p["MolecularWeight"]),"ADMET":admet(p)})
        df=pd.DataFrame(rows); st.dataframe(df); st.bar_chart(df.set_index("Name")["ADMET"])
elif menu=="Disease":
    d=st.selectbox("Disease",list(DISEASES)); st.info(DISEASES[d][1])
    if st.button("Papers"): show_papers(DISEASES[d][0])
elif menu=="Protein":
    q=st.text_input("Protein","Insulin human")
    if st.button("Search"):
        url=f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}&size=5&format=json&fields=accession,id,organism_name,length,sequence"
        for r in get_json(url)["results"]: st.subheader(r["primaryAccession"]); st.code(r.get("sequence",{}).get("value",""))
elif menu=="DNA":
    raw=st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"); dna=re.sub(r"[^ATGCatgc]","",raw).upper()
    if st.button("Analyze"): st.write(len(dna)); st.code("".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3)))
elif menu=="Papers":
    q=st.text_input("Topic","hypertension Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants":
    df=pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]); st.dataframe(df)
elif menu=="Languages":
    st.dataframe(pd.DataFrame(WORDS,columns=["English","Hausa","Yoruba","Igbo"]))
elif menu=="Data":
    f=st.file_uploader("CSV",type=["csv","xlsx"])
    if f: df=pd.read_csv(f) if f.name.endswith("csv") else pd.read_excel(f); st.dataframe(df)
elif menu=="Library":
    st.dataframe(pd.DataFrame(st.session_state.lib)) if st.session_state.lib else st.info("Empty")
else:
    st.warning("No diagnosis."); st.write("BP normal <120/80, BMI 18.5-24.9, Genotype AA AS SS")
