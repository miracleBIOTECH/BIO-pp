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
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/3.3"})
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
"malaria":{"Pidgin":"Malaria na zazzabin cizon sauro. Plasmodium, mosquito carry am. Test before treatment.","Hausa":"Malaria ita ce zazzabin cizon sauro. Plasmodium ce.","English":"Malaria is caused by Plasmodium, transmitted by mosquitoes.","Yoruba":"Malaria je iba ti efon n tan ka, Plasmodium.","Igbo":"Malaria bu iba nke anwuta na-ebu, Plasmodium."},
"cholera":{"Pidgin":"Cholera na amai da gudawa, Vibrio cholerae. Drink ORS, go hospital.","Hausa":"Cholera amai da gudawa ce, Vibrio cholerae. A sha ORS.","English":"Cholera is severe diarrhoea, Vibrio cholerae. Take ORS.","Yoruba":"Cholera je igbe gbuuru, Vibrio cholerae. Mu ORS.","Igbo":"Cholera bu afo osisa, Vibrio cholerae. Nuo ORS."},
"typhoid":{"Pidgin":"Typhoid from Salmonella typhi. Test for hospital.","Hausa":"Typhoid daga Salmonella typhi ne.","English":"Typhoid is caused by Salmonella typhi.","Yoruba":"Typhoid lati Salmonella typhi.","Igbo":"Typhoid sitere na Salmonella typhi."},
"hepatitis":{"Pidgin":"Hepatitis na liver inflammation. Vaccine dey for B.","Hausa":"Hepatitis kumburin hanta ne.","English":"Hepatitis is liver inflammation.","Yoruba":"Hepatitis je wiwu edo.","Igbo":"Hepatitis bu mbufut imeju."},
"dna":{"Pidgin":"DNA na instruction book. A-T, G-C.","Hausa":"DNA littafin umarni ne. A-T, G-C.","English":"DNA is the instruction book. A-T, G-C.","Yoruba":"DNA je iwe ilana ara. A-T, G-C.","Igbo":"DNA bu akwukwo ntuziaka. A-T, G-C."},
"diabetes":{"Pidgin":"Diabetes na sugar disease.","Hausa":"Diabetes cutar suga ce.","English":"Diabetes is a sugar disease.","Yoruba":"Diabetes je arun suga.","Igbo":"Diabetes bu oria shuga."},
"lassa":{"Pidgin":"Lassa fever from rat.","Hausa":"Zazzabin Lassa daga bera ne.","English":"Lassa fever comes from rats.","Yoruba":"Iba Lassa lati eku ni.","Igbo":"Ahu oku Lassa sitere na oke."},
"cancer":{"Pidgin":"Cancer na cell wey grow without control.","Hausa":"Cancer kwayar halitta ce da ke girma ba tare da iko ba.","English":"Cancer is cells growing without control.","Yoruba":"Cancer je selu ti o n dagba lai si ijanu.","Igbo":"Cancer bu mkpurundu na-eto na-enweghi njikwa."},
"hiv":{"Pidgin":"HIV na virus wey attack body defence. Test dey, treatment dey control am.","Hausa":"HIV kwayar cuta ce da ke kai hari ga garkuwar jiki. Gwaji da magani akwai.","English":"HIV attacks the immune system. Testing and treatment control it.","Yoruba":"HIV je kokoro ti o n ba agbara ara je. Ayewo ati oogun wa.","Igbo":"HIV bu nje na-awakpo nchekwa ahu. Nnwale na ogwu di."},
"tuberculosis":{"Pidgin":"TB na cough disease, Mycobacterium tuberculosis. Cough pass 2 weeks, go test.","Hausa":"TB cutar tari ce, Mycobacterium tuberculosis. Tari sama da makonni 2, a je gwaji.","English":"TB is Mycobacterium tuberculosis. Cough over 2 weeks, get tested.","Yoruba":"TB je arun iko, Mycobacterium tuberculosis. Iko ju ose 2 lo, lo se ayewo.","Igbo":"TB bu oria ukwara, Mycobacterium tuberculosis. Ukwara kariri izu 2, ga nwale."},
"asthma":{"Pidgin":"Asthma na breathing wahala. Inhaler dey help, avoid smoke.","Hausa":"Asthma wahalar numfashi ce. Inhaler na taimakawa.","English":"Asthma narrows airways. Inhalers help.","Yoruba":"Asthma je isoro mimi. Inhaler n ran lowo.","Igbo":"Asthma bu nsogbu iku ume. Inhaler na-enyere aka."},
"ulcer":{"Pidgin":"Ulcer na sore for belle, often H. pylori. See doctor.","Hausa":"Ulcer rauni ne a ciki, H. pylori. A ga likita.","English":"Ulcer is a stomach sore, often H. pylori. See a doctor.","Yoruba":"Ulcer je egbo inu, H. pylori. Ri dokita.","Igbo":"Ulcer bu onya n'afo, H. pylori. Hu dokita."},
"genotype":{"Pidgin":"Genotype na AA, AS, SS. AS + AS fit born SS. Test before marriage.","Hausa":"Genotype AA, AS, SS ne. AS + AS na iya haifar SS.","English":"Genotype is AA, AS, SS. AS + AS can have SS child.","Yoruba":"Genotype je AA, AS, SS. AS + AS le bi omo SS.","Igbo":"Genotype bu AA, AS, SS. AS + AS nwere ike imu nwa SS."},
"sickle":{"Pidgin":"Sickle cell na SS, pain crisis dey. See specialist.","Hausa":"Sickle cell SS ne. A ga kwararre.","English":"Sickle cell is SS, pain crises. See specialist.","Yoruba":"Sickle cell je SS. Ri dokita pataki.","Igbo":"Sickle cell bu SS. Hu dokita puru iche."},
"hypertension":{"Pidgin":"Hypertension na high BP, silent killer. Check BP, reduce salt.","Hausa":"Hypertension hawan jini ne. A duba BP.","English":"Hypertension is high BP, silent killer. Check BP.","Yoruba":"Hypertension je eje riru. Se ayewo BP.","Igbo":"Hypertension bu obara mgbali elu. Lelee BP."}}
def ask_bio(q,lang):
    q=q.lower()
    if q.strip().endswith(" tb") or " tb " in q or q.strip()=="tb": return ANS["tuberculosis"][lang]
    if "blood pressure" in q or "high bp" in q: return ANS["hypertension"][lang]
    for k in ANS:
        if k in q: return ANS[k][lang]
    if "insulin" in q: return "Insulin control sugar. UniProt P01308, length 110."
    if "quercetin" in q: return "Quercetin for Moringa. C15H10O7, ADMET 100."
    if "curcumin" in q: return "Curcumin na turmeric compound. C21H20O6."
    if "moringa" in q: return "Moringa oleifera, zogale. Quercetin."
    if "neem" in q or "dogonyaro" in q: return "Neem na dogonyaro, Azadirachta indica. Azadirachtin."
    if "admet" in q: return "ADMET: Absorption, Distribution, Metabolism, Excretion, Toxicity."
    return None
