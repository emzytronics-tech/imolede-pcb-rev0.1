# Single source of truth: (ref, symbol, value, footprint, {pin: net}, (x, y, rot))
def P(ref,sym,val,fp,nets,pos): return dict(ref=ref,sym=sym,val=val,fp=fp,nets={str(k):v for k,v in nets.items()},pos=pos)
R6='Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder'
C6='Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder'
RT='Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
def R(ref,v,a,b,pos,fp=R6): return P(ref,'Device:R',v,fp,{1:a,2:b},pos)
def C(ref,v,a,b,pos,fp=C6): return P(ref,'Device:C',v,fp,{1:a,2:b},pos)
def CP(ref,v,a,b,pos,fp): return P(ref,'Device:C_Polarized',v,fp,{1:a,2:b},pos)
def J(ref,n,val,fp,nets,pos): return P(ref,f'Connector_Generic:Conn_01x0{n}',val,fp,{i+1:x for i,x in enumerate(nets) if x},pos)
def XH(ref,n,val,nets,pos): return J(ref,n,val,f'Connector_JST:JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical',nets,pos)
T2='TerminalBlock:TerminalBlock_bornier-2_P5.08mm'; T3='TerminalBlock:TerminalBlock_bornier-3_P5.08mm'
FUSE='Fuse:Fuseholder_Cylinder-5x20mm_Schurter_0031_8201_Horizontal_Open'
MOV='Varistor:RV_Disc_D12mm_W3.9mm_P7.5mm'
SOT='Package_TO_SOT_SMD:SOT-23'
def H(ref,pos): return P(ref,'Mechanical:MountingHole','M3','MountingHole:MountingHole_3.2mm_M3',{},pos)

A=[
 J('J1',3,'MAIN L - N 230V',T3,['MAIN_L',None,'MAIN_N'],(7,20,270)),
 P('F1','Device:Fuse','T1A 250V',FUSE,{1:'MAIN_L',2:'MAIN_LF'},(16,12,0)),
 P('RV1','Device:Varistor','14D471K (275VAC)',MOV,{1:'MAIN_LF',2:'MAIN_N'},(30,30,270)),
 P('PS1','Converter_ACDC:HLK-10M12','HLK-10M12','Converter_ACDC:Converter_ACDC_Hi-Link_HLK-10Mxx',{1:'MAIN_LF',2:'MAIN_N',3:'GND',4:'+12V_A'},(45,33,0)),
 CP('C1','470uF 25V','+12V_A','GND',(99,13,0),'Capacitor_THT:CP_Radial_D10.0mm_P5.00mm'),
 P('U1','Comparator:LM393','LM393','Package_DIP:DIP-8_W7.62mm',{1:'GATE',2:'REF',3:'TIME',4:'GND',5:'GND',6:'REF',8:'+12V_A'},(104,28,0)),
 R('R1','100k','+12V_A','TIME',(97,25,90)),
 CP('C2','47uF 25V','TIME','GND',(95,37,0),'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm'),
 P('D1','Diode:1N4148W','1N4148W','Diode_SMD:D_SOD-123',{1:'+12V_A',2:'TIME'},(97,45,0)),
 R('R2','10k','+12V_A','REF',(104,21,0)), R('R3','10k','REF','GND',(110,21,0)),
 R('R4','1M','GATE','TIME',(104,42,0)), R('R5','10k','+12V_A','GATE',(115,28,90)),
 C('C3','100nF','+12V_A','GND',(115,35,90)),
 P('Q1','Transistor_FET:IRLZ44N','IRLZ44N','Package_TO_SOT_THT:TO-220-3_Vertical',{1:'GATE',2:'COIL_N',3:'GND'},(114,48,0)),
 P('D2','Diode:1N4007','1N4007','Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal',{1:'+12V_A',2:'COIL_N'},(123,28,270)),
 J('J2',2,'TO CHANGEOVER COIL 12V',T2,['+12V_A','COIL_N'],(132,48,90)),
 R('R6','10k','+12V_A','MAIN_OK',(115,13,0)), R('R7','3.3k','MAIN_OK','GND',(122,13,0)),
 XH('J3',2,'TO BOARD D',['MAIN_OK','GND'],(132,13,270)),
 H('H1',(4,4,0)),H('H2',(136,4,0)),H('H3',(4,61,0)),H('H4',(136,61,0)),
]

