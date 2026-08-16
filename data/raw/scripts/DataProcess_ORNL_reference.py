import pandas as pd
import numpy as np
import statsmodels.api as sm
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

Path = ""
filename_Fault = "";
filename_Baseline = ""; 
df_Fault = pd.read_csv(Path + filename_Fault)
df_NoFault = pd.read_csv(Path + filename_Baseline)

Var = 0
if Var:
    xstar = 0
    xend = 24
    xlable = "Hour"
    AvgTime ="h"
else:
    xstar = 0*60
    xend = 24*60
    xlable = "Minute"   
    AvgTime ="m"
    


df_Fault.index = pd.DatetimeIndex(df_Fault.Timestamp)
dff_Fault = df_Fault.groupby([df_Fault.index.values.astype("<M8["+ AvgTime + "]")]).mean()

df_NoFault.index = pd.DatetimeIndex(df_NoFault.Timestamp)
dff_NoFault = df_NoFault.groupby([df_NoFault.index.values.astype("<M8["+ AvgTime + "]")]).mean()


xstar = 8*60
xend = 15*60

strLegend2 = 'Baseline'
strLegend1 = 'Fault Test'

Tamb_Fault = dff_Fault['T-GC-Fan2-In']
Tamb_NoFault = dff_NoFault['T-GC-Fan2-In']
t = np.arange(0, len(Tamb_Fault), 1)
#plt.plot(t, Tamb_Fault_1,"b--",t, Tamb_Fault,'r--',t,Tamb_NoFault,'black')
plt.plot(t, Tamb_Fault,'r--',t,Tamb_NoFault,'black')
plt.xlim([xstar,xend])
plt.ylim([0,100])
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('Ambient Temperature, F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


Pow_Heat_Fault = dff_Fault['W-MT-BPHX'] 
Pow_Heat_NoFault = dff_NoFault['W-MT-BPHX'] 
t = np.arange(0, len(Pow_Heat_Fault), 1)
#plt.plot(t, Pow_Heat_Fault_1,'b--',t, Pow_Heat_Fault,'r--',t,Pow_Heat_NoFault,'black')
plt.plot(t, Pow_Heat_Fault,'r--',t,Pow_Heat_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Case False Load Heater Capacity, W',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


Pow_Heat_Fault = dff_Fault['W-LT-BPHX'] 
Pow_Heat_NoFault = dff_NoFault['W-LT-BPHX'] 
t = np.arange(0, len(Pow_Heat_Fault), 1)
#plt.plot(t, Pow_Heat_Fault_1,'b--',t, Pow_Heat_Fault,'r--',t,Pow_Heat_NoFault,'black')
plt.plot(t, Pow_Heat_Fault,'r--',t,Pow_Heat_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Case False Load Heater Capacity, W',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


SAT_LT_Case_Fault = dff_Fault['T-LTcase-Sup'] 
SAT_LT_Case_NoFault = dff_NoFault['T-LTcase-Sup'] 
t = np.arange(0, len(SAT_LT_Case_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, DT_LT_Case_Fault_1,"b--",t, DT_LT_Case_Fault,'r--',t,DT_LT_Case_NoFault,'black')
plt.plot(t, SAT_LT_Case_Fault,'r--',t,SAT_LT_Case_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Evap. Supply Air Temp. , F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


RAT_LT_Case_Fault = dff_Fault['T-LTcase-Ret']
RAT_LT_Case_NoFault =  dff_NoFault['T-LTcase-Ret']
t = np.arange(0, len(RAT_LT_Case_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, DT_LT_Case_Fault_1,"b--",t, DT_LT_Case_Fault,'r--',t,DT_LT_Case_NoFault,'black')
plt.plot(t, RAT_LT_Case_Fault,'r--',t,RAT_LT_Case_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Evap. Return Air Temp., F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


DT_LT_Case_Fault = -dff_Fault['T-LTcase-Sup'] + dff_Fault['T-LTcase-Ret']
DT_LT_Case_NoFault = -dff_NoFault['T-LTcase-Sup'] + dff_NoFault['T-LTcase-Ret']
t = np.arange(0, len(DT_LT_Case_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, DT_LT_Case_Fault_1,"b--",t, DT_LT_Case_Fault,'r--',t,DT_LT_Case_NoFault,'black')
plt.plot(t, DT_LT_Case_Fault,'r--',t,DT_LT_Case_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('Air Temp. Difference across LT Evap., F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()



DT_Cond_Fault = dff_Fault['T-GC-Fan2-Out'] - dff_Fault['T-GC-Fan2-In']
DT_Cond_NoFault = dff_NoFault['T-GC-Fan2-Out'] - dff_NoFault['T-GC-Fan2-In']
t = np.arange(0, len(DT_Cond_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, DT_Cond_Fault_1,"b--",t, DT_Cond_Fault,'r--',t,DT_Cond_NoFault,'black')
plt.plot(t, DT_Cond_Fault,'r--',t,DT_Cond_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('Air Temp. Difference across Cond. , F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


Tdis_Fault = dff_Fault['T-GC-SUC'] 
Tdis_NoFault = dff_NoFault['T-GC-SUC'] 
t = np.arange(0, len(Tdis_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, Tdis_Fault_1,'b--',t, Tdis_Fault,'r--',t,Tdis_NoFault,'black')
plt.plot(t, Tdis_Fault,'r--',t,Tdis_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('Discharge Temperature, F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


Pdis_Fault = dff_Fault['P-MT_Dis-OilSepIn'] 
Pdis_NoFault = dff_NoFault['P-MT_Dis-OilSepIn'] 
t = np.arange(0, len(Tdis_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, Pdis_Fault_1,'b--',t, Pdis_Fault,'r--',t,Pdis_NoFault,'black')
plt.plot(t, Pdis_Fault,'r--',t,Pdis_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('Discharge Pressure, psig',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


P_LTSuc_Fault = dff_Fault['P-LTcase-SUC'] 
P_LTSuc_NoFault = dff_NoFault['P-LTcase-SUC'] 
t = np.arange(0, len(Tdis_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, P_LTSuc_Fault_1,'b--',t, P_LTSuc_Fault,'r--',t,P_LTSuc_NoFault,'black')
plt.plot(t, P_LTSuc_Fault,'r--',t,P_LTSuc_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Compressor Suction Pressure, Psig',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()


T_LTSuc_Fault = dff_Fault['T-LT-Suc'] 
T_LTSuc_NoFault = dff_NoFault['T-LT-Suc'] 
t = np.arange(0, len(Tdis_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, T_LTSuc_Fault_1,'b--',t, T_LTSuc_Fault,'r--',t,T_LTSuc_NoFault,'black')
plt.plot(t, T_LTSuc_Fault,'r--',t,T_LTSuc_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Compressor Suction Temperature, F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()

refCO2 =[-72.60661688, 0.259781996, -0.000106382]
Tcond_LT_Fault= refCO2[0] + refCO2[1]*(Pdis_Fault+14.7) + refCO2[2]*(Pdis_Fault+14.7) *(Pdis_Fault+14.7) 
Tcond_LT_NoFault= refCO2[0] + refCO2[1]*(Pdis_NoFault+14.7) + refCO2[2]*(Pdis_NoFault+14.7) *(Pdis_NoFault+14.7)

Tamb_Fault = dff_Fault['T-GC-Fan2-In']
Tamb_NoFault = dff_NoFault['T-GC-Fan2-In']

Tcond_app_LT_Fault =  Tcond_LT_Fault - Tamb_Fault ;
Tcond_app_LT_NoFault = Tcond_LT_NoFault - Tamb_NoFault ;
t = np.arange(0, len(Tcond_app_LT_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, Tcond_app_LT_Fault_1,'b--',t, Tcond_app_LT_Fault,'r--',t,Tcond_app_LT_NoFault,'black')
plt.plot(t, Tcond_app_LT_Fault,'r--',t,Tcond_app_LT_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('Condenser Approach Temperature, F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()

refCO2 =[-72.60661688, 0.259781996, -0.000106382] 
Tev_LT_Fault= refCO2[0] + refCO2[1]*(P_LTSuc_Fault+14.7) + refCO2[2]*(P_LTSuc_Fault+14.7) *(P_LTSuc_Fault+14.7) 
Tev_LT_NoFault= refCO2[0] + refCO2[1]*(P_LTSuc_NoFault+14.7) + refCO2[2]*(P_LTSuc_NoFault+14.7) *(P_LTSuc_NoFault+14.7)

T_LTCase_Ret_Fault = dff_Fault['T-LTcase-Ret']
T_LTCase_Ret_NoFault = dff_NoFault['T-LTcase-Ret']

Tev_app_LT_Fault =  T_LTCase_Ret_Fault - Tev_LT_Fault ;
Tev_app_LT_NoFault = T_LTCase_Ret_NoFault - Tev_LT_NoFault ;
t = np.arange(0, len(Tev_app_LT_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, Tev_app_LT_Fault_1,'b--',t, Tev_app_LT_Fault,'r--',t,Tev_app_LT_NoFault,'black')
plt.plot(t, Tev_app_LT_Fault,'r--',t,Tev_app_LT_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Case Evaporator Approach Temperature, F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()

PowLT_Fault = dff_Fault['W_LT-COMP1'] + dff_Fault['W_LT-COMP2']
PowLT_NoFault = dff_NoFault['W_LT-COMP1'] + dff_NoFault['W_LT-COMP2']
t = np.arange(0, len(PowLT_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, PowLT_Fault_1,'b--',t, PowLT_Fault,'r--',t,PowLT_NoFault,'black')
plt.plot(t, PowLT_Fault,'r--',t,PowLT_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Compressor Power, kW',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()

SH_LT_Fault = dff_Fault['T-LT-Suc'] - Tev_LT_Fault
SH_LT_NoFault = dff_NoFault['T-LT-Suc'] - Tev_LT_NoFault
t = np.arange(0, len(SH_LT_Fault), 1)
plt.xlim([xstar,xend])
#plt.plot(t, SH_LT_Fault_1,"b--",t, SH_LT_Fault,'r--',t,SH_LT_NoFault,'black')
plt.plot(t, SH_LT_Fault,'r--',t,SH_LT_NoFault,'black')
plt.xlabel("Time, "+ xlable,fontsize = 12)
plt.ylabel('LT Compressor Superheat Temperature, F',fontsize = 12)
plt.legend([strLegend1,strLegend2])
plt.show()








