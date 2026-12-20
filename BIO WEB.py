import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v7.3", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["No take medicine anyhow, check dose.","DNA na instruction book.","Check BP weekly.","Eat beans for protein.","Plant when rain stable."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/7.3"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t): return re.sub(r"<[^>]+>","",html.unescape(t or "")).strip()
@st.cache_data(ttl=3600)
def pubchem(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,HBondDonorCount,HBondAcceptorCount,TPSA,SMILES,IUPACName"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    return p,cid
def show_compound(name):
    p,cid=pubchem(name); st.success(f"{name} CID {cid}"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    show_table(pd.DataFrame({"Item":list(p.keys()),"Value":[str(v) for v in p.values()]}))
@st.cache_data(ttl=3600)
def papers(q): return get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]
def show_papers(q):
    for r in papers(q): st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
@st.cache_data(ttl=3600)
def uniprot(name):
    fields="accession,id,protein_name,gene_names,organism_name,length,mass,cc_function,sequence"
    for query in [f"{name} AND organism_id:9606",name]:
        data=get_json(f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(query)}&format=json&size=1&fields={fields}")
        if data["results"]: return data["results"][0]
def show_protein(name):
    r=uniprot(name); acc=r["primaryAccession"]; seq=r["sequence"]["value"]; length=r["sequence"]["length"]
    pname=r["proteinDescription"]["recommendedName"]["fullName"]["value"]; gene=r.get("genes",[{}])[0].get("geneName",{}).get("value","Not listed")
    func=next((c["texts"][0]["value"] for c in r.get("comments",[]) if c.get("commentType")=="FUNCTION"),"Not listed")
    st.success(f"{pname} | {acc} | {length} aa | Gene {gene}")
    show_table(pd.DataFrame({"Item":["Protein","Accession","Gene","Organism","Length","Function"],"Value":[pname,acc,gene,r["organism"]["scientificName"],str(length),func]}))
    counts=Counter(seq); df=pd.DataFrame({"Amino Acid":list(counts.keys()),"Count":list(counts.values())})
    show_table(df.sort_values("Count",ascending=False)); st.bar_chart(df.set_index("Amino Acid")["Count"],sort=False); st.code(seq[:200])
    st.download_button("Download FASTA",f">{acc} {pname}\n{seq}\n",acc+".fasta")
def bp_level(s,d): return "RED" if s>=140 or d>=90 else "YELLOW" if s>=130 or d>=85 else "GREEN"
DRUGS={"Paracetamol":["Pain, fever","Adult 500mg to 1000mg every 6 hours, max 4000mg/day","Liver damage if overdose","No mix with alcohol, check other paracetamol drugs"],"Ibuprofen":["Pain, inflammation","200mg to 400mg every 6 to 8 hours with food","Stomach ulcer, kidney wahala","Avoid if ulcer, asthma, pregnancy late"],"Metformin":["Type 2 diabetes","500mg once or twice daily with food, doctor dose","Stomach upset, diarrhea","Check kidney, doctor follow up"],"Amlodipine":["High BP","5mg once daily, doctor dose","Leg swelling, headache","No stop anyhow"],"Artemether-Lumefantrine":["Malaria","ACT dose by weight, complete 3 days","Dizziness, weakness","Test malaria first, take with fatty food"],"Amoxicillin":["Bacteria infection","Doctor dose only","Allergy, diarrhea","Complete dose, no use for virus"],"ORS":["Dehydration diarrhea","1 sachet in 1 litre clean water","Small if correct","Drink small small, hospital if weak"]}
INTERACTIONS={("Paracetamol","Ibuprofen"):"YELLOW: fit together short time, follow dose",("Paracetamol","Amoxicillin"):"GREEN: commonly together",("Ibuprofen","Amlodipine"):"YELLOW: ibuprofen fit reduce BP drug work",("Metformin","Amlodipine"):"GREEN: commonly together for diabetes + BP"}
GENES={"INS":["Insulin","Chromosome 11","Make insulin","Diabetes"],"HBB":["Hemoglobin Beta","Chromosome 11","Carry oxygen","Sickle cell"],"TP53":["Tumor Protein p53","Chromosome 17","Guard DNA","Cancer"]}
CODON={"GAG":"E","GTG":"V","ATG":"M","TTT":"F","TAA":"*","GCC":"A","GGC":"G","AAA":"K"}
def clean_dna(s): return re.sub(r"[^ATGC]","",s.upper())
def translate(dna):
    full={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
    return "".join(full.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3))
CROPS={"Maize":["April to June","75cm x 25cm","NPK + Urea"],"Cassava":["March to October","100cm x 100cm","NPK"]}
FOODS={"Beans":[132,9],"Egg":[155,13],"Fish":[206,22]}
ANS={"bp":"140/90 na high BP.","rain":"Middle Belt rain April to October.","paracetamol":"Adult max 4000mg/day."}
QUIZ=[("Paracetamol max adult?",["4000mg/day","10000mg","500mg/week","No limit"],"4000mg/day"),("INS gene?",["Insulin","Bone","Fat","Hair"],"Insulin"),("Malaria drug?",["ACT","Paracetamol only","Vitamin","ORS"],"ACT"),("Beans protein?",["9g","0g","50g","1g"],"9g"),("DNA letters?",["A T G C","A B C","X Y","1 2"],"A T G C")]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
def oracle(q):
    low=q.lower(); drug=next((k for k in DRUGS if k.lower() in low),None); gene=next((k for k in GENES if k.lower()==low.strip()),None)
    if drug: show_table(pd.DataFrame({"Item":["Drug","Use","Dose Guide","Side Effect","Caution"],"Result":[drug]+DRUGS[drug]}))
    elif gene: show_table(pd.DataFrame({"Item":["Gene","Full Name","Location","Function","Disease"],"Result":[gene]+GENES[gene]}))
    elif "insulin" in low: show_protein("Insulin")
    elif "maize" in low: show_table(pd.DataFrame({"Item":["Crop","Season","Spacing","Fertilizer"],"Result":["Maize"]+CROPS["Maize"]}))
    elif "beans" in low: st.success("Beans Protein 9g per 100g")
    else:
        ans=next((v for k,v in ANS.items() if k in low),None); st.success(ans) if ans else show_papers(q)
    st.balloons()
menu=st.sidebar.selectbox("Menu",["BIO Big Dashboard","Medicine & Drug Intelligence","Gene & DNA Intelligence","Food Intelligence","Agriculture Intelligence","Protein Intelligence","BP Weekly Tracker","Weekly BIO Tracker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","Feedback","About BIO"])
if menu=="BIO Big Dashboard":
    st.success("BIO v7.3 Medicine & Drug don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Health","Live"); b.metric("Medicine","Drug"); c.metric("Gene DNA","Live"); d.metric("Version","7.3")
    a,b,c,d=st.columns(4); a.metric("Protein","UniProt"); b.metric("Agriculture","Crop"); c.metric("Food","Nutrition"); d.metric("Environment","Rain")
    show_table(pd.DataFrame({"Sector":["Health","Medicine","Gene DNA","Protein","Agriculture","Food"],"Status":["Live"]*6}))
    q=st.text_input("Search BIO Anything","Paracetamol")
    if st.button("Search BIO"):
        try: oracle(q)
        except Exception as e: st.error(str(e))
elif menu=="Medicine & Drug Intelligence":
    st.warning("BIO na education, no replace doctor or pharmacist.")
    tool=st.selectbox("Drug Tool",["Drug Checker","Drug Interaction Checker","Dose Safety Checker"])
    if tool=="Drug Checker":
        drug=st.selectbox("Drug",list(DRUGS.keys()))
        if st.button("Check Drug"):
            st.success(drug+" - "+DRUGS[drug][0])
            show_table(pd.DataFrame({"Item":["Drug","Use","Dose Guide","Side Effect","Caution"],"Result":[drug]+DRUGS[drug]}))
            msg=f"BIO Drug {drug}: {DRUGS[drug][0]}. {DRUGS[drug][1]}\nhttps://miracle-bio-app.streamlit.app/"
            st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg)); st.balloons()
    elif tool=="Drug Interaction Checker":
        d1=st.selectbox("Drug 1",list(DRUGS.keys())); d2=st.selectbox("Drug 2",list(DRUGS.keys()),index=1)
        if st.button("Check Interaction"):
            result=INTERACTIONS.get((d1,d2),INTERACTIONS.get((d2,d1),"YELLOW: ask pharmacist before mix"))
            st.warning(f"{d1} + {d2}: {result}")
    else:
        drug=st.selectbox("Drug",list(DRUGS.keys())); age=st.number_input("Age",0,120,30); pregnant=st.selectbox("Pregnant?",["No","Yes"])
        if st.button("Check Dose Safety"):
            risk="RED Ask doctor" if pregnant=="Yes" or age<12 else "GREEN Follow label"
            st.warning(f"{drug} Age {age} Pregnant {pregnant}: {risk}")