B=[
 J('J1',2,'BATTERY 12V (+ -)',T2,['BAT_IN','GND'],(7,20,270)),
 P('F1','Device:Fuse','ATO 5A','Fuse:Fuseholder_Blade_ATO_Littelfuse_Pudenz_2_Pin',{1:'BAT_IN',2:'BAT_F'},(18,20,0)),
 P('Q1','Transistor_FET:IRF4905','IRF4905','Package_TO_SOT_THT:TO-220-3_Vertical',{1:'QG',2:'BAT_F',3:'+12V'},(36,20,0)),
 R('R1','100k','QG','GND',(34,29,90)),
 P('D1','Device:D_Zener','15V','Diode_SMD:D_SOD-123',{1:'+12V',2:'QG'},(44,29,90)),
 P('D2','Device:D_TVS','SMBJ18A','Diode_SMD:D_SMB',{1:'+12V',2:'GND'},(50,29,90)),
 CP('C1','100uF 35V','+12V','GND',(48,13,0),'Capacitor_THT:CP_Radial_D8.0mm_P3.50mm'),
 P('U1','Regulator_Switching:LM2576T-3.3','LM2576T-3.3','Package_TO_SOT_THT:TO-220-5_P3.4x3.7mm_StaggerOdd_Lead3.8mm_Vertical',{1:'+12V',2:'SW',3:'GND',4:'+3V3',5:'GND'},(60,21,0)),
 P('D3','Device:D_Schottky','SS54','Diode_SMD:D_SMC',{1:'SW',2:'GND'},(62,31,90)),
 P('L1','Device:L','100uH 2A','Inductor_THT:L_Radial_D12.0mm_P10.00mm_Neosid_SD12_style1',{1:'SW',2:'+3V3'},(72,28,0)),
 CP('C2','1000uF 16V','+3V3','GND',(86,18,0),'Capacitor_THT:CP_Radial_D10.0mm_P5.00mm'),
 R('R2','200k 1%','+12V','VSENSE',(22,46,0)), R('R3','10k 1%','VSENSE','GND',(30,46,0)),
 C('C3','100nF','VSENSE','GND',(36,52,90)),
 P('D4','Diode:BAT54S','BAT54S',SOT,{1:'GND',2:'+3V3',3:'VSENSE'},(43,50,0)),
 P('U2','Analog_ADC:ADS1015IDGS','ADS1015IDGS','Package_SO:MSOP-10_3x3mm_P0.5mm',{1:'GND',3:'GND',4:'VSENSE',8:'+3V3',9:'SDA',10:'SCL'},(56,50,0)),
 C('C4','100nF','+3V3','GND',(63,47,90)),
 R('R4','4.7k','+3V3','SDA',(70,48,90)), R('R5','4.7k','+3V3','SCL',(74,48,90)),
 XH('J2',5,'TO BOARD D',['+12V','+3V3','GND','SDA','SCL'],(90,40,270)),
 H('H1',(4,4,0)),H('H2',(96,4,0)),H('H3',(4,61,0)),H('H4',(96,61,0)),
]