def topic_of(q): return re.sub(r"watin be|wetin be|watin|wetin|explain|what is|tell me about|menene|kini|gini bu|\?","",q.lower()).strip()
QUIZ1=[("Wetin cause malaria?",["Bacteria","Plasmodium parasite","Virus","Fungus"],"Plasmodium parasite"),("DNA A dey pair with?",["G","C","T","A"],"T"),("Quercetin dey inside?",["Moringa","Rice","Yam","Maize"],"Moringa"),("Cholera danger pass?",["Dehydration","Hair loss","Blindness","Cough"],"Dehydration"),("Insulin dey control?",["Blood sugar","Blood pressure","Temperature","Breathing"],"Blood sugar")]
QUIZ2=[("ADMET A stand for?",["Absorption","Antibody","Atom","Amino acid"],"Absorption"),("Curcumin dey inside?",["Turmeric","Garlic","Neem","Zobo"],"Turmeric"),("Dogonyaro scientific name?",["Azadirachta indica","Moringa oleifera","Curcuma longa","Allium sativum"],"Azadirachta indica"),("Human insulin UniProt ID?",["P01308","P68871","Q9Y6K9","P04637"],"P01308"),("Artemisinin dey treat?",["Malaria","Cholera","Typhoid","Diabetes"],"Malaria")]
QUIZ3=[("Quercetin formula?",["C15H10O7","C21H20O6","C6H12O6","H2O"],"C15H10O7"),("Zobo scientific name?",["Hibiscus sabdariffa","Moringa oleifera","Azadirachta indica","Curcuma longa"],"Hibiscus sabdariffa"),("DNA G dey pair with?",["C","A","T","G"],"C"),("Vibrio cholerae dey cause?",["Cholera","Malaria","Typhoid","Lassa"],"Cholera"),("Lipinski MW limit?",["500","100","1000","50"],"500")]
QUIZ4=[("AS + AS fit born which genotype?",["AA only","SS sickle cell","No pikin","AB"],"SS sickle cell"),("Cough pass how many weeks make you test for TB?",["2 weeks","2 days","6 months","1 year"],"2 weeks"),("HIV dey attack wetin?",["Bone","Hair","Body defence / immune system","Teeth"],"Body defence / immune system"),("Ulcer often from which bacteria?",["Plasmodium","H. pylori","Vibrio cholerae","Salmonella typhi"],"H. pylori"),("Hypertension dem dey call am?",["Silent killer","Sugar disease","Cough disease","Rat fever"],"Silent killer")]
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
PLANTS=[["Vernonia amygdalina","Bitter leaf","Vernodalin"],["Azadirachta indica","Neem / Dogonyaro","Azadirachtin"],["Artemisia annua","Sweet wormwood","Artemisinin"],["Curcuma longa","Turmeric","Curcumin"],["Moringa oleifera","Moringa / Zogale","Quercetin"],["Zingiber officinale","Ginger","Gingerol"],["Allium sativum","Garlic","Allicin"],["Ocimum gratissimum","Scent leaf","Eugenol"],["Mangifera indica","Mango","Mangiferin"],["Psidium guajava","Guava","Quercetin"],["Carica papaya","Pawpaw","Carpaine"],["Anacardium occidentale","Cashew","Anacardic acid"],["Citrus sinensis","Orange","Hesperidin"],["Hibiscus sabdariffa","Zobo","Cyanidin"],["Parkia biglobosa","Locust bean","Catechin"],["Tamarindus indica","Tsamiya","Tartaric acid"],["Adansonia digitata","Baobab","Ascorbic acid"],["Khaya senegalensis","Mahogany","Limonin"],["Newbouldia laevis","Boundary tree","Lapachol"],["Gongronema latifolium","Utazi","Lupeol"]]
WORDS=[["Malaria","Zazzabin cizon sauro","Iba","Iba"],["Fever","Zazzabi","Iba","Ahu oku"],["Blood","Jini","Eje","Obara"],["Hospital","Asibiti","Ile iwosan","Ulo ogwu"],["Medicine","Magani","Oogun","Ogwu"],["Pain","Ciwo","Irora","Mgbu"],["Water","Ruwa","Omi","Mmiri"],["Doctor","Likita","Dokita","Dokita"],["Headache","Ciwon kai","Efori","Isi owuwa"],["Pregnancy","Ciki","Oyun","Ime"]]
DISEASES={"Malaria":("malaria Nigeria Plasmodium","Artemisinin"),"Diabetes":("diabetes Nigeria","Metformin"),"Cancer":("cancer Nigeria natural compound","Curcumin"),"Lassa Fever":("Lassa fever Nigeria","Ribavirin"),"Hypertension":("hypertension Nigeria","Amlodipine"),"Sickle Cell":("sickle cell Nigeria","Hydroxyurea"),"Cholera":("cholera Nigeria","ORS")}
menu=st.sidebar.selectbox("Menu",["Dashboard","About BIO","Share BIO","Feedback","Ask BIO","Quiz","Flashcards","Compound","Compare","Disease","Protein","DNA","Papers","African Plants","Languages","Data","Library","Health"])
if menu=="Dashboard":
    st.header("Welcome My King")
    a,b,c=st.columns(3); a.metric("Saved",len(st.session_state.lib)); b.metric("History",len(st.session_state.history)); c.metric("Version","3.3")
    st.success("BIO v3.3 Quiz Level 4 don land. https://miracle-bio-app.streamlit.app/")
    for h in st.session_state.history[-5:]: st.write("- "+h)