elif menu=="Gene & DNA Intelligence":
    tool=st.selectbox("DNA Tool",["Gene Checker","DNA Translator","Mutation Checker"])
    if tool=="Gene Checker":
        gene=st.selectbox("Gene",list(GENES.keys()))
        if st.button("Check Gene"): show_table(pd.DataFrame({"Item":["Gene","Full Name","Location","Function","Disease"],"Result":[gene]+GENES[gene]}))
    elif tool=="DNA Translator":
        dna=st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
        if st.button("Translate DNA"):
            dna=clean_dna(dna); st.success("Protein: "+translate(dna)); st.code(dna.replace("T","U"))
    else:
        normal=st.text_input("Normal","GAG"); mutant=st.text_input("Mutant","GTG")
        if st.button("Check Mutation"): st.warning(f"{normal} {translate(clean_dna(normal))} -> {mutant} {translate(clean_dna(mutant))} Sickle cell example")
elif menu=="Food Intelligence":
    food=st.selectbox("Food",list(FOODS.keys()))
    if st.button("Check Food"): st.success(f"{food} {FOODS[food][0]} kcal Protein {FOODS[food][1]}g")
elif menu=="Agriculture Intelligence":
    crop=st.selectbox("Crop",list(CROPS.keys()))
    if st.button("Check Crop"): show_table(pd.DataFrame({"Item":["Crop","Season","Spacing","Fertilizer"],"Result":[crop]+CROPS[crop]}))
