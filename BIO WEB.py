import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v7.5", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["No dump waste for gutter, flood go come.","Plant tree, cool environment.","Goat need clean water.","Check BP weekly.","Rain harvest save water."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/7.5"})
    with urllib.request.urlopen(req,timeout=25) as r: return json.loads(r.read().decode())
def clean(t): return re.sub(r"<[^>]+>","",html.unescape(t or "")).strip()
def show_compound(name):
    s=urllib.parse.quote(name.strip()); props="MolecularFormula,MolecularWeight,XLogP,TPSA,SMILES,IUPACName"
    p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/property/{props}/JSON")["PropertyTable"]["Properties"][0]
    cid=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{s}/cids/JSON")["IdentifierList"]["CID"][0]
    st.success(f"{name} CID {cid}"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/PNG")
    show_table(pd.DataFrame({"Item":list(p.keys()),"Value":[str(v) for v in p.values()]}))
def show_papers(q):
    for r in get_json(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={urllib.parse.quote(q)}&format=json&pageSize=10")["resultList"]["result"]:
        st.subheader(clean(r.get("title"))); st.write(clean(r.get("authorString")),r.get("pubYear",""))
def show_protein(name):
    fields="accession,protein_name,gene_names,organism_name,length,sequence"
    r=get_json(f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(name+' AND organism_id:9606')}&format=json&size=1&fields={fields}")["results"][0]
    acc=r["primaryAccession"]; seq=r["sequence"]["value"]; pname=r["proteinDescription"]["recommendedName"]["fullName"]["value"]
    st.success(f"{pname} | {acc} | {len(seq)} aa"); st.code(seq[:200])
    counts=Counter(seq); df=pd.DataFrame({"Amino Acid":list(counts.keys()),"Count":list(counts.values())})
    st.bar_chart(df.set_index("Amino Acid")["Count"],sort=False); st.download_button("Download FASTA",f">{acc}\n{seq}\n",acc+".fasta")
def bp_level(s,d): return "RED" if s>=140 or d>=90 else "YELLOW" if s>=130 or d>=85 else "GREEN"
ZONES={"North West":["Sahel Savannah","June to September","500-900mm","Millet, sorghum, groundnut","Drought, desertification"],"North East":["Sahel","June to September","400-800mm","Millet, cowpea","Drought, heat"],"North Central":["Guinea Savannah","April to October","1100-1500mm","Maize, yam, cassava, soy","Flood for river area"],"South West":["Rainforest","March to November","1500-2000mm","Cocoa, cassava, maize","Flood Lagos Ibadan"],"South East":["Rainforest","March to November","1800-2500mm","Oil palm, cassava, yam","Erosion"],"South South":["Mangrove Rainforest","February to December","2500-4000mm","Oil palm, rubber, fish","Flood, oil pollution"]}
CITIES={"Kaduna":"North West","Abuja":"North Central","Lagos":"South West","Kano":"North West","Enugu":"South East","Port Harcourt":"South South","Maiduguri":"North East","Jos":"North Central"}
ANIMALS={"Goat":["Capra aegagrus hircus","Grass leaves","PPR worms","Deworm vaccinate"],"Chicken":["Gallus gallus","Mash","Newcastle","Vaccinate"],"Catfish":["Clarias gariepinus","Floating feed","Poor water","Change water"]}
PLANTS={"Moringa":["Moringa oleifera","Protein vitamin","Sun"],"Neem":["Azadirachta indica","Pesticide shade","Sun dry"],"Maize":["Zea mays","Food","Rain season"]}
DRUGS={"Paracetamol":["Pain fever","Max 4000mg/day"],"Metformin":["Diabetes","Doctor dose"]}
GENES={"INS":["Insulin","Chromosome 11","Diabetes"],"HBB":["Hemoglobin Beta","Chromosome 11","Sickle cell"]}
FOODS={"Beans":9,"Egg":13,"Fish":22}
QUIZ=[("Kaduna zone?",["North West","South South","South East","North East"],"North West"),("Flood cause?",["Block gutter","Plant tree","Clean drain","Rain harvest"],"Block gutter"),("Goat name?",["Capra aegagrus hircus","Bos taurus","Clarias","Gallus"],"Capra aegagrus hircus"),("INS?",["Insulin","Bone","Fat","Hair"],"Insulin"),("Tree benefit?",["Cool air oxygen","Flood","Heat","Pollution"],"Cool air oxygen")]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
def oracle(q):
    low=q.lower(); city=next((k for k in CITIES if k.lower() in low),None); zone=next((k for k in ZONES if k.lower() in low),None)
    animal=next((k for k in ANIMALS if k.lower() in low),None); plant=next((k for k in PLANTS if k.lower() in low),None)
    if city:
        z=CITIES[city]; show_table(pd.DataFrame({"Item":["City","Zone","Vegetation","Rain Season","Rainfall","Best Crop","Risk"],"Result":[city,z]+ZONES[z]}))
    elif zone: show_table(pd.DataFrame({"Item":["Zone","Vegetation","Rain Season","Rainfall","Best Crop","Risk"],"Result":[zone]+ZONES[zone]}))
    elif animal: show_table(pd.DataFrame({"Item":["Animal","Scientific","Feed","Disease","Care"],"Result":[animal]+ANIMALS[animal]}))
    elif plant: show_table(pd.DataFrame({"Item":["Plant","Scientific","Use","Growing"],"Result":[plant]+PLANTS[plant]}))
    elif "flood" in low: st.warning("Flood: clear gutter, no build waterway, move valuables up, listen NIMET/NEMA")
    elif "insulin" in low: show_protein("Insulin")
    else: show_papers(q)
    st.balloons()
menu=st.sidebar.selectbox("Menu",["BIO Big Dashboard","Environment & Climate Intelligence","Animal & Plant Intelligence","Medicine & Drug Intelligence","Gene & DNA Intelligence","Food Intelligence","Protein Intelligence","BP Weekly Tracker","Weekly BIO Tracker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","Feedback","About BIO"])
if menu=="BIO Big Dashboard":
    st.success("BIO v7.5 Environment & Climate don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Environment","Live"); b.metric("Animal","Live"); c.metric("Plant","Live"); d.metric("Version","7.5")
    a,b,c,d=st.columns(4); a.metric("Medicine","Drug"); b.metric("Gene DNA","Live"); c.metric("Protein","UniProt"); d.metric("Food","Nutrition")
    show_table(pd.DataFrame({"Sector":["Environment","Animal","Plant","Medicine","Gene DNA","Protein"],"Status":["Live"]*6}))
    q=st.text_input("Search BIO Anything","Kaduna")
    if st.button("Search BIO"):
        try: oracle(q)
        except Exception as e: st.error(str(e))
elif menu=="Environment & Climate Intelligence":
    tool=st.selectbox("Tool",["City Climate Checker","Zone Checker","Flood Risk Checker","Carbon Footprint"])
    if tool=="City Climate Checker":
        city=st.selectbox("City",list(CITIES.keys()))
        if st.button("Check Climate"):
            z=CITIES[city]; st.success(city+" - "+z)
            show_table(pd.DataFrame({"Item":["City","Zone","Vegetation","Rain Season","Rainfall","Best Crop","Risk"],"Result":[city,z]+ZONES[z]}))
            msg=f"BIO Climate {city} {z} Rain {ZONES[z][1]} Crop {ZONES[z][3]}\nhttps://miracle-bio-app.streamlit.app/"
            st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg)); st.balloons()
    elif tool=="Zone Checker":
        zone=st.selectbox("Zone",list(ZONES.keys()))
        if st.button("Check Zone"): show_table(pd.DataFrame({"Item":["Zone","Vegetation","Rain Season","Rainfall","Best Crop","Risk"],"Result":[zone]+ZONES[zone]}))
    elif tool=="Flood Risk Checker":
        near=st.selectbox("Near river/gutter?",["No","Yes"]); blocked=st.selectbox("Gutter blocked?",["No","Yes"]); heavy=st.selectbox("Heavy rain?",["No","Yes"])
        if st.button("Check Flood Risk"):
            score=sum(x=="Yes" for x in [near,blocked,heavy]); risk=["GREEN Low","YELLOW Medium","RED High","RED Very High"][score]
            st.warning("Flood Risk: "+risk+" Clear gutter, prepare.")
    else:
        km=st.number_input("Car km/week",0,2000,100); gen=st.number_input("Generator hours/week",0,168,10)
        if st.button("Calculate Carbon"): st.success(f"About {km*0.2+gen*2:.0f}kg CO2/week. Plant tree, reduce gen.")
