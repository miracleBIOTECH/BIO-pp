import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v7.2", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["DNA na instruction book of life.","Search INS gene.","Check BP weekly.","Eat beans for protein.","Plant when rain stable."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/7.2"})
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
GENES={"INS":["Insulin","Chromosome 11","Make insulin, control blood sugar","Diabetes"],"HBB":["Hemoglobin Beta","Chromosome 11","Carry oxygen for red blood","Sickle cell disease"],"TP53":["Tumor Protein p53","Chromosome 17","Guard DNA, stop cancer cell","Cancer risk"],"BRCA1":["Breast Cancer 1","Chromosome 17","Repair DNA","Breast and ovarian cancer risk"],"APOE":["Apolipoprotein E","Chromosome 19","Carry cholesterol","Alzheimer risk"],"ACE2":["ACE2 Receptor","Chromosome X","Blood pressure, COVID entry","COVID severity"]}
CODON={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
def clean_dna(s): return re.sub(r"[^ATGC]","",s.upper())
def translate(dna): return "".join(CODON.get(dna[i:i+3],"X") for i in range(0,len(dna)-2,3))
CROPS={"Maize":["April to June","75cm x 25cm","2 to 3 months","NPK + Urea"],"Cassava":["March to October","100cm x 100cm","9 to 12 months","NPK"],"Yam":["February to April","100cm x 100cm","7 to 9 months","NPK + manure"]}
RAIN={"Middle Belt":["April to October","Maize, yam, cassava, rice"],"North":["May to September","Millet, sorghum"],"South":["March to November","Cassava, plantain"]}
FOODS={"Beans":[132,9,0.5,24],"Egg":[155,13,11,1],"Fish":[206,22,12,0],"Moringa":[64,9,1,8]}
MICROBES={"Plasmodium":["Parasite","Malaria","Test first"],"HIV":["Virus","HIV/AIDS","Test, ARV"]}
ANS={"bp":"140/90 na high BP.","rain":"Middle Belt rain April to October.","water":"Safe water pH 6.5 to 8.5.","dna":"DNA get A T G C letters."}
QUIZ=[("DNA letters?",["A T G C","A B C D","1 2 3","X Y Z"],"A T G C"),("INS gene make?",["Insulin","Hemoglobin","Bone","Fat"],"Insulin"),("HBB mutation?",["Sickle cell","Malaria","Diabetes","Asthma"],"Sickle cell"),("Beans protein?",["9g","0g","50g","1g"],"9g"),("Maize spacing?",["75cm x 25cm","10cm","2m","None"],"75cm x 25cm")]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
def oracle(q):
    low=q.lower(); gene=next((k for k in GENES if k.lower()==low.strip() or k.lower() in low),None)
    crop=next((k for k in CROPS if k.lower() in low),None); food=next((k for k in FOODS if k.lower() in low),None)
    if gene:
        st.success("Gene: "+gene); show_table(pd.DataFrame({"Item":["Gene","Full Name","Location","Function","Disease Link"],"Result":[gene]+GENES[gene]}))
    elif crop:
        st.success(crop); show_table(pd.DataFrame({"Item":["Crop","Season","Spacing","Harvest","Fertilizer"],"Result":[crop]+CROPS[crop]}))
    elif food:
        cal,protein,fat,carb=FOODS[food]; st.success(f"{food} Protein {protein}g")
        show_table(pd.DataFrame({"Item":["Food","Calorie","Protein","Fat","Carb"],"Result":[food,str(cal),f"{protein}g",f"{fat}g",f"{carb}g"]}))
    elif "malaria" in low: st.warning("Plasmodium cause malaria, test first")
    elif "rain" in low: show_table(pd.DataFrame({"Item":["Region","Rain","Advice"],"Result":["Middle Belt"]+RAIN["Middle Belt"]}))
    elif any(x in low for x in ["insulin","hemoglobin","protein"]): show_protein(q)
    else:
        ans=next((v for k,v in ANS.items() if k in low),None); st.success(ans) if ans else show_papers(q)
    st.balloons()
menu=st.sidebar.selectbox("Menu",["BIO Big Dashboard","Gene & DNA Intelligence","Food Intelligence","Microbe Intelligence","Environment Intelligence","Agriculture Intelligence","Protein Intelligence","BP Weekly Tracker","Weekly BIO Tracker","Health Passport","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","Feedback","About BIO"])
if menu=="BIO Big Dashboard":
    st.success("BIO v7.2 Gene & DNA don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Health","Live"); b.metric("Gene DNA","Live"); c.metric("Protein","UniProt"); d.metric("Version","7.2")
    a,b,c,d=st.columns(4); a.metric("Agriculture","Crop"); b.metric("Environment","Rain"); c.metric("Food","Nutrition"); d.metric("Microbe","Disease")
    show_table(pd.DataFrame({"Sector":["Health","Gene & DNA","Protein","Agriculture","Environment","Food","Microbe"],"Status":["Live"]*7}))
    q=st.text_input("Search BIO Anything","INS")
    if st.button("Search BIO"):
        try: oracle(q)
        except Exception as e: st.error(str(e))
elif menu=="Gene & DNA Intelligence":
    tool=st.selectbox("DNA Tool",["Gene Checker","DNA Translator","GC Content Checker","Mutation Checker","Complement Checker"])
    if tool=="Gene Checker":
        gene=st.selectbox("Gene",list(GENES.keys()))
        if st.button("Check Gene"):
            st.success(gene+" - "+GENES[gene][0])
            show_table(pd.DataFrame({"Item":["Gene","Full Name","Location","Function","Disease Link"],"Result":[gene]+GENES[gene]}))
            msg=f"BIO Gene {gene} {GENES[gene][0]} {GENES[gene][2]}\nhttps://miracle-bio-app.streamlit.app/"
            st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg)); st.balloons()
    elif tool=="DNA Translator":
        dna=st.text_area("DNA Sequence","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG")
        if st.button("Translate DNA"):
            dna=clean_dna(dna); rna=dna.replace("T","U"); protein=translate(dna)
            st.success("Protein: "+protein)
            show_table(pd.DataFrame({"Item":["DNA","RNA","Protein","DNA Length","Protein Length"],"Result":[dna,rna,protein,str(len(dna)),str(len(protein))]}))
            counts=Counter(dna); df=pd.DataFrame({"Base":list(counts.keys()),"Count":list(counts.values())})
            st.bar_chart(df.set_index("Base")["Count"],sort=False)
    elif tool=="GC Content Checker":
        dna=st.text_area("DNA","ATGCGCGCGCATAT")
        if st.button("Check GC"):
            dna=clean_dna(dna); gc=round((dna.count("G")+dna.count("C"))/len(dna)*100,1) if dna else 0
            st.success(f"GC Content {gc}%")
            show_table(pd.DataFrame({"Item":["DNA","Length","G","C","GC %"],"Result":[dna,str(len(dna)),str(dna.count("G")),str(dna.count("C")),str(gc)]}))
    elif tool=="Mutation Checker":
        normal=st.text_input("Normal DNA","GAG"); mutant=st.text_input("Mutant DNA","GTG")
        if st.button("Check Mutation"):
            normal,mutant=clean_dna(normal),clean_dna(mutant)
            st.warning(f"{normal} ({translate(normal)}) -> {mutant} ({translate(mutant)})")
            show_table(pd.DataFrame({"Item":["Normal DNA","Mutant DNA","Normal Protein","Mutant Protein","Example"],"Result":[normal,mutant,translate(normal),translate(mutant),"GAG to GTG na sickle cell HBB mutation"]}))
    else:
        dna=st.text_input("DNA","ATGC")
        if st.button("Check Complement"):
            dna=clean_dna(dna); comp=dna.translate(str.maketrans("ATGC","TACG"))
            st.success(f"{dna} complement {comp} reverse complement {comp[::-1]}")