D=[
 P('U1','RF_Module:ESP32-S3-WROOM-1','ESP32-S3-WROOM-1-N4R2','RF_Module:ESP32-S3-WROOM-1',
   {1:'GND',40:'GND',41:'GND',2:'+3V3',3:'EN',27:'BOOT',12:'SDA',17:'SCL',4:'MUX_A',5:'MUX_B',11:'TX_IN',10:'PF_IN',6:'MAIN_OK',
    18:'RLY1',19:'RLY2',20:'RLY3',21:'RLY4',9:'BTN_SCROLL',28:'LCD_MOSI',29:'LCD_SCK',30:'LCD_MISO',31:'LCD_CS',32:'LCD_DC',33:'LCD_RST',13:'USB_DM',14:'USB_DP'},(66,13,0)),
 C('C1','10uF','+3V3','GND',(51,9,90)), C('C2','100nF','+3V3','GND',(51,14,90)),
 R('R1','10k','+3V3','EN',(45,9,90)), C('C3','1uF','EN','GND',(45,15,90)),
 P('SW1','Switch:SW_Push','RESET','Button_Switch_THT:SW_PUSH_6mm',{1:'EN',2:'GND'},(12,10,0)),
 P('SW2','Switch:SW_Push','BOOT','Button_Switch_THT:SW_PUSH_6mm',{1:'BOOT',2:'GND'},(25,10,0)),
 P('SW3','Switch:SW_Push','SCROLL','Button_Switch_THT:SW_PUSH_6mm',{1:'BTN_SCROLL',2:'GND'},(12,24,0)),
 P('J1','Connector:USB_B','USB-B','Connector_USB:USB_B_OST_USB-B1HSxx_Horizontal',{1:'VBUS',2:'USB_DM_C',3:'USB_DP_C',4:'GND',5:'GND'},(118,28,0)),
 P('U3','Power_Protection:USBLC6-2SC6','USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6',{1:'USB_DM_C',6:'USB_DM',3:'USB_DP_C',4:'USB_DP',2:'GND',5:'VBUS'},(105,29,0)),
 P('U2','Analog_Switch:CD4052B','CD4052B','Package_SO:SOIC-16_3.9x9.9mm_P1.27mm',
   {1:'PF1',5:'PF2',2:'PF3',4:'PF4',3:'PF_IN',12:'TX1',14:'TX2',15:'TX3',11:'TX4',13:'TX_IN',10:'MUX_A',9:'MUX_B',6:'GND',7:'GND',8:'GND',16:'+3V3'},(66,55,90)),
 C('C4','100nF','+3V3','GND',(78,52,90)),
 XH('J2',5,'FROM BOARD B',['+12V','+3V3','GND','SDA','SCL'],(8,44,270)),
 XH('J3',2,'FROM BOARD A',['MAIN_OK','GND'],(8,64,270)),
 J('J4',8,'SPI DISPLAY','Connector_PinHeader_2.54mm:PinHeader_1x08_P2.54mm_Vertical',['+3V3','LCD_MOSI','LCD_MISO','LCD_SCK','LCD_CS','LCD_DC','LCD_RST','GND'],(123,52,0)),
]+[XH(f'J{5+i}',6,f'TO CHANNEL {i+1}',['+12V','+3V3','GND',f'RLY{i+1}',f'TX{i+1}',f'PF{i+1}'],(14+i*28,82,0)) for i in range(4)]+[
 H('H1',(4,4,0)),H('H2',(128,4,0)),H('H3',(4,86,0)),H('H4',(128,86,0))]
for p in D:
    if p['ref']=='J4': p['sym']='Connector_Generic:Conn_01x08'

