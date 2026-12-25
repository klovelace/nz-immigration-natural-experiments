"""Hand-coded ANZSCO skill level, major group and INZ sector for the 100 largest AEWV occupations."""
import pandas as pd, pathlib
H=pathlib.Path(__file__).resolve().parent; R=H.parents[1]
# sector: {occupation: (major group, skill level)}
C={
"Construction":{"Builder's Labourer":(8,5),"Carpenter":(3,3),"Painting Trades Worker":(3,3),"Scaffolder":(8,4),"Carpenter and Joiner":(3,3),"Electrician (General)":(3,3),"Metal Fabricator":(3,3),"Welder (First Class) (Aus) / Welder (NZ)":(3,3),"Fitter-Welder":(3,3),"Fitter (General)":(3,3),"Telecommunications Technician":(3,3),"Wall and Floor Tiler":(3,3),"Excavator Operator":(7,4),"Fibrous Plasterer":(3,3),"Electrical or Telecommunications Trades Assistant":(8,5),"Airconditioning and Refrigeration Mechanic":(3,3),"Steel Fixer":(8,4),"Earthmoving Plant Operator (General)":(7,4),"Solid Plasterer":(3,3),"Plumber (General)":(3,3),"Roof Tiler":(3,3),"Sheetmetal Trades Worker":(3,3),"Floor Finisher":(3,3),"Construction Project Manager":(1,1),"Civil Engineer":(2,1),"Bricklayer":(3,3),"Building Associate":(3,2),"Labourers nec":(8,5),"Metal Machinist (First Class)":(3,3),"Cabinetmaker":(3,3),"Electrical Linesworker (Aus) / Electrical Line Mechanic (NZ)":(3,3),"Handyperson":(8,5)},
"Hospitality":{"Chef":(3,2),"Cook":(3,4),"Cafe or Restaurant Manager":(1,2),"Fast Food Cook":(8,5),"Kitchenhand":(8,5),"Waiter":(4,4),"Commercial Housekeeper":(8,5),"Baker":(3,3),"Food Trades Assistants nec":(8,5),"Cafe Worker":(4,5),"Hospitality Workers nec":(4,5),"Hotel Service Manager":(4,3),"Hotel or Motel Manager":(1,2),"Accommodation and Hospitality Managers nec":(1,2),"Bar Attendant":(4,4),"Pastrycook's Assistant":(8,5)},
"Transportation and Logistics":{"Truck Driver (General)":(7,4),"Bus Driver":(7,4),"Delivery Driver":(7,4),"Courier":(7,4),"Storeperson":(7,4),"Motor Mechanic (General)":(3,3),"Diesel Motor Mechanic":(3,3),"Panelbeater":(3,3),"Vehicle Painter":(3,3),"Forklift Driver":(7,4)},
"Health Professional":{"Resident Medical Officer":(2,1),"Registered Nurse (Aged Care)":(2,1),"Registered Nurse (Medical)":(2,1),"Registered Nurse (Critical Care and Emergency)":(2,1),"Registered Nurse (Surgical)":(2,1),"Registered Nurse (Perioperative)":(2,1),"Physiotherapist":(2,1),"General Practitioner":(2,1)},
"Care Workforce":{"Personal Care Assistant":(4,4),"Aged or Disabled Carer":(4,4),"Nursing Support Worker":(4,4)},
"Service":{"Commercial Cleaner":(8,5),"Beauty Therapist":(4,4),"Hairdresser":(3,3),"Massage Therapist":(4,2),"Prison Officer":(4,4),"Car Detailer":(8,5),"Customer Service Manager":(1,2)},
"Retail":{"Retail Supervisor":(6,4),"Retail Manager (General)":(1,2),"Sales Assistant (General)":(6,5),"Hospitality, Retail and Service Managers nec":(1,2),"Butcher or Smallgoods Maker":(3,3)},
"Professional":{"External Auditor":(2,1),"Marketing Specialist":(2,1),"Sales and Marketing Manager":(1,1),"Mechanical Engineering Technician":(3,2),"Office Manager":(5,2),"Bookkeeper":(5,4),"Personal Assistant":(5,3),"Program or Project Administrator":(5,2),"Mechanical Engineer":(2,1),"Accountant (General)":(2,1),"Veterinarian":(2,1)},
"ICT":{"Software Engineer":(2,1),"Developer Programmer":(2,1),"ICT Support Technicians nec":(3,2)},
"Education":{"Early Childhood (Pre-primary School) Teacher":(2,1),"Secondary School Teacher":(2,1),"Primary School Teacher":(2,1)},
"Meat":{"Meat Process Worker":(8,4),"Slaughterer":(8,4),"Meat Boner and Slicer":(8,4)},
"Seafood":{"Seafood Process Worker":(8,5)},
"Dairy":{"Dairy Cattle Farm Worker":(8,5),"Dairy Cattle Farmer":(1,1)},
"Agriculture":{"Agricultural and Horticultural Mobile Plant Operator":(7,4),"Farm, Forestry and Garden Workers nec":(8,5)},
"Forestry":{"Forestry Worker":(8,5)},
"Horticulture and Viticulture":{"Winery Cellar Hand":(8,5),"Landscape Gardener":(3,3),"Nurseryperson":(3,3)},
"Tourism":{"Snowsport Instructor":(4,4)},
"MISC":{"Technicians and Trades Workers nec":(3,3),"Industrial Spraypainter":(7,4),"Electronic Equipment Trades Worker":(3,3),"Machine Operators nec":(7,4)}}
rows=[(o,s,m,k) for s,d in C.items() for o,(m,k) in d.items()]
x=pd.DataFrame(rows,columns=["occupation","sector","major","skill"])
a=pd.read_csv(R/"processed/aewv_by_occupation.csv"); a=a[(a.stage=="approved")&(a.location=="total")].set_index("occupation").applicants
miss=[o for o in x.occupation if o not in a.index]; assert not miss,miss; assert x.occupation.is_unique
x["approvals"]=x.occupation.map(a); x["covered"]=(x.skill>=4).astype(int)
ex=x.occupation.isin(["Personal Care Assistant","Aged or Disabled Carer","Nursing Support Worker","Truck Driver (General)","Bus Driver"])
x["covered_strict"]=x.covered*(~ex); x.sort_values("approvals",ascending=False).to_csv(H/"crosswalk.csv",index=False)
print(len(x),"occupations;",f"{x.approvals.sum()/a.sum():.1%} of approvals; covered {(x.approvals*x.covered).sum()/x.approvals.sum():.1%}")
print(x.groupby("sector").apply(lambda d:pd.Series(dict(n=d.approvals.sum(),cov=(d.approvals*d.covered).sum()/d.approvals.sum(),strict=(d.approvals*d.covered_strict).sum()/d.approvals.sum()))).round(2))