elif menu=="About BIO":
    st.header("About BIO"); st.success("BIO - Bio Intelligent Oracle. Built in Nigeria, for the World.")
    for x in ["Ask BIO: 5 languages, HIV/TB/genotype + more","Quiz Level 1-4 + Certificate","Flashcards, Compound ADMET, Compare","Protein, DNA, Papers, Disease, Data"]:
        st.write("- "+x)
    st.warning("No diagnosis, no prescription.")
elif menu=="Share BIO":
    st.header("Share BIO v3.3"); link="https://miracle-bio-app.streamlit.app/"
    msg=f"BIO - Bio Intelligent Oracle v3.3\nAsk Pidgin/Hausa/Yoruba/Igbo + Quiz Level 1-4\nBuilt in Nigeria, for the World.\nTry am: {link}"
    st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Feedback":
    st.header("Feedback"); name=st.text_input("Your name","My King"); rating=st.slider("Rate BIO",1,5,5)
    best=st.selectbox("Best feature",["Ask BIO","Quiz","Flashcards","Compound","Compare","Protein","DNA","Papers"])
    comment=st.text_area("Your comment","BIO dey sweet!")
    if st.button("Submit Feedback"):
        st.session_state.feedback.append({"name":name,"rating":rating,"best":best,"comment":comment}); st.success(f"Thank you {name}! {rating}/5"); st.balloons()
    if st.session_state.feedback: st.dataframe(pd.DataFrame(st.session_state.feedback))
