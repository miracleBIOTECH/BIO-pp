import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v5.8", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Half plate vegetable.","Sleep 7-9 hours.","Waka 30 minutes.","Drink water.","Carry Health Passport.","Check sugar."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/5.8"})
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
ANS={"food":"Half vegetable, quarter protein, quarter rice/swallow.","sleep":"Adult 7-9 hours.","exercise":"150 minutes per week.","water":"35ml per kg.","sugar":"Fasting below 100.","malaria":"Test first."}
QUIZ=[("Better plate?",["Half vegetable","Full rice","Only meat","Soda"],"Half vegetable"),("Adult sleep?",["7-9 hours","3 hours","15 hours","None"],"7-9 hours"),("Exercise week?",["150 minutes","10 minutes","None","1 minute"],"150 minutes"),("Fasting sugar?",["Below 100","200","300","500"],"Below 100"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Food Plate Checker","Sleep Checker","Exercise Checker","Water Checker","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v5.8 Food Plate Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Food","Half Vegetable"); b.metric("Sleep","7-9 Hours"); c.metric("Exercise","150 min/week"); d.metric("Version","5.8")
    show_table(pd.DataFrame({"Feature":["Food Plate Checker","Sleep Checker","Exercise Checker","Water Checker"],"Use":["Nigerian plate","Rest","Steps","Hydration"]}))
elif menu=="Food Plate Checker":
    st.header("Nigerian Food Plate Checker")
    st.info("No ban food. Balance plate na key: half vegetable, quarter protein, quarter rice/swallow.")
    name=st.text_input("Name","My King")
    main=st.selectbox("Main Food",["Rice","Swallow (eba/fufu/amala)","Beans","Yam/Plantain","No main food"])
    portion=st.selectbox("Rice/Swallow Portion",["Small (quarter plate)","Medium (half plate)","Big (full plate+)"])
    protein=st.selectbox("Protein",["Fish","Chicken","Egg","Beans/Moi-moi","Meat","No protein"])
    vegetable=st.selectbox("Vegetable",["Plenty (half plate)","Small","No vegetable"])
    fruit=st.selectbox("Fruit Today?",["Yes","No"])
    drink=st.selectbox("Drink",["Water","Zobo no sugar","Zobo with sugar","Soda / malt","Alcohol"])
    fried=st.selectbox("Fried Food / Extra Oil?",["No","Small","Plenty"])
    if st.button("Check Food Plate"):
        score=(2 if portion.startswith("Small") else 1 if portion.startswith("Medium") else 0)
        score+=2 if protein!="No protein" else 0
        score+=2 if vegetable.startswith("Plenty") else 1 if vegetable=="Small" else 0
        score+=1 if fruit=="Yes" else 0
        score+=2 if drink in ["Water","Zobo no sugar"] else 1 if drink.startswith("Zobo with") else 0
        score+=1 if fried=="No" else 0
        result="GREEN" if score>=8 else "YELLOW" if score>=5 else "RED"
        a,b=st.columns(2); a.metric("Score",f"{score}/10"); b.metric("Result",result)
        if result=="GREEN": st.success(f"{name}: GREEN plate! Nigerian food fit healthy well well.")
        elif result=="YELLOW": st.warning(f"{name}: Plate dey manage. Add vegetable, reduce portion/soda small.")
        else: st.error(f"{name}: Plate need balance. No shame, next meal add vegetable + protein, water instead soda.")
        st.info("Better plate: half vegetable, quarter protein, quarter rice/swallow. Beans + vegetable na champion.")
        rows=[["Main food",main,"Beans/yam good, balance portion"],["Portion",portion,"Aim quarter plate"],["Protein",protein,"Fish/egg/beans strong choice"],["Vegetable",vegetable,"Aim half plate"],["Fruit",fruit,"One fruit daily"],["Drink",drink,"Water / zobo no sugar"],["Fried/oil",fried,"Reduce extra oil"]]
        show_table(pd.DataFrame(rows,columns=["Food","Your Plate","Advice"]))
        msg=f"BIO Food {name} {main} Protein {protein} Vegetable {vegetable} Score {score}/10 {result}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Food Result",msg,"BIO_Food.txt")
elif menu=="Sleep Checker":
    bed=st.time_input("Sleep Time",value=datetime.time(23,0)); wake=st.time_input("Wake Time",value=datetime.time(6,0))
    if st.button("Check Sleep"):
        start=datetime.datetime.combine(datetime.date.today(),bed); end=datetime.datetime.combine(datetime.date.today(),wake)
        if end<=start: end+=datetime.timedelta(days=1)
        st.success(f"{(end-start).total_seconds()/3600:.1f} hours")
elif menu=="Exercise Checker":
    steps=st.number_input("Steps",0,50000,5000); minutes=st.number_input("Week Minutes",0,1000,90)
    if st.button("Check Exercise"): st.success(f"Steps {steps} Minutes {minutes}")
elif menu=="Water Checker":
    weight=st.number_input("Weight kg",30.0,200.0,70.0)
    if st.button("Check Water"): st.success(f"Target {weight*0.035:.1f}L")
elif menu=="Mood Checker":
    sleep=st.number_input("Sleep hours",0.0,16.0,7.0); stress=st.slider("Stress",0,10,4)
    if st.button("Check Mood"): st.success(f"Sleep {sleep:g}h Stress {stress}/10")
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
    msg="BIO v5.8 Food + Sleep\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be better food plate")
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
    if st.button("Check BP"): st.success(f"{sys}/{dia}")
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Papers":
    q=st.text_input("Topic","Nigerian diet health")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v5.8 Built in Nigeria, for the World")