OPTO='Package_DIP:DIP-4_W10.16mm'
C_=[
 J('J1',3,'LIVE: IN - OUT',T3,['L_IN',None,'L_OUT'],(7,94,90)),
 J('J2',3,'NEUTRAL: IN - OUT',T3,['N_IN',None,'N_OUT'],(7,66,90)),
 P('F1','Device:Fuse','T10A 250V HBC',FUSE,{1:'L_IN',2:'L_F'},(30,94,0)),
 P('K1','Relay:Relay_SPST-NO','G2RL-1A-E 12VDC','Relay_THT:Relay_SPST_Omron_G2RL-1A-E',{'A1':'+12V','A2':'COIL','13':'L_F','14':'L_OUT'},(106,80,270)),
 P('RS1','Device:R_Shunt','1mR 3W Kelvin','Resistor_SMD:R_Shunt_Vishay_WSK2512_6332Metric_T2.66mm',{1:'N_IN',2:'HGND',3:'SNS',4:'N_OUT'},(24,55,90)),
 P('RV1','Device:Varistor','14D471K (275VAC)',MOV,{1:'L_F',2:'HGND'},(30,10,270)),
 R('R1','10R 1W fusible','L_F','L_PSU',(30,40,0),'Resistor_THT:R_Axial_DIN0414_L11.9mm_D4.5mm_P15.24mm_Horizontal'),
 P('PS1','Converter_ACDC:HLK-PM01','HLK-PM01 5V','Converter_ACDC:Converter_ACDC_Hi-Link_HLK-PMxx',{1:'L_PSU',2:'HGND',3:'HGND',4:'+5VH'},(42,20,0)),
 P('U1','custom:HLW8032','HLW8032','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm',{1:'+5VH',2:'IP',3:'IN',4:'VP',5:'HGND',6:'TX_H',7:'PF_H'},(52,53,0)),
 CP('C1','10uF','+5VH','HGND',(61,48,90),C6), C('C2','100nF','+5VH','HGND',(58,54,90)),
 R('R2','1k','SNS','IP',(36,50,0)), R('R3','1k','HGND','IN',(36,58,0)),
 C('C3','33nF','IP','HGND',(42,50,90)), C('C4','33nF','IN','HGND',(42,58,90)),
 R('R4','470k','L_F','V1',(73,70,180),RT), R('R5','470k','V1','V2',(59,70,180),RT),
 R('R6','470k','V2','V3',(73,64,180),RT), R('R7','470k','V3','VP',(59,64,180),RT),
 R('R8','1k 1%','VP','HGND',(42,70,90)), C('C5','100nF','VP','HGND',(45,65,90)),
 R('R9','1k','+5VH','TXA',(84,13,0)), R('R10','1k','+5VH','PFA',(84,28,0)),
 P('U2','Isolator:PC817','PC817 (TX)',OPTO,{1:'TXA',2:'TX_H',3:'GND',4:'TX'},(94,12,0)),
 P('U3','Isolator:PC817','PC817 (PF)',OPTO,{1:'PFA',2:'PF_H',3:'GND',4:'PF'},(94,27,0)),
 R('R11','4.7k','+3V3','TX',(110,12,0)), R('R12','4.7k','+3V3','PF',(110,27,0)),
 P('Q1','Transistor_BJT:MMBT3904','MMBT2222A',SOT,{1:'BASE',2:'GND',3:'COIL'},(114,70,0)),
 R('R13','1k','CTRL','BASE',(114,63,90)), R('R14','10k','BASE','GND',(120,70,90)),
 P('D1','Diode:1N4007','1N4007','Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal',{1:'+12V',2:'COIL'},(112,92,0)),
 C('C6','100nF','+3V3','GND',(115,40,90)),
 XH('J3',6,'TO BOARD D',['+12V','+3V3','GND','CTRL','TX','PF'],(126,42,270)),
 H('H1',(4,4,0)),H('H2',(129,4,0)),H('H3',(4,35,0)),H('H4',(129,97,0)),
]
BOARDS={'A_ATS':(A,140,65),'B_Power':(B,100,65),'C_Channel':(C_,133,102),'D_Controller':(D,132,90)}

GROUPS={
'A_ATS':[('1. MAINS INPUT AND 12V SUPPLY','J1 F1 RV1 PS1 C1'),('2. MAIN-PRESENT DELAY (about 3 s)','R1 C2 D1 R2 R3 U1 R4 C3'),('3. CHANGEOVER COIL DRIVE','R5 Q1 D2 J2'),('4. STATUS TO CONTROLLER','R6 R7 J3')],
'B_Power':[('1. BATTERY INPUT PROTECTION','J1 F1 Q1 R1 D1 D2'),('2. 3.3V BUCK','C1 U1 D3 L1 C2'),('3. BATTERY VOLTAGE SENSE','R2 R3 C3 D4 U2 C4 R4 R5'),('TO CONTROLLER','J2')],
'C_Channel':[('1. MAINS LOAD PATH','J1 F1 K1 J2 RS1'),('2. ISOLATED 5V, NEUTRAL REFERENCED (HOT SIDE)','R1 RV1 PS1'),('3. METERING (HOT SIDE)','R4 R5 R6 R7 R8 C5 R2 R3 C3 C4 U1 C1 C2'),('4. ISOLATION BARRIER','R9 U2 R11 R10 U3 R12'),('5. RELAY DRIVER AND CONNECTOR (LOW VOLTAGE)','R13 R14 Q1 D1 C6 J3')],
'D_Controller':[('1. ESP32-S3','U1 C1 C2 R1 C3 SW1 SW2 SW3'),('2. USB','J1 U3'),('3. CHANNEL MULTIPLEXER','U2 C4'),('4. CONNECTORS','J2 J3 J4 J5 J6 J7 J8')],
}
