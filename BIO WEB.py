import streamlit as st, urllib.parse, urllib.request, json, re, html, datetime
import pandas as pd
from collections import Counter
st.set_page_config(page_title="BIO v7.4", layout="wide")
st.title("BIO - Bio Intelligent Oracle")
st.write("Unveiling the Mystery of Life. Built in Nigeria, for the World")
def show_table(df):
    df=df.copy(); df.index=range(1,len(df)+1); df.index.name="No"; st.dataframe(df)
TIPS=["Goat need clean water daily.","Moringa leaf get protein.","No take drug anyhow.","Check BP weekly.","Plant when rain stable."]
def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"BIO/7.4"})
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
    fields="accession,protein_name,gene_names,organism_name,length,cc_function,sequence"
    data=get_json(f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(name+' AND organism_id:9606')}&format=json&size=1&fields={fields}")
    r=data["results"][0]; acc=r["primaryAccession"]; seq=r["sequence"]["value"]
    pname=r["proteinDescription"]["recommendedName"]["fullName"]["value"]; gene=r.get("genes",[{}])[0].get("geneName",{}).get("value","INS")
    st.success(f"{pname} | {acc} | {len(seq)} aa | Gene {gene}"); st.code(seq[:200])
    counts=Counter(seq); df=pd.DataFrame({"Amino Acid":list(counts.keys()),"Count":list(counts.values())})
    st.bar_chart(df.set_index("Amino Acid")["Count"],sort=False)
    st.download_button("Download FASTA",f">{acc} {pname}\n{seq}\n",acc+".fasta")
def bp_level(s,d): return "RED" if s>=140 or d>=90 else "YELLOW" if s>=130 or d>=85 else "GREEN"
ANIMALS={"Goat":["Capra aegagrus hircus","Grass, leaves, concentrate, clean water","PPR, worms, pneumonia","Deworm, vaccinate, dry house"],"Chicken":["Gallus gallus domesticus","Starter, grower, layer mash","Newcastle, coccidiosis","Vaccinate, clean litter"],"Catfish":["Clarias gariepinus","Floating feed by weight","Fungal, poor water","Change water, check oxygen"],"Cow":["Bos taurus","Grass, hay, concentrate, mineral","FMD, tick fever","Vaccinate, dip ticks"],"Tilapia":["Oreochromis niloticus","Fish feed, algae","Poor water quality","Stocking density control"]}
PLANTS={"Moringa":["Moringa oleifera","Leaf protein, vitamin A, iron","Sun, well drained soil","Harvest leaf every 6 weeks"],"Neem":["Azadirachta indica","Shade, natural pesticide","Sun, dry soil tolerate","Prune, no overwater"],"Maize":["Zea mays","Food, feed","Rain season, fertile soil","75cm x 25cm spacing"],"Cassava":["Manihot esculenta","Food, garri, starch","Well drained soil","100cm x 100cm, 9 to 12 months"],"Aloe Vera":["Aloe barbadensis","Skin gel, burn care","Sun, sandy soil","Small water"]}
DRUGS={"Paracetamol":["Pain, fever","Max 4000mg/day adult","Liver damage overdose"],"Metformin":["Diabetes","Doctor dose with food","Stomach upset"],"Artemether-Lumefantrine":["Malaria","ACT by weight 3 days","Dizziness"]}
GENES={"INS":["Insulin","Chromosome 11","Make insulin","Diabetes"],"HBB":["Hemoglobin Beta","Chromosome 11","Carry oxygen","Sickle cell"]}
CROPS={"Maize":["April to June","75cm x 25cm"],"Cassava":["March to October","100cm x 100cm"]}
FOODS={"Beans":9,"Egg":13,"Fish":22,"Moringa":9}
QUIZ=[("Goat scientific name?",["Capra aegagrus hircus","Bos taurus","Gallus gallus","Clarias"],"Capra aegagrus hircus"),("Moringa benefit?",["Protein vitamin","Poison","No use","Fat only"],"Protein vitamin"),("Paracetamol max?",["4000mg/day","10000mg","No limit","500/week"],"4000mg/day"),("INS gene?",["Insulin","Bone","Fat","Hair"],"Insulin"),("Catfish name?",["Clarias gariepinus","Tilapia","Cow","Goat"],"Clarias gariepinus")]
DAYS=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
def oracle(q):
    low=q.lower()
    animal=next((k for k in ANIMALS if k.lower() in low),None); plant=next((k for k in PLANTS if k.lower() in low),None)
    drug=next((k for k in DRUGS if k.lower() in low),None); gene=next((k for k in GENES if k.lower()==low.strip()),None)
    if animal: show_table(pd.DataFrame({"Item":["Animal","Scientific Name","Feed","Disease","Care"],"Result":[animal]+ANIMALS[animal]}))
    elif plant: show_table(pd.DataFrame({"Item":["Plant","Scientific Name","Use","Growing","Care"],"Result":[plant]+PLANTS[plant]}))
    elif drug: show_table(pd.DataFrame({"Item":["Drug","Use","Dose","Caution"],"Result":[drug]+DRUGS[drug]}))
    elif gene: show_table(pd.DataFrame({"Item":["Gene","Full Name","Location","Function","Disease"],"Result":[gene]+GENES[gene]}))
    elif "insulin" in low: show_protein("Insulin")
    elif "beans" in low: st.success("Beans Protein 9g")
    else: show_papers(q)
    st.balloons()
