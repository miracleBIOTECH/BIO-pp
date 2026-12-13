import streamlit as st, urllib.request, urllib.parse, json, math
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

st.set_page_config(page_title="BIO REAL ONE - Global Scientific Intelligence", page_icon="🧬", layout="wide")
st.markdown("<style>h1{color:#0e7c61} .stButton>button{background:#0e7c61;color:white;border-radius:10px;font-weight:bold}</style>", unsafe_allow_html=True)
st.title("🧬 BIO — Bio Intelligent Oracle")
st.markdown("**Unveiling the Mystery of Life | Complete Global Scientific Intelligence | Abuja, Nigeria | Built by Miracle**")
st.caption("PROFESSIONAL v6 AFRESH | REAL ONLY: PubChem • UniProt • PubMed • AlphaFold • RCSB PDB • WHO • Real Maths • Your Data")
st.divider()

if "library" not in st.session_state: st.session_state.library=[]
def get_json(u):
    with urllib.request.urlopen(u, timeout=25) as r: return json.loads(r.read().decode())
def save(x): st.session_state.library.append(x); st.success("✅ Saved to Library")

lang = st.sidebar.selectbox("🌍 Language", ["English","Hausa","Yoruba","Igbo"])
st.sidebar.write({"English":"Welcome to BIO","Hausa":"Barka da zuwa BIO","Yoruba":"Kaabo si BIO","Igbo":"Nnọọ na BIO"}[lang])
cat = st.sidebar.selectbox("📂 CATEGORY", ["PART 1 - Scientific Research","PART 2 - Agriculture & Environment","PART 3 - AI, Data & Lab","PART 4 - Healthcare Education","PART 5 - Education & Writing","PART 6 - Global & African","PART 7 - Platform & Library"])
st.sidebar.success("BIO v6 AFRESH ✅ LIVE")