elif menu=="Ask BIO":
    st.header("Ask BIO - Smart"); lang=st.selectbox("Language",["Pidgin","Hausa","English","Yoruba","Igbo"])
    q=st.text_input("Your question","wetin be genotype")
    if st.button("Ask"):
        st.session_state.history.append(f"Ask ({lang}): "+q); ans=ask_bio(q,lang); topic=topic_of(q)
        if ans:
            st.success(ans)
            if show_papers(topic+" Nigeria")==0: show_papers(topic)
        else:
            try: show_compound(topic.title())
            except Exception:
                if show_papers(topic+" Nigeria")==0: show_papers(topic)
elif menu=="Quiz":
    st.header("BIO Quiz"); name=st.text_input("Your name","My King"); level=st.selectbox("Level",["Level 1","Level 2","Level 3","Level 4"])
    QUIZ={"Level 1":QUIZ1,"Level 2":QUIZ2,"Level 3":QUIZ3,"Level 4":QUIZ4}[level]
    with st.form("quiz"):
        picks=[st.radio(f"{i+1}. {q}",opts,key=f"{level}{i}") for i,(q,opts,ans) in enumerate(QUIZ)]
        done=st.form_submit_button("Submit Quiz")
    if done:
        score=sum(1 for pick,(q,opts,ans) in zip(picks,QUIZ) if pick==ans)
        st.success(f"{name} Score: {score}/5 = {score*2}/10 ({level})")
        for pick,(q,opts,ans) in zip(picks,QUIZ): st.write(("Correct: " if pick==ans else "Wrong: ")+q+" Answer: "+ans)
        if score==5: st.balloons()
        cert=f"BIO QUIZ CERTIFICATE\n\n{name} scored {score}/5 = {score*2}/10 in BIO {level}\nBio Intelligent Oracle"
        st.code(cert); st.download_button("Download Certificate",cert,"BIO_Certificate.txt")
