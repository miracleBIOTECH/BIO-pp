import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v6.9", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Plant when rain stable.","No dump waste for gutter.","Drink clean water.","Check BP weekly.","Protein na building block."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/6.9"})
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
def bp_level(s,d): return "RED" if s>=140 or d>=90 else "YELLOW" if s>=130 or d>=85 else "GREEN"
CROPS={"Maize":["April to June","75cm x 25cm","2 to 3 months","NPK + Urea","2 to 4 tonnes/hectare"],"Cassava":["March to October","100cm x 100cm","9 to 12 months","NPK low nitrogen","15 to 25 tonnes/hectare"],"Yam":["February to April","100cm x 100cm mound","7 to 9 months","NPK + organic manure","10 to 20 tonnes/hectare"],"Rice":["June to July","20cm x 20cm","3 to 4 months","NPK + Urea","3 to 5 tonnes/hectare"],"Tomato":["October to February","60cm x 45cm","2 to 3 months","NPK + calcium","15 to 30 tonnes/hectare"],"Beans":["July to August","60cm x 30cm","2 to 3 months","Low nitrogen","1 to 2 tonnes/hectare"]}
PESTS={"Maize Fall Armyworm":["Leaf holes, caterpillar","Neem, hand pick, approved insecticide"],"Cassava Mosaic":["Yellow mosaic leaf","Clean stem, remove infected plant"],"Tomato Leaf Curl":["Curl leaf, whitefly","Control whitefly, remove infected plant"]}
LIVESTOCK={"Goat":["PPR vaccine yearly","Grass, legume, concentrate"],"Chicken":["Newcastle, Gumboro","Starter, grower, layer feed"],"Cattle":["CBPP, FMD","Grass, hay, mineral lick"]}
RAIN={"North":["May to September","Short rain, plant early maize, millet, sorghum"],"Middle Belt":["April to October","Good for maize, yam, cassava, rice"],"South":["March to November","Long rain, cassava, plantain, oil palm, vegetables"]}
WASTE={"Plastic":["Recycle, reuse bottle, no burn","500 years"],"Food Waste":["Compost for farm manure","1 month"],"Paper":["Recycle, compost","2 to 5 months"],"Battery":["Hazardous, take to collection point","100 years"],"Glass":["Recycle, reuse","1 million years"]}
ANS={"bp":"140/90 na high BP.","protein":"Protein na building block.","insulin":"Insulin control blood sugar.","maize":"Plant maize April to June, 75cm x 25cm.","rain":"Middle Belt rain April to October.","water":"Safe water pH 6.5 to 8.5, clear, no smell.","flood":"Clear gutter, no build for waterway, move to high ground.","pollution":"AQI 0 to 50 GREEN good air."}
QUIZ=[("Safe water pH?",["6.5 to 8.5","1 to 2","12 to 14","0"],"6.5 to 8.5"),("Maize spacing?",["75cm x 25cm","10cm","2m","None"],"75cm x 25cm"),("Insulin work?",["Control blood sugar","Carry oxygen","Digest fat","Make bone"],"Control blood sugar"),("Plastic waste?",["Recycle","Burn for house","Throw gutter","Throw river"],"Recycle"),("High BP?",["140/90","90/60","100/70","110/75"],"140/90")]
PLANTS=[["Moringa oleifera","Moringa","Quercetin"],["Azadirachta indica","Neem","Azadirachtin"],["Curcuma longa","Turmeric","Curcumin"],["Hibiscus sabdariffa","Zobo","Cyanidin"]]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
menu=st.sidebar.selectbox("Menu",["Dashboard","Environment Intelligence","Agriculture Intelligence","Protein Intelligence","BP Weekly Tracker","Symptom Diary Tracker","Clinic Appointment Tracker","Weight & Waist Tracker","Medicine Reminder Tracker","Habit Streak Tracker","Weekly BIO Tracker","Daily BIO Score","Food Plate Checker","Sleep Checker","Exercise Checker","Water Checker","Mood Checker","Health Passport","Sugar Checker","Emergency Checker","Period Calculator","Malaria Checker","ORS Checker","MUAC Checker","Immunization Tracker","Pregnancy Calculator","Fever Checker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","African Plants","Feedback","About BIO"])
if menu=="Dashboard":
    st.success("BIO v6.9 Environment Intelligence don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Environment","Rain + Water"); b.metric("Agriculture","Crop"); c.metric("Protein","UniProt"); d.metric("Version","6.9")
    show_table(pd.DataFrame({"Sector":["Environment","Agriculture","Protein","Human Health"],"Status":["Live v6.9","Live","Live","Live"]}))