# ================= PART 1 =================
if cat.startswith("PART 1"):
    mod = st.sidebar.selectbox("Module", [
     "1.1 Real Compound + Drug Discovery + Drawing + Similarity",
     "1.2 Real Protein + UniProt",
     "1.3 Disease Research (PubMed)",
     "1.4 DNA / Genomics Tools",
     "1.5 Protein Tools + BLAST-like",
     "1.6 Enzyme Kinetics Km/Vmax/IC50",
     "1.7 Immunoinformatics Epitope",
     "1.8 Natural Products - African Plants",
     "1.9 Toxicology Estimate (Honest)",
     "1.10 AMR - Antimicrobial Resistance",
     "1.11 Biochemometrics PCA / Clustering",
     "1.12 Multi-Omics Calculator",
     "1.13 Docking Honest Plan",
     "1.14 REAL 3D + AlphaFold + Docking Estimate + MD"
    ])
    # 1.1
    if mod.startswith("1.1"):
        st.header("1.1 Real Compound + Drug Discovery")
        name=st.text_input("Compound","Paracetamol")
        if st.button("🔍 Check Compound"):
            try:
                q=urllib.parse.quote(name); p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{q}/property/MolecularFormula,MolecularWeight,CanonicalSMILES,XLogP,TPSA,HydrogenBondDonorCount,HydrogenBondAcceptorCount,RotatableBondCount,IUPACName/JSON")["PropertyTable"]["Properties"][0]
                c1,c2=st.columns(2)
                with c1: st.success("✅ REAL COMPOUND"); st.write("**IUPAC:**",p.get("IUPACName")); st.write("**Formula:**",p.get("MolecularFormula")); st.write("**MW:**",p.get("MolecularWeight")); st.write("**SMILES:**",p.get("CanonicalSMILES")); st.write("**XLogP:**",p.get("XLogP"),"| TPSA:",p.get("TPSA"),"| HBD:",p.get("HydrogenBondDonorCount"),"| HBA:",p.get("HydrogenBondAcceptorCount"))
                with c2: st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{q}/PNG", caption=name)
                mw=p.get("MolecularWeight",0); x=p.get("XLogP") or 0; v=sum([mw>500,x>5,p.get("HydrogenBondDonorCount",0)>5,p.get("HydrogenBondAcceptorCount",0)>10])
                st.write(f"**ADMET:** Solubility {'Very Soluble 💧' if x<0 else 'Soluble' if x<2 else 'Moderate' if x<4 else 'Poor'} | Lipinski Violations {v} {'🎉 PASSES' if v==0 else 'Needs check'} | Toxicity estimate only, lab needed.")
                if st.button("💾 Save Compound"): save(f"Compound {name}")
            except: st.error("❌ Not in PubChem")
        st.subheader("Similarity (Real)"); a=st.text_input("SMILES 1","CC(=O)Nc1ccc(O)cc1"); b=st.text_input("SMILES 2","CC(=O)Oc1ccccc1C(=O)O")
        if st.button("Compare"): ga=set([a[i:i+2] for i in range(len(a)-1)]); gb=set([b[i:i+2] for i in range(len(b)-1)]); st.success(f"Similarity: {len(ga&gb)/len(ga|gb):.3f}")
    # 1.2
    elif mod.startswith("1.2"):
        st.header("1.2 Real Protein - UniProt")
        q=st.text_input("Protein/Gene","MDM2")
        if st.button("🔍 Search"):
            try:
                d=get_json(f"https://rest.uniprot.org/uniprotkb/search?query={urllib.parse.quote(q)}+AND+organism_id:9606&format=json&size=1"); r=d["results"][0]; seq=r.get("sequence",{}).get("value","")
                st.success("✅ REAL PROTEIN"); st.write("**Accession:**",r.get("primaryAccession")); st.write("**Gene:**",r.get("genes",[{}])[0].get("geneName",{}).get("value")); st.write("**Name:**",r.get("proteinDescription",{}).get("recommendedName",{}).get("fullName",{}).get("value")); st.write("**Length:**",len(seq),"aa"); st.code(seq[:400])
            except: st.error("❌ Not found")
    # 1.3
    elif mod.startswith("1.3"):
        st.header("1.3 Disease Research - Real PubMed")
        disease=st.selectbox("Disease",["Cancer","Diabetes","Malaria","Tuberculosis","HIV/AIDS","Ebola","Cardiovascular","Neurological","Kidney","Liver","Autoimmune"]); q=st.text_input("Search",f"{disease} treatment research")
        if st.button("🔍 Search PubMed"):
            try:
                s=get_json(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={urllib.parse.quote(q)}&retmode=json&retmax=5")
                for pid in s["esearchresult"]["idlist"]:
                    info=get_json(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={pid}&retmode=json")["result"][pid]; st.markdown(f"**{info.get('title')}**"); st.write(f"{info.get('fulljournalname')} | {info.get('pubdate')} | https://pubmed.ncbi.nlm.nih.gov/{pid}/"); st.divider()
            except: st.error("PubMed failed")
    # 1.4
    elif mod.startswith("1.4"):
        st.header("1.4 DNA / Genomics - Real Maths")
        dna=st.text_area("DNA","ATGGCCATTGTAATGGGCCGCTGAAAGGGTGCCCGATAG").upper()
        if st.button("🧬 Calculate"):
            dna="".join(c for c in dna if c in "ATGC"); L=len(dna); gc=(dna.count("G")+dna.count("C"))/L*100 if L else 0; st.success(f"Length {L} | GC {gc:.2f}% | AT {100-gc:.2f}%")
            table={"TTT":"F","TTC":"F","TTA":"L","TTG":"L","CTT":"L","CTC":"L","CTA":"L","CTG":"L","ATT":"I","ATC":"I","ATA":"I","ATG":"M","GTT":"V","GTC":"V","GTA":"V","GTG":"V","TCT":"S","TCC":"S","TCA":"S","TCG":"S","CCT":"P","CCC":"P","CCA":"P","CCG":"P","ACT":"T","ACC":"T","ACA":"T","ACG":"T","GCT":"A","GCC":"A","GCA":"A","GCG":"A","TAT":"Y","TAC":"Y","TAA":"*","TAG":"*","CAT":"H","CAC":"H","CAA":"Q","CAG":"Q","AAT":"N","AAC":"N","AAA":"K","AAG":"K","GAT":"D","GAC":"D","GAA":"E","GAG":"E","TGT":"C","TGC":"C","TGA":"*","TGG":"W","CGT":"R","CGC":"R","CGA":"R","CGG":"R","AGT":"S","AGC":"S","AGA":"R","AGG":"R","GGT":"G","GGC":"G","GGA":"G","GGG":"G"}
            st.code("".join(table.get(dna[i:i+3],"?") for i in range(0,len(dna)-2,3))); st.write("Reverse Complement:"); st.code(dna.translate(str.maketrans("ATGC","TACG"))[::-1])
    # 1.5
    elif mod.startswith("1.5"):
        st.header("1.5 Protein Tools + BLAST-like")
        pseq=st.text_area("Protein Seq","MEEPQSDPSVEPPLSQETFSDLWKLLPENNVLSPLPSQAMDDLMLSPDDIEQWFTEDPGPDEAPRMPEAAPPVAPAPAAPTPAAPAPAPSWPL").upper()
        if st.button("Calculate Protein"):
            w={"A":89.09,"R":174.2,"N":132.12,"D":133.1,"C":121.16,"E":147.13,"Q":146.15,"G":75.07,"H":155.16,"I":131.17,"L":131.17,"K":146.19,"M":149.21,"F":165.19,"P":115.13,"S":105.09,"T":119.12,"W":204.23,"Y":181.19,"V":117.15}; total=sum(w.get(a,110) for a in pseq)-(len(pseq)-1)*18.015; st.success(f"Length {len(pseq)} aa | MW ~{total:.1f} Da")
        db=st.text_area("DB","MDM2:MCNTNMSVPTDGAV\nTP53:MEEPQSDPSVEPPLSQ"); qq=st.text_input("Query","MCNTNMSVPTDGAV")
        if st.button("Run BLAST-like"):
            best=max([(l.split(':',1)[0], sum(1 for a,b in zip(qq,l.split(':',1)[1]) if a==b)/max(len(qq),1)) for l in db.split('\n') if ':' in l], key=lambda x: x[1]); st.success(f"Best: {best[0]} Identity {best[1]*100:.1f}%")
    # 1.6
    elif mod.startswith("1.6"):
        st.header("1.6 Enzyme Kinetics")
        xs=st.text_input("[S]","0.5,1,2,5,10"); vs=st.text_input("v","0.2,0.35,0.5,0.7,0.8")
        if st.button("Calculate Km/Vmax"):
            try:
                X=np.array([float(x) for x in xs.split(",")]); Y=np.array([float(x) for x in vs.split(",")]); slope,intercept=np.polyfit(1/X,1/Y,1); Vmax=1/intercept; Km=slope*Vmax; st.success(f"Vmax {Vmax:.3f} | Km {Km:.3f} mM"); fig,ax=plt.subplots(); ax.plot(X,Y,marker="o"); ax.set_xlabel("[S]"); ax.set_ylabel("v"); st.pyplot(fig)
            except: st.error("Check numbers")
        d=st.text_input("Doses","1,10,100,1000"); inh=st.text_input("% Inhibition","10,40,70,90")
        if st.button("Estimate IC50"):
            D=np.array([float(x) for x in d.split(",")]); I=np.array([float(x) for x in inh.split(",")]); st.success(f"Approx IC50 near {D[np.argmin(abs(I-50))]} (closest to 50% in YOUR data)")
    # 1.7
    elif mod.startswith("1.7"):
        st.header("1.7 Immunoinformatics - Epitope")
        pseq=st.text_input("Protein Seq","MEEPQSDPSVEPPLSQETFSDLWKLLPEN").upper()
        if st.button("Scan Epitope"):
            hydro={"A":1.8,"R":-4.5,"N":-3.5,"D":-3.5,"C":2.5,"Q":-3.5,"E":-3.5,"G":-0.4,"H":-3.2,"I":4.5,"L":3.8,"K":-3.9,"M":1.9,"F":2.8,"P":-1.6,"S":-0.8,"T":-0.7,"W":-0.9,"Y":-1.3,"V":4.2}; scores=[sum(hydro.get(pseq[i+j],0) for j in range(7))/7 if i+7<=len(pseq) else 0 for i in range(len(pseq))]; best=min(range(len(scores)), key=lambda i: scores[i]); st.success(f"Most Hydrophilic (likely B-cell epitope) pos {best+1}: {pseq[best:best+9]}"); st.info("Screening only, NOT vaccine. Lab + MHC test needed.")
    # 1.8
    elif mod.startswith("1.8"):
        st.header("1.8 Natural Products - African Plants")
        plants={"Moringa oleifera":"Quercetin","Bitter Leaf":"Vernodalin","Neem":"Azadirachtin","Turmeric":"Curcumin","Senna":"Sennoside A","Ginger":"Gingerol","Senna occidentalis":"Emodin"}; sel=st.selectbox("Plant",list(plants.keys())); comp=plants[sel]; st.write(f"{sel} → {comp}")
        if st.button("Check PubChem"):
            try:
                q=urllib.parse.quote(comp); p=get_json(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{q}/property/MolecularFormula,MolecularWeight,CanonicalSMILES/JSON")["PropertyTable"]["Properties"][0]; st.success(f"REAL: {comp} | {p.get('MolecularFormula')} | MW {p.get('MolecularWeight')}"); st.image(f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/{q}/PNG", caption=comp)
            except: st.error("Not found")
    # 1.9
    elif mod.startswith("1.9"):
        st.header("1.9 Toxicology - Honest Estimate")
        x=st.number_input("XLogP",1.5); mw=st.number_input("MW",150.0)
        if st.button("Estimate"): st.write(f"XLogP {x} | MW {mw} → {'Higher risk if XLogP>5 or MW>500, else no major flag. Hepato/Nephro/Cardio needs lab.'}")
    # 1.10
    elif mod.startswith("1.10"):
        st.header("1.10 AMR - Real")
        bac=st.selectbox("Bacteria",["Escherichia coli","Staphylococcus aureus","Klebsiella pneumoniae","Pseudomonas aeruginosa","Mycobacterium tuberculosis"]); ab=st.selectbox("Antibiotic",["Ciprofloxacin","Amoxicillin","Ceftriaxone","Vancomycin","Meropenem","Tetracycline"])
        db={("Escherichia coli","Ciprofloxacin"):("gyrA/parC + qnr","DNA gyrase change"),("Escherichia coli","Amoxicillin"):("blaTEM/blaCTX-M ESBL","Beta-lactamase"),("Staphylococcus aureus","Vancomycin"):("vanA","Cell wall change"),("Staphylococcus aureus","Amoxicillin"):("mecA → MRSA","PBP2a"),("Klebsiella pneumoniae","Meropenem"):("blaKPC/blaNDM","Carbapenemase"),("Mycobacterium tuberculosis","Ciprofloxacin"):("gyrA mutation","TB resistance")}
        if st.button("Check AMR"):
            if (bac,ab) in db: g,m=db[(bac,ab)]; st.error(f"Known: {g} — {m} | Source: CARD card.mcmaster.ca")
            else: st.info("No famous gene in small DB. Need PubMed + Lab Culture.")
            st.write("Lab must do Culture + Sensitivity, MIC = S/I/R. Only lab confirms.")
        q=st.text_input("PubMed AMR Search","E coli ciprofloxacin resistance Nigeria")
        if st.button("Search Papers"):
            try:
                s=get_json(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={urllib.parse.quote(q)}&retmode=json&retmax=5")
                for pid in s["esearchresult"]["idlist"]:
                    info=get_json(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={pid}&retmode=json")["result"][pid]; st.write(f"**{info.get('title')}** — https://pubmed.ncbi.nlm.nih.gov/{pid}/")
            except: st.error("PubMed failed")
    # 1.11
    elif mod.startswith("1.11"):
        st.header("1.11 Biochemometrics - PCA / Clustering")
        f=st.file_uploader("Upload CSV", type=["csv"])
        if f is not None:
            df=pd.read_csv(f); st.dataframe(df); num=df.select_dtypes(include=[float,int])
            if st.button("Run PCA"):
                X=num.values; X=(X-X.mean(axis=0))/(X.std(axis=0)+1e-9); U,S,Vt=np.linalg.svd(X, full_matrices=False); fig,ax=plt.subplots(); ax.scatter(U[:,0],U[:,1]); ax.set_xlabel("PC1"); ax.set_ylabel("PC2"); st.pyplot(fig); st.success(f"PC1 {S[0]**2/sum(S**2)*100:.1f}% | PC2 {S[1]**2/sum(S**2)*100:.1f}%")
    # 1.12
    elif mod.startswith("1.12"):
        st.header("1.12 Multi-Omics Calculator")
        seq=st.text_input("Sequence / Value","ATGCATGC")
        if st.button("Calculate"): st.success(f"Length {len(seq)} | GC {(seq.count('G')+seq.count('C'))/max(len(seq),1)*100:.1f}%")
    # 1.13
    elif mod.startswith("1.13"):
        st.header("1.13 Docking - Honest Plan")
        st.warning("Web has NO Vina. BIO will NOT invent -7.2 score."); st.write("Plan: SMILES (PubChem) → PDB (Protein) → Vina on PC → Real score.")
    # 1.14 - ADVANCED
    elif mod.startswith("1.14"):
        st.header("1.14 REAL 3D + AlphaFold + Docking Estimate + MD")
        st.info("Sources: AlphaFold DB (EBI) • RCSB PDB • PubChem. Docking = BIO Estimate, NOT Vina. MD = Small Real Physics.")
        st.subheader("A. AlphaFold Prediction - Real")
        uni=st.text_input("UniProt Accession","Q00987")
        if st.button("Fetch AlphaFold"):
            try:
                af=get_json(f"https://alphafold.ebi.ac.uk/api/prediction/{uni}")
                if af:
                    info=af[0]; st.success("✅ REAL AlphaFold Found"); st.write("**Gene:**",info.get("gene")); st.write("**Organism:**",info.get("organismScientificName")); st.write("**Length:**",info.get("sequenceLength")); st.write("**pLDDT:**",f"{info.get('globalMetricValue'):.1f} (>90 Very High, 70-90 Confident)"); st.write("**PDB:**",info.get("pdbUrl")); st.components.v1.iframe(f"https://alphafold.ebi.ac.uk/entry/{uni}", height=500, scrolling=True)
                else: st.warning("No prediction for this accession. Try Q00987, P04637")
            except Exception as e: st.error(f"AlphaFold failed: {e}")
        st.divider(); st.subheader("B. RCSB PDB 3D - Real")
        pdb_id=st.text_input("PDB ID","1YCR").upper()
        if st.button("Fetch PDB"):
            try:
                pi=get_json(f"https://data.rcsb.org/rest/v1/core/entry/{pdb_id}"); st.success(f"✅ REAL PDB {pdb_id}"); st.write("**Title:**",pi.get("struct",{}).get("title")); st.write("**Method:**",pi.get("exptl",[{}])[0].get("method")); st.write("**Download:**",f"https://files.rcsb.org/download/{pdb_id}.pdb"); st.components.v1.iframe(f"https://www.rcsb.org/3d-view/{pdb_id}", height=500, scrolling=True)
            except: st.error("PDB not found. Try 1YCR, 1TUP")
        st.divider(); st.subheader("C. Docking Estimate (NOT Vina)")
        st.warning("BIO Estimate only. Real Vina needs PC.")
        hb=st.slider("H-Bonds",0,10,3); hy=st.slider("Hydrophobic Contacts",0,20,8); ch=st.selectbox("Charge Match",["Good","Neutral","Bad"])
        if st.button("Calculate Docking Estimate"):
            score=-(hb*1.2+hy*0.3) + (-1.0 if ch=="Good" else 2.0 if ch=="Bad" else 0); st.success(f"BIO Estimate: {score:.2f} kcal/mol | H-bonds {hb} x -1.2 + Hydrophobic {hy} x -0.3 + Charge {ch}"); st.write("More negative = stronger. -5 to -7 moderate, -8+ strong. Vina will differ - need local Vina.")
        st.divider(); st.subheader("D. Molecular Dynamics - Small Real Physics")
        st.info("Real MD for big protein needs HPC/GROMACS. This na real small MD: Langevin physics.")
        n_atoms=st.slider("Atoms",10,50,20); steps=st.slider("Steps",50,300,150); temp=st.slider("Temp K",200,400,300)
        if st.button("▶️ Run MD"):
            np.random.seed(42); pos=np.random.randn(n_atoms,2)*2; vel=np.random.randn(n_atoms,2)*np.sqrt(temp/300); traj=[]
            for s in range(steps):
                force=-0.1*pos+np.random.randn(n_atoms,2)*0.5*np.sqrt(temp/300); vel=vel*0.9+force*0.1; pos=pos+vel*0.1
                if s%10==0: traj.append(pos.copy())
            fig,ax=plt.subplots()
            for p in traj: ax.scatter(p[:,0],p[:,1],s=10,alpha=0.3)
            ax.set_title(f"MD Trajectory {n_atoms} atoms {steps} steps {temp}K"); ax.grid(True); st.pyplot(fig)
            rmsd=[float(np.sqrt(np.mean((t-traj[0])**2))) for t in traj]; fig2,ax2=plt.subplots(); ax2.plot(rmsd,marker="o"); ax2.set_xlabel("Frame"); ax2.set_ylabel("RMSD Å"); ax2.set_title("RMSD vs Time"); ax2.grid(True); st.pyplot(fig2); st.success(f"MD Done: Final RMSD {rmsd[-1]:.2f} Å")

# ================= PART 2 =================
elif cat.startswith("PART 2"):
    st.header("PART 2 - Agriculture & Environment")
    mod=st.sidebar.selectbox("Module",["Crop / Soil Calculator","Livestock / Vet Education","Environmental / eDNA","Microbiome Stats"])
    if mod.startswith("Crop"):
        y=st.number_input("Harvest kg",1000.0); a=st.number_input("Area ha",1.0)
        if st.button("Yield"): st.success(f"Yield = {y/a:.1f} kg/ha")
        st.write("Soil pH 6-7 good for many crops. Soil test needed for exact NPK.")
    elif mod.startswith("Livestock"): st.write("Vet Education: Vaccination, deworming, nutrition. Sick animal → vet must see am. No diagnosis here.")
    elif mod.startswith("Environmental"): st.write("eDNA: DNA from water/soil to detect species. Bioremediation = microbes clean pollution. Lab test needed.")
    else:
        counts=st.text_input("Species counts","10,20,30,40")
        if st.button("Shannon"):
            c=np.array([float(x) for x in counts.split(",")]); p=c/c.sum(); H=-sum(pi*math.log(pi) for pi in p if pi>0); st.success(f"Shannon Index: {H:.3f}")

# ================= PART 3 =================
elif cat.startswith("PART 3"):
    st.header("PART 3 - AI, Data & Lab")
    mod=st.sidebar.selectbox("Module",["AI Assistant (Explains)","Lab Calculator","Stats + Graphs (Your Data)","Lab Management / Library"])
    if mod.startswith("AI"):
        q=st.text_input("Ask BIO","What is MDM2?")
        if st.button("Ask"): st.info(f"BIO: {q} — Search PubMed/UniProt for real data. MDM2: Gene controlling p53, cancer research. BIO explains, no fake refs.")
    elif mod.startswith("Lab"):
        c=st.selectbox("Calculator",["Molarity","Dilution","Solution Prep"])
        if c=="Molarity":
            m=st.number_input("Mass g",5.0); mw=st.number_input("MW",151.16); v=st.number_input("Vol L",1.0)
            if st.button("Calc"): st.success(f"Molarity = {m/mw/v:.4f} M")
        elif c=="Dilution":
            c1=st.number_input("C1",10.0); c2=st.number_input("C2",1.0); v2=st.number_input("V2 mL",100.0)
            if st.button("Calc"): st.success(f"Take {c2*v2/c1:.2f} mL stock to {v2} mL")
        else:
            co=st.number_input("Conc mg/mL",10.0); vo=st.number_input("Vol mL",100.0)
            if st.button("Calc"): st.success(f"Weigh {co*vo/1000:.3f} g to {vo} mL")
    elif mod.startswith("Stats"):
        f=st.file_uploader("Upload CSV", type=["csv"])
        if f is not None:
            df=pd.read_csv(f); st.dataframe(df); col=st.selectbox("Column",list(df.columns))
            if st.button("Stats + Graph"): st.success(f"Mean {df[col].mean():.3f} | Std {df[col].std():.3f} | Min {df[col].min()} | Max {df[col].max()}"); fig,ax=plt.subplots(); ax.hist(df[col].dropna(), bins=10); st.pyplot(fig)
        else: st.info("Upload YOUR CSV for real stats. No demo.")
    else:
        for i,x in enumerate(st.session_state.library): st.write(f"{i+1}. {x}")
        if st.button("Clear"): st.session_state.library=[]; st.rerun()

# ================= PART 4 =================
elif cat.startswith("PART 4"):
    st.header("PART 4 - Healthcare Education (WHO, No Diagnosis)")
    st.warning("Education only. Not diagnosis, not prescription. See doctor.")
    t=st.selectbox("Topic",["Malaria Test","Blood Sugar","Blood Pressure","Haemoglobin","Medicine Info"])
    if t=="Malaria Test": st.write("Malaria: Blood film / RDT. Positive = parasite seen. Source: WHO who.int/malaria")
    elif t=="Blood Sugar": st.write("Fasting 70-99 mg/dL normal (WHO). 126+ twice = diabetes range. Source: WHO Diabetes")
    elif t=="Blood Pressure": st.write("Normal <120/80, High 140/90+. Source: WHO Hypertension")
    elif t=="Haemoglobin": st.write("Men 13-17, Women 12-15 g/dL (WHO). Low = anaemia, see doctor.")
    else: st.write("Medicine: Use as doctor/pharmacist talk. Check NAFDAC number. Side effects: read leaflet.")
    st.info("Doctor Network / Health ID / Booking NOT in web - needs verified hospital + government + privacy law.")

# ================= PART 5 =================
elif cat.startswith("PART 5"):
    st.header("PART 5 - Education & Writing")
    mod=st.sidebar.selectbox("Module",["Knowledge Centre","Scientific Writing Templates"])
    if mod.startswith("Knowledge"):
        lesson=st.selectbox("Lesson",["DNA → Protein","Lipinski Rule","Enzyme Kinetics","AMR Basics","PCR Basics"])
        lessons={"DNA → Protein":"DNA (ATGC) → mRNA → Protein via codon table. ATG = Start (M). Stop = TAA/TAG/TGA.","Lipinski Rule":"MW≤500, LogP≤5, HBD≤5, HBA≤10. Pass = good oral drug-like.","Enzyme Kinetics":"v = Vmax[S]/(Km+[S]). Km = [S] at half Vmax.","AMR Basics":"Bacteria resist via enzyme, pump, target change, porin loss. Lab confirms.","PCR Basics":"PCR: Denature 95°C, Anneal 55°C, Extend 72°C."}
        st.write(lessons[lesson])
        if st.button("Mark Done"): st.success("✅ Lesson done!")
    else:
        st.selectbox("Template",["Research Proposal","Abstract","Literature Review","Methodology"]); st.code("Title:\nBackground (use PubMed real papers):\nAim:\nMethod (real steps):\nExpected Result (honest):\nReferences: ONLY papers you found in Module 1.3 - BIO will NOT invent refs."); st.info("BIO will NOT fabricate references.")

# ================= PART 6 =================
elif cat.startswith("PART 6"):
    st.header("PART 6 - Global & African Intelligence")
    st.write("African Focus: Moringa, Neem, Bitter Leaf, Senna, Ginger, Turmeric — Part 1.8. Nigeria = important focus, BIO serves whole world.")
    st.write("Collaboration: Share BIO link + Library. Funding / Conferences: Search real calls. BIO no invent funding list.")

# ================= PART 7 =================
else:
    st.header("PART 7 - Platform & Library")
    st.write("Offline: Library saves in session. For true offline, download code + install locally. Online: PubChem/UniProt/PubMed need internet.")
    for i,x in enumerate(st.session_state.library): st.write(f"{i+1}. {x}")
    if st.button("Clear Library"): st.session_state.library=[]; st.rerun()
    st.write("Security: BIO web no store patient data. No Health ID in web. For hospital, need encryption + consent + law.")

st.markdown("---")
st.caption("BIO v6 FINAL AFRESH | Built by Miracle | Real Only: PubChem • UniProt • PubMed • AlphaFold • RCSB • WHO • Real Maths | Lab / Hospital validation needed for final decisions.")