elif menu=="Animal & Plant Intelligence":
    animal=st.selectbox("Animal",list(ANIMALS.keys()))
    if st.button("Check Animal"): show_table(pd.DataFrame({"Item":["Animal","Scientific","Feed","Disease","Care"],"Result":[animal]+ANIMALS[animal]}))
elif menu=="Medicine & Drug Intelligence":
    drug=st.selectbox("Drug",list(DRUGS.keys()))
    if st.button("Check Drug"): show_table(pd.DataFrame({"Item":["Drug","Use","Dose"],"Result":[drug]+DRUGS[drug]}))
elif menu=="Gene & DNA Intelligence":
    gene=st.selectbox("Gene",list(GENES.keys()))
    if st.button("Check Gene"): show_table(pd.DataFrame({"Item":["Gene","Full Name","Location","Disease"],"Result":[gene]+GENES[gene]}))
elif menu=="Food Intelligence":
    food=st.selectbox("Food",list(FOODS.keys()))
    if st.button("Check Food"): st.success(f"{food} Protein {FOODS[food]}g")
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
    msg="BIO v7.5 Environment Animal Medicine Gene\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","Kaduna")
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
    q=st.text_input("Topic","climate change Nigeria agriculture")
    if st.button("Search"): show_papers(q)
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v7.5 Environment All Life Sectors")