elif menu=="Environment Intelligence":
    st.header("Environment Intelligence")
    tool=st.selectbox("Environment Tool",["Weather & Rain Checker","Water Quality Checker","Air Pollution Checker","Waste & Recycling","Climate & Flood Checker"])
    if tool=="Weather & Rain Checker":
        region=st.selectbox("Region",list(RAIN.keys()),index=1); month=st.selectbox("Month",["January","February","March","April","May","June","July","August","September","October","November","December"],index=5)
        if st.button("Check Rain"):
            season,advice=RAIN[region]; st.success(f"{region}: Rain {season}")
            show_table(pd.DataFrame({"Item":["Region","Month","Rain Season","Farm Advice"],"Result":[region,month,season,advice]}))
            msg=f"BIO Environment {region} Rain {season} {advice}\nhttps://miracle-bio-app.streamlit.app/"
            st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg)); st.balloons()
    elif tool=="Water Quality Checker":
        ph=st.number_input("Water pH",3.0,10.0,7.0,step=0.1); clarity=st.selectbox("Clarity",["Clear","Small cloudy","Very dirty"]); smell=st.selectbox("Smell",["No smell","Small smell","Bad smell"])
        if st.button("Check Water Quality"):
            score=(40 if 6.5<=ph<=8.5 else 15)+(30 if clarity=="Clear" else 15 if clarity=="Small cloudy" else 0)+(30 if smell=="No smell" else 15 if smell=="Small smell" else 0)
            level="GREEN Safe" if score>=80 else "YELLOW Treat first" if score>=50 else "RED No drink"
            st.success(f"Water Score {score}/100 {level}")
            show_table(pd.DataFrame({"Item":["pH","Clarity","Smell","Score","Level","Advice"],"Result":[str(ph),clarity,smell,f"{score}/100",level,"Boil or filter before drink" if score<80 else "Water look safe, still store clean"]}))
    elif tool=="Air Pollution Checker":
        aqi=st.number_input("AQI",0,500,45)
        if st.button("Check Air"):
            level="GREEN Good" if aqi<=50 else "YELLOW Moderate" if aqi<=100 else "ORANGE Unhealthy small" if aqi<=150 else "RED Unhealthy"
            st.success(f"AQI {aqi} {level}")
            show_table(pd.DataFrame({"Item":["AQI","Level","Advice"],"Result":[str(aqi),level,"Normal activity" if aqi<=100 else "Reduce outdoor exercise, wear mask"]}))
    elif tool=="Waste & Recycling":
        waste=st.selectbox("Waste Type",list(WASTE.keys()))
        if st.button("Check Waste"):
            advice,decay=WASTE[waste]; st.success(waste)
            show_table(pd.DataFrame({"Item":["Waste","Advice","Decay Time"],"Result":[waste,advice,decay]}))
    else:
        area=st.selectbox("Area Type",["High ground","Low land","Near river","Blocked gutter area"]); rain=st.selectbox("Rain Level",["Small rain","Heavy rain","Very heavy rain"])
        if st.button("Check Flood Risk"):
            risk=20+(30 if area in ["Low land","Near river"] else 20 if area=="Blocked gutter area" else 0)+(30 if rain=="Very heavy rain" else 15 if rain=="Heavy rain" else 0)
            level="RED High risk" if risk>=70 else "YELLOW Medium risk" if risk>=45 else "GREEN Low risk"
            st.warning(f"Flood Risk {risk}/100 {level}")
            show_table(pd.DataFrame({"Item":["Area","Rain","Risk Score","Level","Advice"],"Result":[area,rain,f"{risk}/100",level,"Clear gutter, move valuables high, no waka for flood water"]}))
