import  pandas
import os

import matplotlib.pyplot as plt
import sqlite3
collateral_raw=pandas.read_csv(r"C:\Users\Lenovo\Desktop\data\model_collateral.csv")
# print(collateral_raw)
config_raw=pandas.read_csv(r"C:\Users\Lenovo\Desktop\data\model_config.csv")
# print(config_raw)
auth_raw=pandas.read_csv(r"C:\Users\Lenovo\Desktop\data\raw.csv")
# print(auth_raw)
################################### data validation ############################################

# ***********************set in data frame**********************
model_auth_raw1=pandas.DataFrame(auth_raw)
model_collateral_raw1=pandas.DataFrame(collateral_raw)
model_config_raw1=pandas.DataFrame(config_raw)

# print(model_auth_raw1)
# print(model_collateral_raw1)
# print(model_config_raw1)
#
join_coll_auth1=pandas.concat([model_auth_raw1,model_collateral_raw1,model_config_raw1],axis=1)       # all data fram into a single data fram
# print(join_coll_auth1)

folder_path=r"C:\Users\Lenovo\Desktop\data\model_auth_Rep"                                #copya  author folder path
csv_files=[f for f in os.listdir(folder_path) if f.endswith('.csv')]
dfs=[]
for csv_files in csv_files:
    model_authorrep=pandas.read_csv(os.path.join(folder_path,csv_files))                     # modify the authorrep data
    dfs.append(model_authorrep)
merged_df=pandas.concat(dfs,ignore_index=True)

# print(merged_df.columns.tolist())
# print(merged_df.dtypes)

merged_df["Reporting Date"]=pandas.to_datetime(merged_df["Reporting Date"],errors="coerce")   # change the data types
# print(merged_df["Reporting Date"])
# print(merged_df.dtypes)

merge_con_coll=pandas.merge(config_raw,collateral_raw,on="id")     # merge config & collateral file
# print(merge_con_coll)

# print(merged_df.columns)               # check the column
# print(config_raw.columns)              # check the column
# print(config_raw.columns)              # check the column

# print(merged_df.shape)                       # num of row & column
# print(collateral_raw.shape)                 # num of row & column
# print(config_raw.shape)                     # num of row & column

# print(merged_df.head())                         # top 5 data
# print(collateral_raw.head())                   # top 5 data
# print(config_raw.head())                       # top 5 data

# print(merged_df.isnull().sum())                    #check null values
# auth_raw.fillna(0,inplace=True)                   # fill null values/
# print(auth_raw.isnull().sum())

# print(collateral_raw.isnull().sum())                #check null values
# collateral_raw.fillna(0,inplace=True)               # fill null values
# print(collateral_raw.isnull().sum())

# print(config_raw.isnull().sum())                       #check null values
# config_raw.fillna(0,inplace=True)                      # fill null values
# print(config_raw.isnull().sum())

# print(merged_df.dtypes)                         # data types
# print(collateral_raw.dtypes)                          # data types
# print(config_raw.dtypes)                              # data types
#
# print(merged_df.nunique())                                  # unique value
# print(collateral_raw.nunique())                            # unique value
# print(config_raw.nunique())                                # unique value

# print(merged_df.describe())                                     # describe the data
# print(config_raw.describe())                                   # describe the data
# print(config_raw.describe())                                   # describe the data

# print(merged_df.duplicated().sum())                                  # duplicated value
# print(collateral_raw.duplicated().sum())                            # duplicated value
# print(config_raw.duplicated().sum())                                # duplicated value


# ####***********************ECL REPORT ************************
import duckdb
import sqlite3
import numpy as np
import matplotlib.pyplot as plt

con=sqlite3.connect("exponent.db")
merged_df.to_sql("merged_df",con,if_exists="replace",index="None")
con.close()
con=sqlite3.connect("exponent.db")

stage1ecl=pandas.read_sql_query("select EAD*PD12*LGD as stage1 from merged_df",con)    # stage1 ecl
# print(stage1ecl)