elif menu=="Protein Intelligence":
    name=st.text_input("Protein","Insulin")
    if st.button("Search Protein"): show_protein(name)
elif menu=="BP Weekly Tracker":
    defaults=[(128,84),(125,82),(122,80),(124,81),(120,79),(118,78),(119,78)]; readings=[]
    for i,day in enumerate(DAYS):
        a,b=st.columns(2); readings.append((a.number_input(f"{day} Systolic",70,250,defaults[i][0]),b.number_input(f"{day} Diastolic",40,150,defaults[i][1])))
    if st.button("Check BP Weekly"):
        avg_s=round(sum(x[0] for x in readings)/7); avg_d=round(sum(x[1] for x in readings)/7)
        df=pd.DataFrame({"Day":DAYS,"Systolic":[s for s,d in readings]}); st.success(f"{avg_s}/{avg_d} {bp_level(avg_s,avg_d)}"); show_table(df); st.line_chart(df.set_index("Day")["Systolic"])
elif menu=="Weekly BIO Tracker":
    scores=[st.slider(day,0,100,[81,75,68,80,72,85,78][i]) for i,day in enumerate(DAYS)]
    if st.button("Calculate Weekly Report"):
        df=pd.DataFrame({"Day":DAYS,"Score":scores}); st.success(f"{round(sum(scores)/7)}/100"); show_table(df); st.bar_chart(df.set_index("Day")["Score"],sort=False)
elif menu=="Genotype Checker":
    f=st.selectbox("Father",["AA","AS","SS"],index=1); m=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in f for b in m]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v7.3 Medicine + Gene + Protein\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","Paracetamol")
    if st.button("Ask"): oracle(q)
elif menu=="Quiz":
    name=st.text_input("Name","My King")
    with st.form("quiz"):
        picks=[st.radio(f"{i+1}. {q}",o,key=i) for i,(q,o,a) in enumerate(QUIZ)]; done=st.form_submit_button("Submit Quiz")
    if done:
        score=sum(p==a for p,(q,o,a) in zip(picks,QUIZ)); st.success(f"{name} {score}/5")
        if score==5: st.balloons()
elif menu=="BMI Calculator":
    w=st.number_input("Weight",30.0,200.0,70.0); h=st.number_input("Height",1.0,2.5,1.75)
    if st.button("Calculate BMI"): st.success(f"BMI {w/(h*h):.1f}")
elif menu=="BP Checker":
    s=st.number_input("Systolic",70,250,110); d=st.number_input("Diastolic",40,150,70)
    if st.button("Check BP"): st.success(f"{s}/{d} {bp_level(s,d)}")
elif menu=="Compound":
    name=st.text_input("Compound","Paracetamol")
    if st.button("Search"): show_compound(name)
elif menu=="Papers":
    q=st.text_input("Topic","paracetamol safety Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v7.3 Medicine Drug All Life Sectors")
