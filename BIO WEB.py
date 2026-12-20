import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v6.5", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Track symptom daily.","No miss clinic appointment.","Check weight weekly.","Take medicine on time.","Sleep 7-9 hours.","Drink water."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/6.5"})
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
ANS={"symptom":"Track am daily, if e worse go clinic.","appointment":"Carry card, result, medicine list.","weight":"Check same time weekly.","medicine":"Take as doctor prescribe.","food":"Half vegetable plate.","sleep":"Adult 7-9 hours."}
QUIZ=[("Symptom worse do wetin?",["Go clinic","Ignore am","Double medicine","Hide am"],"Go clinic"),("Clinic day carry?",["Card + result + medicine list","Nothing","Only phone","Friend card"],"Card + result + medicine list"),("Medicine rule?",["Take as prescribed","Skip when better","Double dose","Share friend own"],"Take as prescribed"),("Better plate?",["Half vegetable","Full rice","Only meat","Soda"],"Half vegetable"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
ITEMS=["Hospital Card","Test Result","Medicine List","Money / Transfer","ID Card","Water + Small Food"]
menu=st.sidebar.selectbox("Menu",["Dashboard","Symptom Diary Tracker","Clinic Appointment Tracker","Weight & Waist Tracker","Medicine Reminder Tracker","Habit Streak Tracker","Weekly BIO Tracker","Daily BIO Score","Food Plate Checker","Sleep Checker","Exercise Checker","Water Checker","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v6.5 Symptom Diary Tracker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Symptom","Diary"); b.metric("Appointment","Countdown"); c.metric("Weight","Weekly"); d.metric("Version","6.5")
    show_table(pd.DataFrame({"Feature":["Symptom Diary Tracker","Clinic Appointment Tracker","Weight & Waist Tracker","Medicine Reminder Tracker"],"Use":["Track pain trend","No miss clinic","Weight chart","No skip dose"]}))
elif menu=="Symptom Diary Tracker":
    st.header("Symptom Diary Tracker")
    st.warning("BIO no replace doctor. Severe or worse symptom, go clinic sharp.")
    name=st.text_input("Name","My King")
    symptom=st.selectbox("Symptom",["Headache","Body Pain","Cough","Stomach Pain","Back Pain","Joint Pain","Sore Throat","Tiredness"])
    fever=st.checkbox("Fever dey join am")
    medicine_taken=st.checkbox("Medicine don take as prescribed",value=True)
    defaults=[8,7,6,5,4,3,2]
    scores=[st.slider(f"{day} Severity 0-10",0,10,defaults[i]) for i,day in enumerate(DAYS)]
    if st.button("Check Symptom Diary"):
        start,end=scores[0],scores[-1]; change=end-start; average=round(sum(scores)/7,1); worst=max(scores)
        result="RED" if end>=7 or worst>=9 or (fever and end>=5) else "GREEN" if end<=3 and change<0 else "YELLOW"
        trend="dey improve" if change<0 else "dey worse" if change>0 else "stable"
        a,b,c,d=st.columns(4); a.metric("Sunday Severity",f"{end}/10"); b.metric("Change",f"{change:+d}"); c.metric("Average",average); d.metric("Result",result)
        st.progress(end/10)
        if result=="GREEN": st.success(f"{name}: GREEN! {symptom} {trend} from {start} to {end}, average {average}. Continue rest and water."); st.balloons()
        elif result=="YELLOW": st.warning(f"{name}: YELLOW. {symptom} {trend}, average {average}. Monitor am, if e no better go clinic.")
        else: st.error(f"{name}: RED. {symptom} still high {end}/10{' plus fever' if fever else ''}. Go clinic sharp.")
        st.info(f"Fever: {'Yes' if fever else 'No'} | Medicine taken: {'Yes' if medicine_taken else 'No'} | Worst day: {DAYS[scores.index(worst)]} {worst}/10")
        df=pd.DataFrame({"Day":DAYS,"Severity":scores,"Level":["Mild" if s<=3 else "Moderate" if s<=6 else "Severe" for s in scores]})
        show_table(df); st.line_chart(df.set_index("Day")["Severity"])
        msg=f"BIO Symptom Diary {name}: {symptom} Mon {start}/10 to Sun {end}/10 Average {average} {trend} Fever {'Yes' if fever else 'No'} {result}\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Symptom Report",msg,"BIO_Symptom.txt")
elif menu=="Clinic Appointment Tracker":
    name=st.text_input("Name","My King"); clinic=st.text_input("Clinic","General Hospital Lagos"); reason=st.selectbox("Reason",["General Checkup","BP / Sugar Review","Antenatal","Lab Test Result"])
    appt=st.date_input("Appointment Date",value=datetime.date.today()+datetime.timedelta(days=3))
    ready=[st.checkbox(x,value=i<4) for i,x in enumerate(ITEMS)]
    if st.button("Check Appointment"):
        days=(appt-datetime.date.today()).days; st.success(f"{name} {reason} {clinic} {days} days remain Ready {sum(ready)}/6")
        show_table(pd.DataFrame({"Item":ITEMS,"Ready":["Yes" if x else "No" for x in ready]}))
elif menu=="Weight & Waist Tracker":
    name=st.text_input("Name","My King"); defaults=[72.0,71.8,71.5,71.6,71.2,71.0,70.8]
    weights=[st.number_input(f"{day} Weight kg",30.0,250.0,defaults[i],step=0.1) for i,day in enumerate(DAYS)]
    if st.button("Check Weight & Waist"):
        st.success(f"{name} Average {round(sum(weights)/7,1)}kg Change {weights[-1]-weights[0]:+.1f}kg")
        df=pd.DataFrame({"Day":DAYS,"Weight kg":weights}); show_table(df); st.line_chart(df.set_index("Day")["Weight kg"])
elif menu=="Medicine Reminder Tracker":
    name=st.text_input("Name","My King"); medicine=st.text_input("Medicine Name","Paracetamol")
    done=[st.checkbox(x,value=i<2) for i,x in enumerate(["Morning","Afternoon","Night"])]
    if st.button("Check Medicine Reminder"): st.success(f"{name} {medicine} {sum(done)}/3")
elif menu=="Habit Streak Tracker":
    name=st.text_input("Name","My King"); done=[st.checkbox(h,value=i<5) for i,h in enumerate(["Drink Water","Waka","Eat Vegetable","Sleep Early","No Soda","Fruit Today","No Smoking"])]
    if st.button("Check Habit Streak"): st.success(f"{name} {sum(done)}/7")
elif menu=="Weekly BIO Tracker":
    defaults=[81,75,68,80,72,85,78]; scores=[st.slider(f"{day} Score",0,100,defaults[i]) for i,day in enumerate(DAYS)]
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
    msg="BIO v6.5 Symptom Diary\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be symptom diary")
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
    q=st.text_input("Topic","headache symptom diary")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v6.5 Built in Nigeria, for the World")