elif menu=="Agriculture Intelligence":
    tool=st.selectbox("Farm Tool",["Crop Checker","Soil Checker","Pest & Disease","Livestock Checker","Farm Calculator"])
    if tool=="Crop Checker":
        crop=st.selectbox("Crop",list(CROPS.keys()))
        if st.button("Check Crop"):
            s=CROPS[crop]; st.success(f"{crop}: {s[0]}")
            show_table(pd.DataFrame({"Item":["Crop","Planting Season","Spacing","Harvest Time","Fertilizer","Expected Yield"],"Result":[crop]+s}))
    elif tool=="Soil Checker":
        ph=st.number_input("Soil pH",3.0,10.0,6.5,step=0.1)
        if st.button("Check Soil"): st.success(f"pH {ph} {'GREEN Good' if 6<=ph<=7 else 'YELLOW/RED Manage'}")
    elif tool=="Pest & Disease":
        pest=st.selectbox("Pest",list(PESTS.keys()))
        if st.button("Check Pest"): show_table(pd.DataFrame({"Item":["Problem","Sign","Control"],"Result":[pest]+PESTS[pest]}))
    elif tool=="Livestock Checker":
        animal=st.selectbox("Animal",list(LIVESTOCK.keys()))
        if st.button("Check Livestock"): show_table(pd.DataFrame({"Item":["Animal","Vaccine","Feed"],"Result":[animal]+LIVESTOCK[animal]}))
    else:
        crop=st.selectbox("Crop",list(CROPS.keys())); hectares=st.number_input("Hectare",0.1,1000.0,1.0,step=0.5)
        cost=st.number_input("Cost per Hectare",0,10000000,300000,step=10000); price=st.number_input("Sale per Hectare",0,20000000,800000,step=10000)
        if st.button("Calculate Farm"): st.success(f"{crop} Profit N{int((price-cost)*hectares):,}")
elif menu=="Protein Intelligence":
    name=st.text_input("Protein Name","Insulin")
    if st.button("Search Protein"):
        try:
            r=uniprot(name); acc=r["primaryAccession"]; seq=r["sequence"]["value"]; length=r["sequence"]["length"]
            pname=r["proteinDescription"]["recommendedName"]["fullName"]["value"]; gene=r.get("genes",[{}])[0].get("geneName",{}).get("value","Not listed")
            func=next((c["texts"][0]["value"] for c in r.get("comments",[]) if c.get("commentType")=="FUNCTION"),"Not listed")
            st.success(f"{pname} | {acc} | {length} aa | Gene {gene}")
            show_table(pd.DataFrame({"Item":["Protein","Accession","Gene","Organism","Length","Function"],"Value":[pname,acc,gene,r["organism"]["scientificName"],str(length),func]}))
            counts=Counter(seq); df=pd.DataFrame({"Amino Acid":list(counts.keys()),"Count":list(counts.values())}); df["Percent"]=round(df["Count"]/length*100,1)
            show_table(df.sort_values("Count",ascending=False)); st.bar_chart(df.set_index("Amino Acid")["Count"],sort=False); st.code(seq[:200])
            st.download_button("Download FASTA",f">{acc} {pname}\n{seq}\n",acc+".fasta")
        except Exception as e: st.error("Protein no found. "+str(e))