elif menu=="Flashcards":
    st.header("Flashcards"); i=st.session_state.card % len(PLANTS); sci,common,comp=PLANTS[i]
    st.info(f"Card {i+1}/20"); st.subheader(common)
    if st.button("Show Answer"): st.session_state.show=True
    if st.session_state.show: st.success(f"{common} = {sci}"); st.write("Compound:",comp)
    a,b=st.columns(2)
    with a:
        if st.button("Next Card"): st.session_state.card+=1; st.session_state.show=False; st.rerun()
    with b:
        if st.button("Shuffle"): st.session_state.card=random.randint(0,19); st.session_state.show=False; st.rerun()
elif menu=="Compound":
    st.header("Compound Search"); name=st.text_input("Compound name","Quercetin")
    if st.button("Search"):
        try: show_compound(name)
        except Exception as e: st.error(str(e))
elif menu=="Compare":
    st.header("Compare"); a=st.text_input("Compound A","Quercetin"); b=st.text_input("Compound B","Curcumin")
    if st.button("Compare"):
        rows=[]
        for n in [a,b]:
            p,cid=pubchem(n); rows.append({"Name":n,"CID":cid,"Formula":p.get("MolecularFormula"),"MW":float(p["MolecularWeight"]),"ADMET":admet(p)})
        df=pd.DataFrame(rows); st.dataframe(df); st.bar_chart(df.set_index("Name")["ADMET"])
elif menu=="Disease":
    st.header("Disease Research"); d=st.selectbox("Disease",list(DISEASES.keys())); q,drug=DISEASES[d]; st.info(drug)
    if st.button("Search Papers"): show_papers(q)
elif menu=="Protein":
    st.header("Protein Search"); q=st.text_input("Protein","Insulin human")
    if st.button("Search"):
        url=f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}&size=5&format=json&fields=accession,id,organism_name,length,sequence"
        for r in get_json(url)["results"]:
            acc=r["primaryAccession"]; st.subheader(acc); st.write(r.get("organism",{}).get("scientificName"),r.get("sequence",{}).get("length")); st.code(r.get("sequence",{}).get("value",""))
elif menu=="DNA":
    st.header("DNA Analysis"); raw=st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG"); dna=re.sub(r"[^ATGCatgc]","",raw).upper()
    if st.button("Analyze") and dna:
        st.write("Length:",len(dna),"GC:",round((dna.count("G")+dna.count("C"))/len(dna)*100,2))
        st.code(dna.replace("T","U")); st.code("".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3)))
elif menu=="Papers":
    st.header("Papers"); q=st.text_input("Topic","malaria Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants":
    st.header("African Plants - 20"); df=pd.DataFrame(PLANTS,columns=["Plant","Common Name","Compound"]); st.dataframe(df)
    plant=st.selectbox("Plant",df["Plant"].tolist()); comp=df[df["Plant"]==plant]["Compound"].iloc[0]
    if st.button("Search Compound Live"):
        try: show_compound(comp)
        except Exception: st.error("No result "+comp)
elif menu=="Languages":
    st.dataframe(pd.DataFrame(WORDS,columns=["English","Hausa","Yoruba","Igbo"]))
elif menu=="Data":
    st.header("Data"); f=st.file_uploader("CSV/Excel",type=["csv","xlsx"])
    if f:
        df=pd.read_csv(f) if f.name.endswith("csv") else pd.read_excel(f); st.dataframe(df); st.write(df.describe(include="all"))
elif menu=="Library":
    if st.session_state.lib: st.dataframe(pd.DataFrame(st.session_state.lib))
    else: st.info("Empty")
else:
    st.header("Health Education"); st.warning("No diagnosis, no prescription.")
    t=st.selectbox("Topic",["Malaria","HIV","TB","Genotype","Hypertension"])
    st.write({"Malaria":"Test before treatment.","HIV":"Test, treatment dey.","TB":"Cough 2 weeks, test.","Genotype":"AA AS SS.","Hypertension":"Check BP."}[t])
