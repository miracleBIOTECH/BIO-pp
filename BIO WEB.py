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
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/3.4"})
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
"malaria":{"Pidgin":"Malaria na zazzabin cizon sauro. Plasmodium. Test before treatment.","Hausa":"Malaria zazzabin cizon sauro ce. Plasmodium.","English":"Malaria is Plasmodium, mosquito transmitted.","Yoruba":"Malaria je iba efon, Plasmodium.","Igbo":"Malaria bu iba anwuta, Plasmodium."},
"cholera":{"Pidgin":"Cholera na amai da gudawa, Vibrio cholerae. ORS.","Hausa":"Cholera amai da gudawa ce. ORS.","English":"Cholera is Vibrio cholerae. ORS.","Yoruba":"Cholera je igbe gbuuru. ORS.","Igbo":"Cholera bu afo osisa. ORS."},
"typhoid":{"Pidgin":"Typhoid from Salmonella typhi.","Hausa":"Typhoid Salmonella typhi ne.","English":"Typhoid is Salmonella typhi.","Yoruba":"Typhoid Salmonella typhi.","Igbo":"Typhoid Salmonella typhi."},
"hepatitis":{"Pidgin":"Hepatitis na liver inflammation.","Hausa":"Hepatitis kumburin hanta ne.","English":"Hepatitis is liver inflammation.","Yoruba":"Hepatitis wiwu edo.","Igbo":"Hepatitis mbufut imeju."},
"dna":{"Pidgin":"DNA na instruction book. A-T, G-C.","Hausa":"DNA littafin umarni ne.","English":"DNA is instruction book.","Yoruba":"DNA iwe ilana ara.","Igbo":"DNA akwukwo ntuziaka."},
"diabetes":{"Pidgin":"Diabetes na sugar disease.","Hausa":"Diabetes cutar suga ce.","English":"Diabetes is sugar disease.","Yoruba":"Diabetes arun suga.","Igbo":"Diabetes oria shuga."},
"lassa":{"Pidgin":"Lassa fever from rat.","Hausa":"Lassa daga bera ne.","English":"Lassa from rats.","Yoruba":"Lassa lati eku.","Igbo":"Lassa sitere oke."},
"cancer":{"Pidgin":"Cancer cell grow without control.","Hausa":"Cancer girma ba iko ba.","English":"Cancer uncontrolled growth.","Yoruba":"Cancer dagba lai ijanu.","Igbo":"Cancer na-eto enweghi njikwa."},
"hiv":{"Pidgin":"HIV attack body defence. Test and treatment dey.","Hausa":"HIV kai hari garkuwa. Gwaji akwai.","English":"HIV attacks immune system.","Yoruba":"HIV ba agbara ara je.","Igbo":"HIV awakpo nchekwa ahu."},
"tuberculosis":{"Pidgin":"TB Mycobacterium tuberculosis. Cough 2 weeks, test.","Hausa":"TB tari, makonni 2 gwaji.","English":"TB cough 2 weeks, test.","Yoruba":"TB iko ose 2, ayewo.","Igbo":"TB ukwara izu 2, nwale."},
"asthma":{"Pidgin":"Asthma breathing wahala. Inhaler help.","Hausa":"Asthma numfashi. Inhaler.","English":"Asthma breathing difficulty.","Yoruba":"Asthma isoro mimi.","Igbo":"Asthma nsogbu iku ume."},
"ulcer":{"Pidgin":"Ulcer sore belle, H. pylori. See doctor.","Hausa":"Ulcer H. pylori. Likita.","English":"Ulcer H. pylori. Doctor.","Yoruba":"Ulcer H. pylori. Dokita.","Igbo":"Ulcer H. pylori. Dokita."},
"genotype":{"Pidgin":"Genotype AA AS SS. AS+AS fit born SS.","Hausa":"Genotype AA AS SS.","English":"Genotype AA AS SS.","Yoruba":"Genotype AA AS SS.","Igbo":"Genotype AA AS SS."},
"sickle":{"Pidgin":"Sickle cell SS pain crisis.","Hausa":"Sickle cell SS.","English":"Sickle cell SS.","Yoruba":"Sickle cell SS.","Igbo":"Sickle cell SS."},
"hypertension":{"Pidgin":"Hypertension high BP silent killer.","Hausa":"Hypertension hawan jini.","English":"Hypertension high BP.","Yoruba":"Hypertension eje riru.","Igbo":"Hypertension obara mgbali."},
"bmi":{"Pidgin":"BMI na Body Mass Index. Weight divide height square. Normal na 18.5-24.9. Try BMI Calculator for menu.","Hausa":"BMI ma'aunin nauyi ne. Normal 18.5-24.9.","English":"BMI is Body Mass Index. Normal 18.5-24.9.","Yoruba":"BMI idiwon ara. Normal 18.5-24.9.","Igbo":"BMI ntu ahu. Normal 18.5-24.9."}}
def ask_bio(q,lang):
    q=q.lower()
    if q.strip().endswith(" tb") or " tb " in q: return ANS["tuberculosis"][lang]
    if "blood pressure" in q: return ANS["hypertension"][lang]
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
menu=st.sidebar.selectbox("Menu",["Dashboard","About BIO","Share BIO","Feedback","Ask BIO","Quiz","Flashcards","BMI Calculator","Compound","Compare","Disease","Protein","DNA","Papers","African Plants","Languages","Data","Library","Health"])
if menu=="Dashboard":
    st.header("Welcome My King"); a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("History",len(st.session_state.history)); c.metric("Version","3.4")
    st.success("BIO v3.4 BMI Calculator don land. https://miracle-bio-app.streamlit.app/")