elif menu=="Food Intelligence":
    food=st.selectbox("Food",list(FOODS.keys()))
    if st.button("Check Food"): st.success(f"{food} Protein {FOODS[food][1]}g")
elif menu=="Microbe Intelligence":
    microbe=st.selectbox("Microbe",list(MICROBES.keys()))
    if st.button("Check Microbe"): show_table(pd.DataFrame({"Item":["Microbe","Type","Disease","Action"],"Result":[microbe]+MICROBES[microbe]}))
elif menu=="Environment Intelligence":
    region=st.selectbox("Region",list(RAIN.keys()))
    if st.button("Check Rain"): show_table(pd.DataFrame({"Item":["Region","Rain","Advice"],"Result":[region]+RAIN[region]}))
elif menu=="Agriculture Intelligence":
    crop=st.selectbox("Crop",list(CROPS.keys()))
    if st.button("Check Crop"): show_table(pd.DataFrame({"Item":["Crop","Season","Spacing","Harvest","Fertilizer"],"Result":[crop]+CROPS[crop]}))
elif menu=="Protein Intelligence":
    name=st.text_input("Protein","Insulin")
    if st.button("Search Protein"):
        try: show_protein(name)
        except Exception as e: st.error(str(e))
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
elif menu=="Health Passport":
    name=st.text_input("Name","My King")
    if st.button("Create Health Passport"): st.success(name)
elif menu=="Genotype Checker":
    f=st.selectbox("Father",["AA","AS","SS"],index=1); m=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in f for b in m]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v7.2 Gene DNA + Protein + Health\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","INS")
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
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Papers":
    q=st.text_input("Topic","sickle cell Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v7.2 Gene DNA All Life Sectors")