menu=st.sidebar.selectbox("Menu",["BIO Big Dashboard","Animal & Plant Intelligence","Medicine & Drug Intelligence","Gene & DNA Intelligence","Food Intelligence","Agriculture Intelligence","Protein Intelligence","BP Weekly Tracker","Weekly BIO Tracker","Genotype Checker","Share BIO","Ask BIO","Quiz","BMI Calculator","BP Checker","Compound","Papers","Feedback","About BIO"])
if menu=="BIO Big Dashboard":
    st.success("BIO v7.4 Animal & Plant don land!")
    st.info("Daily BIO Tip: "+TIPS[datetime.date.today().timetuple().tm_yday%len(TIPS)])
    a,b,c,d=st.columns(4); a.metric("Animal","Live"); b.metric("Plant","Live"); c.metric("Medicine","Drug"); d.metric("Version","7.4")
    a,b,c,d=st.columns(4); a.metric("Gene DNA","Live"); b.metric("Protein","UniProt"); c.metric("Agriculture","Crop"); d.metric("Food","Nutrition")
    show_table(pd.DataFrame({"Sector":["Animal","Plant","Medicine","Gene DNA","Protein","Agriculture"],"Status":["Live"]*6}))
    q=st.text_input("Search BIO Anything","Goat")
    if st.button("Search BIO"):
        try: oracle(q)
        except Exception as e: st.error(str(e))
elif menu=="Animal & Plant Intelligence":
    tool=st.selectbox("Tool",["Animal Checker","Plant Checker","Feed Calculator"])
    if tool=="Animal Checker":
        animal=st.selectbox("Animal",list(ANIMALS.keys()))
        if st.button("Check Animal"):
            st.success(animal+" - "+ANIMALS[animal][0])
            show_table(pd.DataFrame({"Item":["Animal","Scientific Name","Feed","Disease","Care"],"Result":[animal]+ANIMALS[animal]}))
            msg=f"BIO Animal {animal} {ANIMALS[animal][0]} Care: {ANIMALS[animal][3]}\nhttps://miracle-bio-app.streamlit.app/"
            st.code(msg); st.write("Share: https://wa.me/?text="+urllib.parse.quote(msg)); st.balloons()
    elif tool=="Plant Checker":
        plant=st.selectbox("Plant",list(PLANTS.keys()))
        if st.button("Check Plant"):
            st.success(plant+" - "+PLANTS[plant][0])
            show_table(pd.DataFrame({"Item":["Plant","Scientific Name","Use","Growing","Care"],"Result":[plant]+PLANTS[plant]}))
            st.balloons()
    else:
        animal=st.selectbox("Animal",["Goat","Chicken","Catfish"]); number=st.number_input("Number",1,10000,10)
        rate={"Goat":0.5,"Chicken":0.12,"Catfish":0.03}[animal]
        if st.button("Calculate Feed"): st.success(f"{number} {animal} need about {number*rate:.1f}kg feed/day")
elif menu=="Medicine & Drug Intelligence":
    drug=st.selectbox("Drug",list(DRUGS.keys()))
    if st.button("Check Drug"): show_table(pd.DataFrame({"Item":["Drug","Use","Dose","Caution"],"Result":[drug]+DRUGS[drug]}))
elif menu=="Gene & DNA Intelligence":
    gene=st.selectbox("Gene",list(GENES.keys()))
    if st.button("Check Gene"): show_table(pd.DataFrame({"Item":["Gene","Full Name","Location","Function","Disease"],"Result":[gene]+GENES[gene]}))
elif menu=="Food Intelligence":
    food=st.selectbox("Food",list(FOODS.keys()))
    if st.button("Check Food"): st.success(f"{food} Protein {FOODS[food]}g")
elif menu=="Agriculture Intelligence":
    crop=st.selectbox("Crop",list(CROPS.keys()))
    if st.button("Check Crop"): show_table(pd.DataFrame({"Item":["Crop","Season","Spacing"],"Result":[crop]+CROPS[crop]}))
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
    msg="BIO v7.4 Animal Plant Medicine Gene\nhttps://miracle-bio-app.streamlit.app/"; st.code(msg); st.write("https://wa.me/?text="+urllib.parse.quote(msg))
elif menu=="Ask BIO":
    q=st.text_input("Question","Goat")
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
    q=st.text_input("Topic","goat PPR Nigeria")
    if st.button("Search"): show_papers(q)
elif menu=="Feedback":
    name=st.text_input("Name","My King")
    if st.button("Submit Feedback"): st.success("Thank you "+name); st.balloons()
else: st.success("BIO v7.4 Animal Plant All Life Sectors")