elif menu=="BP Weekly Tracker":
    defaults=[(128,84),(125,82),(122,80),(124,81),(120,79),(118,78),(119,78)]; readings=[]
    for i,day in enumerate(DAYS):
        a,b=st.columns(2); readings.append((a.number_input(f"{day} Systolic",70,250,defaults[i][0]),b.number_input(f"{day} Diastolic",40,150,defaults[i][1])))
    if st.button("Check BP Weekly"):
        avg_s=round(sum(x[0] for x in readings)/7); avg_d=round(sum(x[1] for x in readings)/7)
        df=pd.DataFrame({"Day":DAYS,"Systolic":[s for s,d in readings]}); st.success(f"Average {avg_s}/{avg_d} {bp_level(avg_s,avg_d)}"); show_table(df); st.line_chart(df.set_index("Day")["Systolic"])
elif menu=="Symptom Diary Tracker":
    symptom=st.selectbox("Symptom",["Headache","Body Pain","Cough"]); scores=[st.slider(f"{day} Severity",0,10,[8,7,6,5,4,3,2][i]) for i,day in enumerate(DAYS)]
    if st.button("Check Symptom Diary"):
        df=pd.DataFrame({"Day":DAYS,"Severity":scores}); st.success(f"{symptom} {round(sum(scores)/7,1)}"); show_table(df); st.line_chart(df.set_index("Day")["Severity"])
elif menu=="Clinic Appointment Tracker":
    appt=st.date_input("Appointment",value=datetime.date.today()+datetime.timedelta(days=3))
    if st.button("Check Appointment"): st.success(f"{(appt-datetime.date.today()).days} days remain")
elif menu=="Weight & Waist Tracker":
    weights=[st.number_input(f"{day} Weight",30.0,250.0,[72.0,71.8,71.5,71.6,71.2,71.0,70.8][i],step=0.1) for i,day in enumerate(DAYS)]
    if st.button("Check Weight & Waist"):
        df=pd.DataFrame({"Day":DAYS,"Weight kg":weights}); show_table(df); st.line_chart(df.set_index("Day")["Weight kg"])
elif menu=="Medicine Reminder Tracker":
    done=[st.checkbox(x,value=i<2) for i,x in enumerate(["Morning","Afternoon","Night"])]
    if st.button("Check Medicine Reminder"): st.success(f"{sum(done)}/3")
elif menu=="Habit Streak Tracker":
    done=[st.checkbox(h,value=i<5) for i,h in enumerate(["Drink Water","Waka","Eat Vegetable","Sleep Early","No Soda","Fruit","No Smoking"])]
    if st.button("Check Habit Streak"): st.success(f"{sum(done)}/7")
elif menu=="Weekly BIO Tracker":
    scores=[st.slider(f"{day} Score",0,100,[81,75,68,80,72,85,78][i]) for i,day in enumerate(DAYS)]
    if st.button("Calculate Weekly Report"):
        df=pd.DataFrame({"Day":DAYS,"Score":scores}); st.success(f"Average {round(sum(scores)/7)}/100"); show_table(df); st.bar_chart(df.set_index("Day")["Score"],sort=False)
elif menu=="Daily BIO Score":
    sleep=st.number_input("Sleep",0.0,16.0,7.0,step=0.5); water=st.number_input("Water",0.0,6.0,1.5,step=0.5); steps=st.number_input("Steps",0,50000,7000)
    if st.button("Calculate Daily Score"): st.success(f"{sleep:g}h {water:g}L {steps} steps")
elif menu=="Food Plate Checker":
    main=st.selectbox("Food",["Rice","Beans","Swallow"])
    if st.button("Check Food Plate"): st.success(main)
elif menu=="Sleep Checker":
    bed=st.time_input("Sleep",value=datetime.time(23,0)); wake=st.time_input("Wake",value=datetime.time(6,0))
    if st.button("Check Sleep"):
        s=datetime.datetime.combine(datetime.date.today(),bed); e=datetime.datetime.combine(datetime.date.today(),wake)
        if e<=s: e+=datetime.timedelta(days=1)
        st.success(f"{(e-s).total_seconds()/3600:.1f} hours")
