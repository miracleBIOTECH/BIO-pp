import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v5.6", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Waka 30 minutes.","Drink water before thirst.","Rest mind, rest body.","Carry Health Passport.","Check sugar.","Know emergency sign."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/5.6"})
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
ANS={"exercise":"150 minutes waka per week.","steps":"Aim 7000-10000 steps.","water":"35ml per kg.","mood":"Sleep, waka, talk.","sugar":"Fasting below 100.","malaria":"Test first."}
QUIZ=[("Exercise per week?",["150 minutes","10 minutes","No exercise","1 minute"],"150 minutes"),("Steps aim?",["7000-10000","100","500","No steps"],"7000-10000"),("Urine good?",["Pale yellow","Dark brown","Red","None"],"Pale yellow"),("Fasting sugar?",["Below 100","200","300","500"],"Below 100"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Exercise Checker","Water Checker","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v5.6 Exercise Checker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Exercise","150 min/week"); b.metric("Water","Drink Daily"); c.metric("Mood","Rest Mind"); d.metric("Version","5.6")
    show_table(pd.DataFrame({"Feature":["Exercise Checker","Water Checker","Mood Checker","Health Passport"],"Use":["Steps","Hydration","Mind health","One card"]}))
elif menu=="Exercise Checker":
    st.header("Exercise & Steps Checker")
    st.info("Start small. Chest pain, dizzy, breath wahala: stop, clinic sharp.")
    name=st.text_input("Name","My King")
    steps=st.number_input("Steps today",0,50000,5000,step=500)
    minutes=st.number_input("Exercise minutes this week",0,1000,90,step=10)
    sitting=st.number_input("Sitting hours per day",0.0,20.0,8.0,step=0.5)
    level=st.selectbox("Fitness Level",["Beginner","Active","Strong"])
    pain=st.selectbox("Chest pain / dizzy when exercise?",["No","Yes"])
    if st.button("Check Exercise"):
        score=(2 if steps>=7000 else 1 if steps>=4000 else 0)+(2 if minutes>=150 else 1 if minutes>=75 else 0)+(1 if sitting<8 else 0)
        result="RED" if pain=="Yes" else "GREEN" if score>=4 else "YELLOW" if score>=2 else "RED"
        remain=max(0,150-minutes); step_gap=max(0,7000-steps)
        a,b,c=st.columns(3); a.metric("Score",f"{score}/5"); b.metric("Result",result); c.metric("Minutes Remain",remain)
        if pain=="Yes": st.error(f"{name}: Stop exercise, clinic check heart/BP first. No push body.")
        elif result=="GREEN": st.success(f"{name}: GREEN movement! Body dey thank you. Continue, add strength 2 days.")
        elif result=="YELLOW": st.warning(f"{name}: You dey try. Add {step_gap} steps today and {remain} minutes this week.")
        else: st.error(f"{name}: Body too still. Start 10 minutes waka after food, build small small.")
        st.info(f"Steps {steps}, week exercise {minutes} minutes, sitting {sitting:g} hours. Stand every 1 hour.")
        if level=="Beginner": plan=[["Monday","Waka",20],["Tuesday","Stretch + squat small",15],["Wednesday","Waka",20],["Thursday","Rest / light waka",10],["Friday","Waka",25],["Saturday","Waka + push-up wall",25],["Sunday","Rest",0]]
        elif level=="Active": plan=[["Monday","Brisk waka",30],["Tuesday","Squat + push-up",25],["Wednesday","Brisk waka",30],["Thursday","Stretch",15],["Friday","Brisk waka",30],["Saturday","Strength home",30],["Sunday","Light waka",20]]
        else: plan=[["Monday","Run / brisk waka",40],["Tuesday","Strength",35],["Wednesday","Brisk waka",40],["Thursday","Stretch",20],["Friday","Run / brisk waka",40],["Saturday","Strength",35],["Sunday","Light waka",20]]
        show_table(pd.DataFrame(plan,columns=["Day","Plan","Minutes"]))
        msg=f"BIO Exercise {name} Steps {steps} Week {minutes}min Score {score}/5 {result}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Exercise Result",msg,"BIO_Exercise.txt")
elif menu=="Water Checker":
    weight=st.number_input("Weight kg",30.0,200.0,70.0)
    if st.button("Check Water"): st.success(f"Target {weight*0.035:.1f}L, sachets {weight*0.035/0.5:.0f}")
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
    msg="BIO v5.6 Exercise + Water\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","how many steps")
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
    q=st.text_input("Topic","physical activity Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v5.6 Built in Nigeria, for the World")
