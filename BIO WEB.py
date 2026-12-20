import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
st.set_page_config(page_title="BIO v6.2", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Take medicine on time.","Build habit streak.","Half plate vegetable.","Sleep 7-9 hours.","Waka 30 minutes.","Drink water."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/6.2"})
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
ANS={"medicine":"Take as doctor prescribe, no skip.","habit":"Small daily habit build streak.","weekly":"Enter Daily Score Mon-Sun.","food":"Half vegetable plate.","sleep":"Adult 7-9 hours.","water":"35ml per kg."}
QUIZ=[("Medicine rule?",["Take as prescribed","Skip when better","Double dose","Share friend own"],"Take as prescribed"),("Habit streak mean?",["Do am every day","Do once","Never","Only Sunday"],"Do am every day"),("Better plate?",["Half vegetable","Full rice","Only meat","Soda"],"Half vegetable"),("Adult sleep?",["7-9 hours","3 hours","15 hours","None"],"7-9 hours"),("Malaria?",["Plasmodium","Bacteria","Virus","Fungus"],"Plasmodium")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
HABITS=[["Drink Water","2.5L"],["Waka / Exercise","7000 steps"],["Eat Vegetable","Half plate"],["Sleep Early","Before 11pm"],["No Soda","Water instead"],["Fruit Today","1 fruit"],["No Smoking / Alcohol","Protect body"]]
menu=st.sidebar.selectbox("Menu",["Dashboard","Medicine Reminder Tracker","Habit Streak Tracker","Weekly BIO Tracker","Daily BIO Score","Food Plate Checker","Sleep Checker","Exercise Checker","Water Checker","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v6.2 Medicine Reminder Tracker don land!")
    st.info("Daily Health Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Medicine","Reminder"); b.metric("Habit Streak","Fire"); c.metric("Weekly","Mon-Sun"); d.metric("Version","6.2")
    show_table(pd.DataFrame({"Feature":["Medicine Reminder Tracker","Habit Streak Tracker","Weekly BIO Tracker","Daily BIO Score"],"Use":["No skip dose","Daily habits","Week chart","One score"]}))
elif menu=="Medicine Reminder Tracker":
    st.header("Medicine Reminder Tracker")
    st.warning("BIO no replace doctor. Take medicine as doctor or pharmacist prescribe.")
    name=st.text_input("Name","My King")
    medicine=st.text_input("Medicine Name","Paracetamol")
    dose=st.text_input("Dose","1 tablet")
    times=st.selectbox("How Many Times Per Day",[1,2,3],index=2)
    total_tablets=st.number_input("Total Tablets You Get",1,500,21)
    taken_days=st.number_input("Days Wey You Don Take Am",0,365,2)
    st.subheader("Today Dose")
    labels=["Morning","Afternoon","Night"][:times]
    done=[st.checkbox(f"{label} dose don take",value=i<2) for i,label in enumerate(labels)]
    if st.button("Check Medicine Reminder"):
        score=sum(done); per_day=times
        total_days=total_tablets//per_day; remaining_days=max(0,total_days-taken_days)
        finish=datetime.date.today()+datetime.timedelta(days=remaining_days)
        result="GREEN" if score==times else "YELLOW" if score>=1 else "RED"
        a,b,c=st.columns(3); a.metric("Today Dose",f"{score}/{times}"); b.metric("Result",result); c.metric("Days Remaining",remaining_days)
        st.progress(score/times)
        if result=="GREEN": st.success(f"{name}: GREEN! All {medicine} dose complete today."); st.balloons()
        elif result=="YELLOW": st.warning(f"{name}: YELLOW. {times-score} dose remain today for {medicine}.")
        else: st.error(f"{name}: RED. No dose yet today, check your prescription time.")
        st.info(f"{medicine} {dose}, {times}x daily. Tablets go finish around {finish.strftime('%d %B %Y')} ({remaining_days} days remain).")
        show_table(pd.DataFrame([[labels[i],medicine,dose,"Yes" if done[i] else "No"] for i in range(times)],columns=["Time","Medicine","Dose","Done"]))
        msg=f"BIO Medicine Reminder {name}: {medicine} {dose} {times}x daily Today {score}/{times} {result} {remaining_days} days remain\nhttps://miracle-bio-app.streamlit.app/"
        st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg))
        st.download_button("Download Medicine Report",msg,"BIO_Medicine.txt")
elif menu=="Habit Streak Tracker":
    name=st.text_input("Name","My King"); streak=st.number_input("Current Streak Days",0,365,6)
    done=[st.checkbox(f"{h[0]} - {h[1]}",value=i<5) for i,h in enumerate(HABITS)]
    if st.button("Check Habit Streak"):
        score=sum(done); st.success(f"{name} {score}/7 Streak {streak+1 if score>=3 else 0} days")
        show_table(pd.DataFrame([[HABITS[i][0],"Yes" if done[i] else "No",HABITS[i][1]] for i in range(7)],columns=["Habit","Done","Target"]))
elif menu=="Weekly BIO Tracker":
    name=st.text_input("Name","My King"); defaults=[81,75,68,80,72,85,78]
    scores=[st.slider(f"{day} Score",0,100,defaults[i]) for i,day in enumerate(DAYS)]
    if st.button("Calculate Weekly Report"):
        average=round(sum(scores)/7); st.success(f"{name} Average {average}/100")
        df=pd.DataFrame({"Day":DAYS,"Score":scores}); show_table(df); st.bar_chart(df.set_index("Day")["Score"],sort=False)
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
    msg="BIO v6.2 Medicine Reminder\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","wetin be medicine rule")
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
    q=st.text_input("Topic","medicine adherence")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v6.2 Built in Nigeria, for the World")
