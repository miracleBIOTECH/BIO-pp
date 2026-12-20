import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v6.7", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Check BP weekly.","Protein na building block of life.","Track symptom daily.","No miss clinic.","Take medicine on time.","Reduce salt small."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/6.7"})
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
    q=urllib.parse.quote(f"{name} AND organism_id:9606")
    fields="accession,id,protein_name,gene_names,organism_name,length,mass,cc_function,sequence"
    data=get_json(f"https://rest.uniprot.org/uniprotkb/search?query={q}&format=json&size=1&fields={fields}")
    if not data["results"]:
        q=urllib.parse.quote(name)
        data=get_json(f"https://rest.uniprot.org/uniprotkb/search?query={q}&format=json&size=1&fields={fields}")
    return data["results"][0]
def bp_level(s,d): return "RED" if s>=140 or d>=90 else "YELLOW" if s>=130 or d>=85 else "GREEN"
ANS={"bp":"Normal below 120/80, 140/90 na high.","protein":"Protein na building block, example insulin and hemoglobin.","insulin":"Insulin na protein hormone wey control blood sugar.","symptom":"Track am daily, if e worse go clinic.","medicine":"Take as doctor prescribe.","salt":"Reduce salt, maggi, processed food."}
QUIZ=[("Insulin work?",["Control blood sugar","Carry oxygen","Digest fat","Make bone"],"Control blood sugar"),("Hemoglobin work?",["Carry oxygen","Control sugar","Make hair","Digest food"],"Carry oxygen"),("High BP start?",["140/90","90/60","100/70","110/75"],"140/90"),("Medicine rule?",["Take as prescribed","Skip when better","Double dose","Share friend own"],"Take as prescribed"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
menu=st.sidebar.selectbox("Menu",["Dashboard","Protein Intelligence","BP Weekly Tracker","Symptom Diary Tracker","Clinic Appointment Tracker","Weight & Waist Tracker","Medicine Reminder Tracker","Habit Streak Tracker","Weekly BIO Tracker","Daily BIO Score","Food Plate Checker","Sleep Checker","Exercise Checker","Water Checker","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v6.7 Protein Intelligence don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Protein","UniProt"); b.metric("BP","Weekly"); c.metric("Symptom","Diary"); d.metric("Version","6.7")
    show_table(pd.DataFrame({"Sector":["Protein Intelligence","Human Health","Agriculture","Environment"],"Status":["Live v6.7","Live","Coming v6.8","Coming v6.9"]}))
elif menu=="Protein Intelligence":
    st.header("Protein Intelligence")
    st.write("Search human protein from UniProt. Try Insulin, Hemoglobin, Albumin, ACE2, TP53")
    name=st.text_input("Protein Name","Insulin")
    if st.button("Search Protein"):
        try:
            r=uniprot(name)
            acc=r["primaryAccession"]; seq=r["sequence"]["value"]; length=r["sequence"]["length"]; mass=r["sequence"]["molWeight"]
            pname=r["proteinDescription"]["recommendedName"]["fullName"]["value"]
            gene=r.get("genes",[{}])[0].get("geneName",{}).get("value","Not listed")
            organism=r["organism"]["scientificName"]
            func="Not listed"
            for c in r.get("comments",[]):
                if c.get("commentType")=="FUNCTION": func=c["texts"][0]["value"]
            st.success(f"{pname} | {acc}")
            a,b,c,d=st.columns(4); a.metric("Length",f"{length} aa"); b.metric("Mass",f"{mass} Da"); c.metric("Gene",gene); d.metric("Accession",acc)
            show_table(pd.DataFrame({"Item":["Protein","Accession","Gene","Organism","Length","Mass","Function"],"Value":[pname,acc,gene,organism,str(length),str(mass),func]}))
            counts=Counter(seq)
            df=pd.DataFrame({"Amino Acid":list(counts.keys()),"Count":list(counts.values())})
            df["Percent"]=round(df["Count"]/length*100,1); df=df.sort_values("Count",ascending=False)
            show_table(df); st.bar_chart(df.set_index("Amino Acid")["Count"],sort=False)
            st.subheader("Sequence Preview"); st.code(seq[:200])
            st.write("AlphaFold 3D: https://alphafold.ebi.ac.uk/entry/"+acc)
            st.write("UniProt: https://www.uniprot.org/uniprotkb/"+acc)
            fasta=f">{acc} {pname}\n{seq}\n"
            st.download_button("Download FASTA",fasta,acc+".fasta")
            msg=f"BIO Protein {pname} {acc} Length {length}aa Gene {gene}\nhttps://miracle-bio-app.streamlit.app/"
            st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg)); st.balloons()
        except Exception as e: st.error("Protein no found, check spelling. "+str(e))
elif menu=="BP Weekly Tracker":
    name=st.text_input("Name","My King"); defaults=[(128,84),(125,82),(122,80),(124,81),(120,79),(118,78),(119,78)]; readings=[]
    for i,day in enumerate(DAYS):
        a,b=st.columns(2); readings.append((a.number_input(f"{day} Systolic",70,250,defaults[i][0]),b.number_input(f"{day} Diastolic",40,150,defaults[i][1])))
    if st.button("Check BP Weekly"):
        avg_s=round(sum(x[0] for x in readings)/7); avg_d=round(sum(x[1] for x in readings)/7); worst=max(readings,key=lambda x:x[0])
        st.success(f"{name}: Average BP {avg_s}/{avg_d} Highest {worst[0]}/{worst[1]} {bp_level(avg_s,avg_d)}")
        df=pd.DataFrame({"Day":DAYS,"BP":[f"{s}/{d}" for s,d in readings],"Systolic":[s for s,d in readings]}); show_table(df); st.line_chart(df.set_index("Day")["Systolic"])
elif menu=="Symptom Diary Tracker":
    name=st.text_input("Name","My King"); symptom=st.selectbox("Symptom",["Headache","Body Pain","Cough"])
    scores=[st.slider(f"{day} Severity",0,10,[8,7,6,5,4,3,2][i]) for i,day in enumerate(DAYS)]
    if st.button("Check Symptom Diary"):
        st.success(f"{name} {symptom} Average {round(sum(scores)/7,1)}")
        df=pd.DataFrame({"Day":DAYS,"Severity":scores}); show_table(df); st.line_chart(df.set_index("Day")["Severity"])
elif menu=="Clinic Appointment Tracker":
    name=st.text_input("Name","My King"); appt=st.date_input("Appointment Date",value=datetime.date.today()+datetime.timedelta(days=3))
    if st.button("Check Appointment"): st.success(f"{name} {(appt-datetime.date.today()).days} days remain")
elif menu=="Weight & Waist Tracker":
    weights=[st.number_input(f"{day} Weight kg",30.0,250.0,[72.0,71.8,71.5,71.6,71.2,71.0,70.8][i],step=0.1) for i,day in enumerate(DAYS)]
    if st.button("Check Weight & Waist"):
        df=pd.DataFrame({"Day":DAYS,"Weight kg":weights}); st.success(f"Average {round(sum(weights)/7,1)}kg"); show_table(df); st.line_chart(df.set_index("Day")["Weight kg"])
elif menu=="Medicine Reminder Tracker":
    done=[st.checkbox(x,value=i<2) for i,x in enumerate(["Morning","Afternoon","Night"])]
    if st.button("Check Medicine Reminder"): st.success(f"{sum(done)}/3")
elif menu=="Habit Streak Tracker":
    done=[st.checkbox(h,value=i<5) for i,h in enumerate(["Drink Water","Waka","Eat Vegetable","Sleep Early","No Soda","Fruit Today","No Smoking"])]
    if st.button("Check Habit Streak"): st.success(f"{sum(done)}/7")
elif menu=="Weekly BIO Tracker":
    scores=[st.slider(f"{day} Score",0,100,[81,75,68,80,72,85,78][i]) for i,day in enumerate(DAYS)]
    if st.button("Calculate Weekly Report"):
        df=pd.DataFrame({"Day":DAYS,"Score":scores}); st.success(f"Average {round(sum(scores)/7)}/100"); show_table(df); st.bar_chart(df.set_index("Day")["Score"],sort=False)
elif menu=="Daily BIO Score":
    sleep=st.number_input("Sleep Hours",0.0,16.0,7.0,step=0.5); water=st.number_input("Water Litres",0.0,6.0,1.5,step=0.5); steps=st.number_input("Steps",0,50000,7000,step=500)
    if st.button("Calculate Daily Score"): st.success(f"Sleep {sleep:g}h Water {water:g}L Steps {steps}")
elif menu=="Food Plate Checker":
    main=st.selectbox("Main Food",["Rice","Beans","Swallow"]); vegetable=st.selectbox("Vegetable",["Plenty","Small","No"])
    if st.button("Check Food Plate"): st.success(f"{main} Vegetable {vegetable}")
elif menu=="Sleep Checker":
    bed=st.time_input("Sleep Time",value=datetime.time(23,0)); wake=st.time_input("Wake Time",value=datetime.time(6,0))
    if st.button("Check Sleep"):
        start=datetime.datetime.combine(datetime.date.today(),bed); end=datetime.datetime.combine(datetime.date.today(),wake)
        if end<=start: end+=datetime.timedelta(days=1)
        st.success(f"{(end-start).total_seconds()/3600:.1f} hours")
elif menu=="Exercise Checker":
    steps=st.number_input("Steps",0,50000,5000)
    if st.button("Check Exercise"): st.success(f"Steps {steps}")
elif menu=="Water Checker":
    weight=st.number_input("Weight kg",30.0,200.0,70.0)
    if st.button("Check Water"): st.success(f"Target {weight*0.035:.1f}L")
elif menu=="Mood Checker":
    mood=st.slider("Mood",0,10,7)
    if st.button("Check Mood"): st.success(f"Mood {mood}/10")
elif menu=="Health Passport":
    name=st.text_input("Name","My King"); genotype=st.selectbox("Genotype",["AA","AS","SS"]); blood=st.selectbox("Blood",["O+","A+","B+","AB+"])
    if st.button("Create Health Passport"): show_table(pd.DataFrame({"Item":["Name","Genotype","Blood"],"Result":[name,genotype,blood]}))
elif menu=="Sugar Checker":
    value=st.number_input("Fasting Sugar",40.0,600.0,90.0)
    if st.button("Check Sugar"): st.success(f"{value:g} {'GREEN' if value<100 else 'YELLOW' if value<126 else 'RED'}")
elif menu=="Emergency Checker":
    problem=st.selectbox("Emergency",["Convulsion","Burn","Snake bite","Chest pain"])
    if st.button("Check Emergency"): st.error(problem+": Go Hospital sharp")
elif menu=="Period Calculator":
    lmp=st.date_input("Last Period",value=datetime.date.today()-datetime.timedelta(days=14)); cycle=st.number_input("Cycle",21,40,28)
    if st.button("Calculate Period"): st.success(f"Next {(lmp+datetime.timedelta(days=int(cycle))).strftime('%d %B %Y')}")
elif menu=="Malaria Checker":
    temp=st.number_input("Temperature C",30.0,45.0,38.5)
    if st.button("Check Malaria"): st.warning("Fever test first") if temp>=38 else st.success("No fever")
elif menu=="ORS Checker":
    if st.button("Check ORS"): st.success("1 sachet + 1 litre")
elif menu=="MUAC Checker":
    muac=st.number_input("MUAC cm",5.0,25.0,11.0,step=0.1)
    if st.button("Check MUAC"): st.success(f"{muac}cm {'RED' if muac<11.5 else 'YELLOW' if muac<12.5 else 'GREEN'}")
elif menu=="Immunization Tracker":
    if st.button("Check Immunization"): show_table(pd.DataFrame({"Age":["Birth","6 Weeks","10 Weeks","14 Weeks","9 Months"],"Vaccine":["BCG","Penta1","Penta2","Penta3","Measles"]}))
elif menu=="Pregnancy Calculator":
    lmp=st.date_input("LMP",value=datetime.date.today()-datetime.timedelta(days=84))
    if st.button("Calculate Due Date"): st.success(f"Due {(lmp+datetime.timedelta(days=280)).strftime('%d %B %Y')}")
elif menu=="Fever Checker":
    value=st.number_input("Temperature C",30.0,45.0,38.5)
    if st.button("Check Fever"): st.success(f"{value:.1f}C")
elif menu=="Genotype Checker":
    father=st.selectbox("Father",["AA","AS","SS"],index=1); mother=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in father for b in mother]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v6.7 Protein Intelligence\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be insulin protein")
    if st.button("Ask"):
        ans=next((v for k,v in ANS.items() if k in q.lower()),None); st.success(ans) if ans else show_papers(q)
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
    sys=st.number_input("Systolic",70,250,110); dia=st.number_input("Diastolic",40,150,70)
    if st.button("Check BP"): st.success(f"{sys}/{dia} {bp_level(sys,dia)}")
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Papers":
    q=st.text_input("Topic","insulin protein Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v6.7 Health + Protein + Agriculture + Environment. Built in Nigeria, for the World")