elif menu=="Exercise Checker":
    steps=st.number_input("Steps",0,50000,5000)
    if st.button("Check Exercise"): st.success(str(steps))
elif menu=="Water Checker":
    w=st.number_input("Weight",30.0,200.0,70.0)
    if st.button("Check Water"): st.success(f"{w*0.035:.1f}L")
elif menu=="Mood Checker":
    mood=st.slider("Mood",0,10,7)
    if st.button("Check Mood"): st.success(f"{mood}/10")
elif menu=="Health Passport":
    name=st.text_input("Name","My King"); g=st.selectbox("Genotype",["AA","AS","SS"]); b=st.selectbox("Blood",["O+","A+","B+","AB+"])
    if st.button("Create Health Passport"): show_table(pd.DataFrame({"Item":["Name","Genotype","Blood"],"Result":[name,g,b]}))
elif menu=="Sugar Checker":
    v=st.number_input("Sugar",40.0,600.0,90.0)
    if st.button("Check Sugar"): st.success(str(v))
elif menu=="Emergency Checker":
    p=st.selectbox("Emergency",["Convulsion","Burn","Snake bite","Chest pain"])
    if st.button("Check Emergency"): st.error(p+" Go Hospital")
elif menu=="Period Calculator":
    lmp=st.date_input("Last Period",value=datetime.date.today()-datetime.timedelta(days=14)); cycle=st.number_input("Cycle",21,40,28)
    if st.button("Calculate Period"): st.success(str(lmp+datetime.timedelta(days=int(cycle))))
elif menu=="Malaria Checker":
    t=st.number_input("Temp",30.0,45.0,38.5)
    if st.button("Check Malaria"): st.warning("Test first") if t>=38 else st.success("No fever")
elif menu=="ORS Checker":
    if st.button("Check ORS"): st.success("1 sachet + 1 litre")
elif menu=="MUAC Checker":
    m=st.number_input("MUAC",5.0,25.0,11.0,step=0.1)
    if st.button("Check MUAC"): st.success(str(m))
elif menu=="Immunization Tracker":
    if st.button("Check Immunization"): show_table(pd.DataFrame({"Age":["Birth","6 Weeks","9 Months"],"Vaccine":["BCG","Penta1","Measles"]}))
elif menu=="Pregnancy Calculator":
    lmp=st.date_input("LMP",value=datetime.date.today()-datetime.timedelta(days=84))
    if st.button("Calculate Due Date"): st.success(str(lmp+datetime.timedelta(days=280)))
elif menu=="Fever Checker":
    v=st.number_input("Temp",30.0,45.0,38.5)
    if st.button("Check Fever"): st.success(f"{v:.1f}C")
elif menu=="Genotype Checker":
    f=st.selectbox("Father",["AA","AS","SS"],index=1); m=st.selectbox("Mother",["AA","AS","SS"],index=1)
    if st.button("Check Genotype"):
        combos=["".join(sorted(a+b)) for a in f for b in m]
        show_table(pd.DataFrame({"Genotype":["AA","AS","SS"],"Chance %":[combos.count(g)*25 for g in ["AA","AS","SS"]]}))
elif menu=="Share BIO":
    msg="BIO v6.9 Environment + Agriculture + Protein + Health\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","safe water ph")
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
    s=st.number_input("Systolic",70,250,110); d=st.number_input("Diastolic",40,150,70)
    if st.button("Check BP"): st.success(f"{s}/{d} {bp_level(s,d)}")
elif menu=="Compound":
    name=st.text_input("Compound","Quercetin")
    if st.button("Search"): show_compound(name)
elif menu=="Papers":
    q=st.text_input("Topic","flood climate Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="African Plants": show_table(pd.DataFrame(PLANTS,columns=["Plant","Common","Compound"]))
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v6.9 Health + Protein + Agriculture + Environment. Built in Nigeria, for the World")