elif menu=="About BIO":
    st.header("About BIO"); st.success("Built in Nigeria, for the World."); st.write("Ask BIO, Quiz 1-4, BMI, ADMET, Protein, DNA")
elif menu=="Share BIO":
    msg="BIO v3.4 Ask Pidgin/Hausa/Yoruba/Igbo + Quiz + BMI\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Feedback":
    name=st.text_input("Name","My King"); rating=st.slider("Rate",1,5,5); best=st.selectbox("Best",["Ask BIO","Quiz","BMI Calculator","Flashcards","Compound"]); comment=st.text_area("Comment","BIO dey sweet!")
    if st.button("Submit Feedback"): st.session_state.feedback.append({"name":name,"rating":rating,"best":best,"comment":comment}); st.success("Thank you!"); st.balloons()
    if st.session_state.feedback: st.dataframe(pd.DataFrame(st.session_state.feedback))
elif menu=="Ask BIO":
    lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"]); q=st.text_input("Question","wetin be BMI")
    if st.button("Ask"):
        ans=ask_bio(q,lang); topic=topic_of(q)
        if ans: st.success(ans); show_papers(topic+" Nigeria")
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
    st.header("BMI Calculator - Body Mass Index")
    st.info("Example: weight 70 kg, height 1.75 m")
    weight=st.number_input("Weight (kg)",30.0,200.0,70.0)
    height=st.number_input("Height (m)",1.0,2.5,1.75)
    if st.button("Calculate BMI"):
        bmi=weight/(height*height)
        if bmi<18.5: cat="Underweight"; pid="You light small. Chop balanced diet, see health worker if e worry you."
        elif bmi<25: cat="Normal"; pid="Your body balance well My King. Continue healthy chop and movement."
        elif bmi<30: cat="Overweight"; pid="Weight don pass small. Reduce sugar, waka more, check BP."
        else: cat="Obesity"; pid="Weight high. Abeg see doctor for proper advice, no shame."
        st.success(f"BMI: {bmi:.1f} - {cat}"); st.info(pid); st.warning("Education only, no be diagnosis.")
        st.session_state.history.append(f"BMI {bmi:.1f} {cat}")
        st.download_button("Download BMI Result",f"BIO BMI\nWeight {weight}kg Height {height}m\nBMI {bmi:.1f} {cat}\n{pid}","BIO_BMI.txt")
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
    q=st.text_input("Topic","malaria Nigeria")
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
    st.warning("No diagnosis."); st.write("Malaria test, HIV test, TB cough 2 weeks, Genotype AA AS SS, BMI normal 18.5-24.9")