stage1ecl1=merged_df['EAD']*merged_df['PD12']*merged_df['LGD']
stage1ecl1.to_frame(name="stage1")
# print(stage1ecl1)

stage2ecl=pandas.read_sql_query("select EAD*PDLT*LGD as stage2 from merged_df",con)     # stage2 ecl
# print(stage2ecl)

sage3ecl=pandas.read_sql_query("select EAD*LGD as stage3 from merged_df limit 5",con)           # stage3 ecl
# print(sage3ecl)


cols=pandas.read_sql_query("select PD12,PDLT,EAD,LGD from merged_df",con)
# print(cols.columns)
Ecl_computation=pandas.concat([stage1ecl,stage2ecl,sage3ecl,cols],axis=1)             #all stage1,2,3 are merge in single data fram
Ecl_computation=Ecl_computation.reset_index(drop=True)
# print(Ecl_computation)

Ecl_computation_report=pandas.DataFrame(Ecl_computation)                     # all data convert into the csv file
Ecl_computation_report.to_csv("Ecl_computation_report.csv",index=False)
# print(Ecl_computation_report)


# ####***********************EAD REPORT ************************


con=sqlite3.connect("exponent.db")
merged_df.to_sql("merged_df",con,if_exists="replace",index="None")
con.close()
con=sqlite3.connect("exponent.db")

change_EAD=pandas.read_sql_query('select EAD-"Previous EAD" as change_EAD from merged_df',con)       #cgange ead
# print(change_EAD)

change_EAD1=merged_df['EAD']-merged_df['Previous EAD']
change_EAD1.to_frame(name="change_EAD")                        
# print(change_EAD1)

percentage=pandas.read_sql_query('select ((EAD-"Previous EAD") / "Previous EAD" * 100 )as percentage from merged_df',con)        # change ead to percentage
# print(percentage)
percentage1=((merged_df['EAD']-merged_df['Previous EAD'])/merged_df['Previous EAD']*100)
percentage1=percentage1.to_frame(name="percentage")                                                
# print(percentage1)


data2=pandas.read_sql_query('select "Reporting Date",EAD,"Previous EAD" from merged_df ',con)             
# print(data2)
# print(merged_df.dtypes)
data3=merged_df['Reporting Date'],merged_df['EAD'],merged_df['Previous EAD']
# print(data3)

# print(merged_df.columns)
EAD_varation=pandas.concat([change_EAD,percentage,data2],axis=1)     # all coloumn are murge 
EAD_varation=EAD_varation.reset_index(drop=True)
# print(EAD_varation)

EAD_varation_reports=pandas.DataFrame(EAD_varation)                       # all data convert in to csv file
EAD_varation_reports.to_csv("EAD_varation_reports.csv",index=False)
# print(EAD_varation_reports)

# ####*********************** stage 4 varition ************************
import  numpy as np
stage_varation=pandas.read_sql_query('select Stage-"Previous Stage" as Stagevaration from merged_df',con)  
# print(stage_varation)

stage_varation=merged_df["Stage"]-merged_df["Previous Stage"]           
stage_varation=stage_varation.to_frame(name="Stage Variation")          
# print(stage_varation)


Ecl_computation['Precent_ECL_stage1']= (Ecl_computation['stage1']/(Ecl_computation['EAD']*Ecl_computation['LGD']))*100
Ecl_computation['Precent_ECL_stage2']= (Ecl_computation['stage2']/(Ecl_computation['EAD']*Ecl_computation['LGD']))*100
Ecl_computation['Precent_ECL_stage3']= (Ecl_computation['stage3']/(Ecl_computation['EAD']*Ecl_computation['LGD']))*100

percent_ecl_report1=Ecl_computation[['Precent_ECL_stage1','Precent_ECL_stage2','Precent_ECL_stage3']]
# print(percent_ecl_report1)
percent_ecl_report1.to_csv("output.csv",index=False)
# print(percent_ecl_report1)

















