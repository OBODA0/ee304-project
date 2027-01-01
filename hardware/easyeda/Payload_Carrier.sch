<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE eagle SYSTEM "eagle.dtd">
<eagle version="9.6.2">
  <drawing>
    <settings>
      <setting alwaysvectorfont="no"/>
      <setting verticaltext="up"/>
    </settings>
    <grid distance="2.54" unitdist="mm" unit="mm" style="lines" multiple="1" display="yes" altdistance="1.27" altunitdist="mm" altunit="mm"/>
    <layers>
      <layer number="1" name="Top" color="4" fill="1" visible="yes" active="yes"/>
      <layer number="16" name="Bottom" color="1" fill="1" visible="yes" active="yes"/>
      <layer number="17" name="Pads" color="2" fill="1" visible="yes" active="yes"/>
      <layer number="18" name="Vias" color="2" fill="1" visible="yes" active="yes"/>
      <layer number="19" name="Unrouted" color="6" fill="1" visible="yes" active="yes"/>
      <layer number="20" name="Dimension" color="24" fill="1" visible="yes" active="yes"/>
      <layer number="21" name="tPlace" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="22" name="bPlace" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="25" name="tNames" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="26" name="bNames" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="27" name="tValues" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="28" name="bValues" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="45" name="Holes" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="51" name="tDocu" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="91" name="Nets" color="2" fill="1" visible="yes" active="yes"/>
      <layer number="92" name="Busses" color="1" fill="1" visible="yes" active="yes"/>
      <layer number="93" name="Pins" color="2" fill="1" visible="yes" active="yes"/>
      <layer number="94" name="Symbols" color="4" fill="1" visible="yes" active="yes"/>
      <layer number="95" name="Names" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="96" name="Values" color="7" fill="1" visible="yes" active="yes"/>
      <layer number="97" name="Info" color="7" fill="1" visible="yes" active="yes"/>
    </layers>
    <schematic xreflabel="%F%N/%S.%C%R" xrefpart="/%S.%C%R">
      <libraries>
        <library name="payload_lib">
          <packages>
            <package name="BLACKPILL_V31">
              <wire x1="-2.540" y1="2.540" x2="17.780" y2="2.540" width="0.15" layer="21"/>
              <wire x1="17.780" y1="2.540" x2="17.780" y2="-55.880" width="0.15" layer="21"/>
              <wire x1="17.780" y1="-55.880" x2="-2.540" y2="-55.880" width="0.15" layer="21"/>
              <wire x1="-2.540" y1="-55.880" x2="-2.540" y2="2.540" width="0.15" layer="21"/>
              <pad name="PB12" x="0.000" y="0.000" drill="1.000" diameter="1.650" shape="square"/>
              <pad name="PB13" x="0.000" y="-2.540" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB14" x="0.000" y="-5.080" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB15" x="0.000" y="-7.620" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA8" x="0.000" y="-10.160" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA9" x="0.000" y="-12.700" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA10" x="0.000" y="-15.240" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA11" x="0.000" y="-17.780" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA12" x="0.000" y="-20.320" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA15" x="0.000" y="-22.860" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB3" x="0.000" y="-25.400" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB4" x="0.000" y="-27.940" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB5" x="0.000" y="-30.480" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB6" x="0.000" y="-33.020" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB7" x="0.000" y="-35.560" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB8" x="0.000" y="-38.100" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB9" x="0.000" y="-40.640" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="5V_L" x="0.000" y="-43.180" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="GND_L" x="0.000" y="-45.720" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="3V3_L" x="0.000" y="-48.260" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="VB" x="15.240" y="0.000" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PC13" x="15.240" y="-2.540" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PC14" x="15.240" y="-5.080" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PC15" x="15.240" y="-7.620" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="NRST" x="15.240" y="-10.160" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA0" x="15.240" y="-12.700" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA1" x="15.240" y="-15.240" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA2" x="15.240" y="-17.780" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA3" x="15.240" y="-20.320" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA4" x="15.240" y="-22.860" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA5" x="15.240" y="-25.400" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA6" x="15.240" y="-27.940" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PA7" x="15.240" y="-30.480" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB0" x="15.240" y="-33.020" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB1" x="15.240" y="-35.560" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB2" x="15.240" y="-38.100" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="PB10" x="15.240" y="-40.640" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="3V3_R" x="15.240" y="-43.180" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="GND_R" x="15.240" y="-45.720" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="5V_R" x="15.240" y="-48.260" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="SWD_3V3" x="3.810" y="-53.340" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="SWDIO" x="6.350" y="-53.340" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="SWCLK" x="8.890" y="-53.340" drill="1.000" diameter="1.650" shape="round"/>
              <pad name="SWD_GND" x="11.430" y="-53.340" drill="1.000" diameter="1.650" shape="round"/>
            </package>
            <package name="BMI088_SHUTTLE3">
              <wire x1="-1.905" y1="2.110" x2="12.065" y2="2.110" width="0.15" layer="21"/>
              <wire x1="12.065" y1="2.110" x2="12.065" y2="-19.890" width="0.15" layer="21"/>
              <wire x1="12.065" y1="-19.890" x2="-1.905" y2="-19.890" width="0.15" layer="21"/>
              <wire x1="-1.905" y1="-19.890" x2="-1.905" y2="2.110" width="0.15" layer="21"/>
              <pad name="VDD" x="0.000" y="0.000" drill="0.650" diameter="1.000" shape="square"/>
              <pad name="VDDIO" x="1.270" y="0.000" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="GND" x="2.540" y="0.000" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="GPIO0" x="3.810" y="0.000" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="GPIO1" x="5.080" y="0.000" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="INT1" x="6.350" y="0.000" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="INT2" x="7.620" y="0.000" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="CS" x="0.000" y="-17.780" drill="0.650" diameter="1.000" shape="square"/>
              <pad name="SCL" x="1.270" y="-17.780" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="SDO" x="2.540" y="-17.780" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="SDA" x="3.810" y="-17.780" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="CSB2" x="5.080" y="-17.780" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="PS" x="6.350" y="-17.780" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="GPIO6" x="7.620" y="-17.780" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="GPIO7" x="8.890" y="-17.780" drill="0.650" diameter="1.000" shape="round"/>
              <pad name="PROM_RW" x="10.160" y="-17.780" drill="0.650" diameter="1.000" shape="round"/>
            </package>
            <package name="E22_400T30D">
              <wire x1="-4.380" y1="-1.500" x2="19.620" y2="-1.500" width="0.15" layer="21"/>
              <wire x1="19.620" y1="-1.500" x2="19.620" y2="41.500" width="0.15" layer="21"/>
              <wire x1="19.620" y1="41.500" x2="-4.380" y2="41.500" width="0.15" layer="21"/>
              <wire x1="-4.380" y1="41.500" x2="-4.380" y2="-1.500" width="0.15" layer="21"/>
              <wire x1="4.500" y1="41.500" x2="4.500" y2="52.000" width="0.15" layer="21"/>
              <wire x1="4.500" y1="52.000" x2="10.700" y2="52.000" width="0.15" layer="21"/>
              <wire x1="10.700" y1="52.000" x2="10.700" y2="41.500" width="0.15" layer="21"/>
              <pad name="M0" x="0.000" y="0.000" drill="1.000" diameter="1.700" shape="square"/>
              <pad name="M1" x="2.540" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="RXD" x="5.080" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="TXD" x="7.620" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="AUX" x="10.160" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="VCC" x="12.700" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="GND" x="15.240" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="FIX1" x="2.540" y="38.100" drill="1.100" diameter="1.800" shape="round"/>
              <pad name="FIX2" x="5.080" y="38.100" drill="1.100" diameter="1.800" shape="round"/>
              <pad name="FIX3" x="7.620" y="38.100" drill="1.100" diameter="1.800" shape="round"/>
              <pad name="FIX4" x="10.160" y="38.100" drill="1.100" diameter="1.800" shape="round"/>
            </package>
            <package name="GY63_MS5611">
              <wire x1="-1.270" y1="-1.270" x2="16.510" y2="-1.270" width="0.15" layer="21"/>
              <wire x1="16.510" y1="-1.270" x2="16.510" y2="1.270" width="0.15" layer="21"/>
              <wire x1="16.510" y1="1.270" x2="-1.270" y2="1.270" width="0.15" layer="21"/>
              <wire x1="-1.270" y1="1.270" x2="-1.270" y2="-1.270" width="0.15" layer="21"/>
              <pad name="VCC" x="0.000" y="0.000" drill="1.000" diameter="1.700" shape="square"/>
              <pad name="GND" x="2.540" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="SCL" x="5.080" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="SDA" x="7.620" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="CSB" x="10.160" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="SDO" x="12.700" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="PS" x="15.240" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
            </package>
            <package name="INA219_MOD">
              <wire x1="-1.270" y1="1.270" x2="1.270" y2="1.270" width="0.15" layer="21"/>
              <wire x1="1.270" y1="1.270" x2="1.270" y2="-13.970" width="0.15" layer="21"/>
              <wire x1="1.270" y1="-13.970" x2="-1.270" y2="-13.970" width="0.15" layer="21"/>
              <wire x1="-1.270" y1="-13.970" x2="-1.270" y2="1.270" width="0.15" layer="21"/>
              <pad name="VCC" x="0.000" y="0.000" drill="1.000" diameter="1.700" shape="square"/>
              <pad name="GND" x="0.000" y="-2.540" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="SCL" x="0.000" y="-5.080" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="SDA" x="0.000" y="-7.620" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="VIN-" x="0.000" y="-10.160" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="VIN+" x="0.000" y="-12.700" drill="1.000" diameter="1.700" shape="round"/>
            </package>
            <package name="GY_NEO7MV">
              <wire x1="-1.270" y1="-1.270" x2="11.430" y2="-1.270" width="0.15" layer="21"/>
              <wire x1="11.430" y1="-1.270" x2="11.430" y2="1.270" width="0.15" layer="21"/>
              <wire x1="11.430" y1="1.270" x2="-1.270" y2="1.270" width="0.15" layer="21"/>
              <wire x1="-1.270" y1="1.270" x2="-1.270" y2="-1.270" width="0.15" layer="21"/>
              <pad name="VCC" x="0.000" y="0.000" drill="1.000" diameter="1.700" shape="square"/>
              <pad name="RX" x="2.540" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="TX" x="5.080" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="GND" x="7.620" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="PPS" x="10.160" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
            </package>
            <package name="MICROSD_MOD">
              <wire x1="-1.270" y1="1.270" x2="1.270" y2="1.270" width="0.15" layer="21"/>
              <wire x1="1.270" y1="1.270" x2="1.270" y2="-13.970" width="0.15" layer="21"/>
              <wire x1="1.270" y1="-13.970" x2="-1.270" y2="-13.970" width="0.15" layer="21"/>
              <wire x1="-1.270" y1="-13.970" x2="-1.270" y2="1.270" width="0.15" layer="21"/>
              <pad name="VCC" x="0.000" y="0.000" drill="1.000" diameter="1.700" shape="square"/>
              <pad name="GND" x="0.000" y="-2.540" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="MISO" x="0.000" y="-5.080" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="MOSI" x="0.000" y="-7.620" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="SCK" x="0.000" y="-10.160" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="CS" x="0.000" y="-12.700" drill="1.000" diameter="1.700" shape="round"/>
            </package>
            <package name="TO220_5V">
              <wire x1="-2.540" y1="2.000" x2="7.620" y2="2.000" width="0.15" layer="21"/>
              <wire x1="7.620" y1="2.000" x2="7.620" y2="-5.000" width="0.15" layer="21"/>
              <wire x1="7.620" y1="-5.000" x2="-2.540" y2="-5.000" width="0.15" layer="21"/>
              <wire x1="-2.540" y1="-5.000" x2="-2.540" y2="2.000" width="0.15" layer="21"/>
              <wire x1="-2.540" y1="-3.500" x2="7.620" y2="-3.500" width="0.15" layer="21"/>
              <pad name="IN" x="0.000" y="0.000" drill="1.100" diameter="1.900" shape="square"/>
              <pad name="GND" x="2.540" y="0.000" drill="1.100" diameter="1.900" shape="round"/>
              <pad name="OUT" x="5.080" y="0.000" drill="1.100" diameter="1.900" shape="round"/>
            </package>
            <package name="KF301_2P">
              <wire x1="-3.750" y1="2.460" x2="3.750" y2="2.460" width="0.15" layer="21"/>
              <wire x1="3.750" y1="2.460" x2="3.750" y2="-7.540" width="0.15" layer="21"/>
              <wire x1="3.750" y1="-7.540" x2="-3.750" y2="-7.540" width="0.15" layer="21"/>
              <wire x1="-3.750" y1="-7.540" x2="-3.750" y2="2.460" width="0.15" layer="21"/>
              <pad name="1" x="0.000" y="0.000" drill="1.300" diameter="2.400" shape="square"/>
              <pad name="2" x="0.000" y="-5.080" drill="1.300" diameter="2.400" shape="round"/>
            </package>
            <package name="HDR_3P_SWD">
              <wire x1="-1.270" y1="-1.270" x2="6.350" y2="-1.270" width="0.15" layer="21"/>
              <wire x1="6.350" y1="-1.270" x2="6.350" y2="1.270" width="0.15" layer="21"/>
              <wire x1="6.350" y1="1.270" x2="-1.270" y2="1.270" width="0.15" layer="21"/>
              <wire x1="-1.270" y1="1.270" x2="-1.270" y2="-1.270" width="0.15" layer="21"/>
              <pad name="SWDIO" x="0.000" y="0.000" drill="1.000" diameter="1.700" shape="square"/>
              <pad name="SWCLK" x="2.540" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
              <pad name="GND" x="5.080" y="0.000" drill="1.000" diameter="1.700" shape="round"/>
            </package>
            <package name="R_AXIAL_762">
              <wire x1="-0.940" y1="-1.400" x2="8.560" y2="-1.400" width="0.15" layer="21"/>
              <wire x1="8.560" y1="-1.400" x2="8.560" y2="1.400" width="0.15" layer="21"/>
              <wire x1="8.560" y1="1.400" x2="-0.940" y2="1.400" width="0.15" layer="21"/>
              <wire x1="-0.940" y1="1.400" x2="-0.940" y2="-1.400" width="0.15" layer="21"/>
              <pad name="1" x="0.000" y="0.000" drill="0.850" diameter="1.600" shape="square"/>
              <pad name="2" x="7.620" y="0.000" drill="0.850" diameter="1.600" shape="round"/>
            </package>
            <package name="C_CER_508">
              <wire x1="-0.860" y1="-1.400" x2="5.940" y2="-1.400" width="0.15" layer="21"/>
              <wire x1="5.940" y1="-1.400" x2="5.940" y2="1.400" width="0.15" layer="21"/>
              <wire x1="5.940" y1="1.400" x2="-0.860" y2="1.400" width="0.15" layer="21"/>
              <wire x1="-0.860" y1="1.400" x2="-0.860" y2="-1.400" width="0.15" layer="21"/>
              <pad name="1" x="0.000" y="0.000" drill="0.850" diameter="1.600" shape="square"/>
              <pad name="2" x="5.080" y="0.000" drill="0.850" diameter="1.600" shape="round"/>
            </package>
            <package name="C_ELEC_254">
              <wire x1="-1.980" y1="-3.250" x2="4.520" y2="-3.250" width="0.15" layer="21"/>
              <wire x1="4.520" y1="-3.250" x2="4.520" y2="3.250" width="0.15" layer="21"/>
              <wire x1="4.520" y1="3.250" x2="-1.980" y2="3.250" width="0.15" layer="21"/>
              <wire x1="-1.980" y1="3.250" x2="-1.980" y2="-3.250" width="0.15" layer="21"/>
              <pad name="+" x="0.000" y="0.000" drill="0.900" diameter="1.700" shape="square"/>
              <pad name="-" x="2.540" y="0.000" drill="0.900" diameter="1.700" shape="round"/>
            </package>
            <package name="C_ELEC_508">
              <wire x1="-2.460" y1="-5.000" x2="7.540" y2="-5.000" width="0.15" layer="21"/>
              <wire x1="7.540" y1="-5.000" x2="7.540" y2="5.000" width="0.15" layer="21"/>
              <wire x1="7.540" y1="5.000" x2="-2.460" y2="5.000" width="0.15" layer="21"/>
              <wire x1="-2.460" y1="5.000" x2="-2.460" y2="-5.000" width="0.15" layer="21"/>
              <pad name="+" x="0.000" y="0.000" drill="1.000" diameter="1.900" shape="square"/>
              <pad name="-" x="5.080" y="0.000" drill="1.000" diameter="1.900" shape="round"/>
            </package>
            <package name="BUZZER_762">
              <wire x1="-2.190" y1="-6.000" x2="9.810" y2="-6.000" width="0.15" layer="21"/>
              <wire x1="9.810" y1="-6.000" x2="9.810" y2="6.000" width="0.15" layer="21"/>
              <wire x1="9.810" y1="6.000" x2="-2.190" y2="6.000" width="0.15" layer="21"/>
              <wire x1="-2.190" y1="6.000" x2="-2.190" y2="-6.000" width="0.15" layer="21"/>
              <pad name="+" x="0.000" y="0.000" drill="0.900" diameter="1.700" shape="square"/>
              <pad name="-" x="7.620" y="0.000" drill="0.900" diameter="1.700" shape="round"/>
            </package>
            <package name="LED_5MM">
              <wire x1="-1.480" y1="-2.750" x2="4.020" y2="-2.750" width="0.15" layer="21"/>
              <wire x1="4.020" y1="-2.750" x2="4.020" y2="2.750" width="0.15" layer="21"/>
              <wire x1="4.020" y1="2.750" x2="-1.480" y2="2.750" width="0.15" layer="21"/>
              <wire x1="-1.480" y1="2.750" x2="-1.480" y2="-2.750" width="0.15" layer="21"/>
              <pad name="+" x="0.000" y="0.000" drill="0.900" diameter="1.600" shape="square"/>
              <pad name="-" x="2.540" y="0.000" drill="0.900" diameter="1.600" shape="round"/>
            </package>
          </packages>
          <symbols>
            <symbol name="BLACKPILL_V31">
              <wire x1="-12.700" y1="-30.480" x2="12.700" y2="-30.480" width="0.254" layer="94"/>
              <wire x1="12.700" y1="-30.480" x2="12.700" y2="30.480" width="0.254" layer="94"/>
              <wire x1="12.700" y1="30.480" x2="-12.700" y2="30.480" width="0.254" layer="94"/>
              <wire x1="-12.700" y1="30.480" x2="-12.700" y2="-30.480" width="0.254" layer="94"/>
              <pin name="PB12" x="-17.780" y="26.670" length="middle" rot="R0"/>
              <pin name="PB13" x="-17.780" y="24.130" length="middle" rot="R0"/>
              <pin name="PB14" x="-17.780" y="21.590" length="middle" rot="R0"/>
              <pin name="PB15" x="-17.780" y="19.050" length="middle" rot="R0"/>
              <pin name="PA8" x="-17.780" y="16.510" length="middle" rot="R0"/>
              <pin name="PA9" x="-17.780" y="13.970" length="middle" rot="R0"/>
              <pin name="PA10" x="-17.780" y="11.430" length="middle" rot="R0"/>
              <pin name="PA11" x="-17.780" y="8.890" length="middle" rot="R0"/>
              <pin name="PA12" x="-17.780" y="6.350" length="middle" rot="R0"/>
              <pin name="PA15" x="-17.780" y="3.810" length="middle" rot="R0"/>
              <pin name="PB3" x="-17.780" y="1.270" length="middle" rot="R0"/>
              <pin name="PB4" x="-17.780" y="-1.270" length="middle" rot="R0"/>
              <pin name="PB5" x="-17.780" y="-3.810" length="middle" rot="R0"/>
              <pin name="PB6" x="-17.780" y="-6.350" length="middle" rot="R0"/>
              <pin name="PB7" x="-17.780" y="-8.890" length="middle" rot="R0"/>
              <pin name="PB8" x="-17.780" y="-11.430" length="middle" rot="R0"/>
              <pin name="PB9" x="-17.780" y="-13.970" length="middle" rot="R0"/>
              <pin name="5V_L" x="-17.780" y="-16.510" length="middle" rot="R0"/>
              <pin name="GND_L" x="-17.780" y="-19.050" length="middle" rot="R0"/>
              <pin name="3V3_L" x="-17.780" y="-21.590" length="middle" rot="R0"/>
              <pin name="SWD_3V3" x="-17.780" y="-24.130" length="middle" rot="R0"/>
              <pin name="SWDIO" x="-17.780" y="-26.670" length="middle" rot="R0"/>
              <pin name="VB" x="17.780" y="26.670" length="middle" rot="R180"/>
              <pin name="PC13" x="17.780" y="24.130" length="middle" rot="R180"/>
              <pin name="PC14" x="17.780" y="21.590" length="middle" rot="R180"/>
              <pin name="PC15" x="17.780" y="19.050" length="middle" rot="R180"/>
              <pin name="NRST" x="17.780" y="16.510" length="middle" rot="R180"/>
              <pin name="PA0" x="17.780" y="13.970" length="middle" rot="R180"/>
              <pin name="PA1" x="17.780" y="11.430" length="middle" rot="R180"/>
              <pin name="PA2" x="17.780" y="8.890" length="middle" rot="R180"/>
              <pin name="PA3" x="17.780" y="6.350" length="middle" rot="R180"/>
              <pin name="PA4" x="17.780" y="3.810" length="middle" rot="R180"/>
              <pin name="PA5" x="17.780" y="1.270" length="middle" rot="R180"/>
              <pin name="PA6" x="17.780" y="-1.270" length="middle" rot="R180"/>
              <pin name="PA7" x="17.780" y="-3.810" length="middle" rot="R180"/>
              <pin name="PB0" x="17.780" y="-6.350" length="middle" rot="R180"/>
              <pin name="PB1" x="17.780" y="-8.890" length="middle" rot="R180"/>
              <pin name="PB2" x="17.780" y="-11.430" length="middle" rot="R180"/>
              <pin name="PB10" x="17.780" y="-13.970" length="middle" rot="R180"/>
              <pin name="3V3_R" x="17.780" y="-16.510" length="middle" rot="R180"/>
              <pin name="GND_R" x="17.780" y="-19.050" length="middle" rot="R180"/>
              <pin name="5V_R" x="17.780" y="-21.590" length="middle" rot="R180"/>
              <pin name="SWCLK" x="17.780" y="-24.130" length="middle" rot="R180"/>
              <pin name="SWD_GND" x="17.780" y="-26.670" length="middle" rot="R180"/>
              <text x="-12.700" y="31.750" size="1.778" layer="95">&gt;NAME</text>
              <text x="-12.700" y="-33.020" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="BMI088_SHUTTLE3">
              <wire x1="-10.160" y1="-13.970" x2="10.160" y2="-13.970" width="0.254" layer="94"/>
              <wire x1="10.160" y1="-13.970" x2="10.160" y2="13.970" width="0.254" layer="94"/>
              <wire x1="10.160" y1="13.970" x2="-10.160" y2="13.970" width="0.254" layer="94"/>
              <wire x1="-10.160" y1="13.970" x2="-10.160" y2="-13.970" width="0.254" layer="94"/>
              <pin name="VDD" x="-15.240" y="10.160" length="middle" rot="R0"/>
              <pin name="VDDIO" x="-15.240" y="7.620" length="middle" rot="R0"/>
              <pin name="GND" x="-15.240" y="5.080" length="middle" rot="R0"/>
              <pin name="GPIO0" x="-15.240" y="2.540" length="middle" rot="R0"/>
              <pin name="GPIO1" x="-15.240" y="0.000" length="middle" rot="R0"/>
              <pin name="INT1" x="-15.240" y="-2.540" length="middle" rot="R0"/>
              <pin name="INT2" x="-15.240" y="-5.080" length="middle" rot="R0"/>
              <pin name="CS" x="15.240" y="10.160" length="middle" rot="R180"/>
              <pin name="SCL" x="15.240" y="7.620" length="middle" rot="R180"/>
              <pin name="SDO" x="15.240" y="5.080" length="middle" rot="R180"/>
              <pin name="SDA" x="15.240" y="2.540" length="middle" rot="R180"/>
              <pin name="CSB2" x="15.240" y="0.000" length="middle" rot="R180"/>
              <pin name="PS" x="15.240" y="-2.540" length="middle" rot="R180"/>
              <pin name="GPIO6" x="15.240" y="-5.080" length="middle" rot="R180"/>
              <pin name="GPIO7" x="15.240" y="-7.620" length="middle" rot="R180"/>
              <pin name="PROM_RW" x="15.240" y="-10.160" length="middle" rot="R180"/>
              <text x="-10.160" y="15.240" size="1.778" layer="95">&gt;NAME</text>
              <text x="-10.160" y="-16.510" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="E22_400T30D">
              <wire x1="-10.160" y1="-11.430" x2="10.160" y2="-11.430" width="0.254" layer="94"/>
              <wire x1="10.160" y1="-11.430" x2="10.160" y2="11.430" width="0.254" layer="94"/>
              <wire x1="10.160" y1="11.430" x2="-10.160" y2="11.430" width="0.254" layer="94"/>
              <wire x1="-10.160" y1="11.430" x2="-10.160" y2="-11.430" width="0.254" layer="94"/>
              <pin name="M0" x="15.240" y="7.620" length="middle" rot="R180"/>
              <pin name="M1" x="15.240" y="5.080" length="middle" rot="R180"/>
              <pin name="RXD" x="15.240" y="2.540" length="middle" rot="R180"/>
              <pin name="TXD" x="15.240" y="0.000" length="middle" rot="R180"/>
              <pin name="AUX" x="15.240" y="-2.540" length="middle" rot="R180"/>
              <pin name="VCC" x="15.240" y="-5.080" length="middle" rot="R180"/>
              <pin name="GND" x="15.240" y="-7.620" length="middle" rot="R180"/>
              <text x="-10.160" y="12.700" size="1.778" layer="95">&gt;NAME</text>
              <text x="-10.160" y="-13.970" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="GY63_MS5611">
              <wire x1="-10.160" y1="-11.430" x2="10.160" y2="-11.430" width="0.254" layer="94"/>
              <wire x1="10.160" y1="-11.430" x2="10.160" y2="11.430" width="0.254" layer="94"/>
              <wire x1="10.160" y1="11.430" x2="-10.160" y2="11.430" width="0.254" layer="94"/>
              <wire x1="-10.160" y1="11.430" x2="-10.160" y2="-11.430" width="0.254" layer="94"/>
              <pin name="VCC" x="15.240" y="7.620" length="middle" rot="R180"/>
              <pin name="GND" x="15.240" y="5.080" length="middle" rot="R180"/>
              <pin name="SCL" x="15.240" y="2.540" length="middle" rot="R180"/>
              <pin name="SDA" x="15.240" y="0.000" length="middle" rot="R180"/>
              <pin name="CSB" x="15.240" y="-2.540" length="middle" rot="R180"/>
              <pin name="SDO" x="15.240" y="-5.080" length="middle" rot="R180"/>
              <pin name="PS" x="15.240" y="-7.620" length="middle" rot="R180"/>
              <text x="-10.160" y="12.700" size="1.778" layer="95">&gt;NAME</text>
              <text x="-10.160" y="-13.970" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="INA219_MOD">
              <wire x1="-10.160" y1="-10.160" x2="10.160" y2="-10.160" width="0.254" layer="94"/>
              <wire x1="10.160" y1="-10.160" x2="10.160" y2="10.160" width="0.254" layer="94"/>
              <wire x1="10.160" y1="10.160" x2="-10.160" y2="10.160" width="0.254" layer="94"/>
              <wire x1="-10.160" y1="10.160" x2="-10.160" y2="-10.160" width="0.254" layer="94"/>
              <pin name="VCC" x="15.240" y="6.350" length="middle" rot="R180"/>
              <pin name="GND" x="15.240" y="3.810" length="middle" rot="R180"/>
              <pin name="SCL" x="15.240" y="1.270" length="middle" rot="R180"/>
              <pin name="SDA" x="15.240" y="-1.270" length="middle" rot="R180"/>
              <pin name="VIN-" x="15.240" y="-3.810" length="middle" rot="R180"/>
              <pin name="VIN+" x="15.240" y="-6.350" length="middle" rot="R180"/>
              <text x="-10.160" y="11.430" size="1.778" layer="95">&gt;NAME</text>
              <text x="-10.160" y="-12.700" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="GY_NEO7MV">
              <wire x1="-10.160" y1="-8.890" x2="10.160" y2="-8.890" width="0.254" layer="94"/>
              <wire x1="10.160" y1="-8.890" x2="10.160" y2="8.890" width="0.254" layer="94"/>
              <wire x1="10.160" y1="8.890" x2="-10.160" y2="8.890" width="0.254" layer="94"/>
              <wire x1="-10.160" y1="8.890" x2="-10.160" y2="-8.890" width="0.254" layer="94"/>
              <pin name="VCC" x="15.240" y="5.080" length="middle" rot="R180"/>
              <pin name="RX" x="15.240" y="2.540" length="middle" rot="R180"/>
              <pin name="TX" x="15.240" y="0.000" length="middle" rot="R180"/>
              <pin name="GND" x="15.240" y="-2.540" length="middle" rot="R180"/>
              <pin name="PPS" x="15.240" y="-5.080" length="middle" rot="R180"/>
              <text x="-10.160" y="10.160" size="1.778" layer="95">&gt;NAME</text>
              <text x="-10.160" y="-11.430" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="MICROSD_MOD">
              <wire x1="-10.160" y1="-10.160" x2="10.160" y2="-10.160" width="0.254" layer="94"/>
              <wire x1="10.160" y1="-10.160" x2="10.160" y2="10.160" width="0.254" layer="94"/>
              <wire x1="10.160" y1="10.160" x2="-10.160" y2="10.160" width="0.254" layer="94"/>
              <wire x1="-10.160" y1="10.160" x2="-10.160" y2="-10.160" width="0.254" layer="94"/>
              <pin name="VCC" x="15.240" y="6.350" length="middle" rot="R180"/>
              <pin name="GND" x="15.240" y="3.810" length="middle" rot="R180"/>
              <pin name="MISO" x="15.240" y="1.270" length="middle" rot="R180"/>
              <pin name="MOSI" x="15.240" y="-1.270" length="middle" rot="R180"/>
              <pin name="SCK" x="15.240" y="-3.810" length="middle" rot="R180"/>
              <pin name="CS" x="15.240" y="-6.350" length="middle" rot="R180"/>
              <text x="-10.160" y="11.430" size="1.778" layer="95">&gt;NAME</text>
              <text x="-10.160" y="-12.700" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="TO220_5V">
              <wire x1="-7.620" y1="-5.080" x2="7.620" y2="-5.080" width="0.254" layer="94"/>
              <wire x1="7.620" y1="-5.080" x2="7.620" y2="5.080" width="0.254" layer="94"/>
              <wire x1="7.620" y1="5.080" x2="-7.620" y2="5.080" width="0.254" layer="94"/>
              <wire x1="-7.620" y1="5.080" x2="-7.620" y2="-5.080" width="0.254" layer="94"/>
              <pin name="IN" x="-12.700" y="2.540" length="middle" rot="R0"/>
              <pin name="GND" x="-12.700" y="-2.540" length="middle" rot="R0"/>
              <pin name="OUT" x="12.700" y="2.540" length="middle" rot="R180"/>
              <text x="-7.620" y="6.350" size="1.778" layer="95">&gt;NAME</text>
              <text x="-7.620" y="-7.620" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="KF301_2P">
              <wire x1="-5.080" y1="-2.540" x2="5.080" y2="-2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="-2.540" x2="5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="2.540" x2="-5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="-5.080" y1="2.540" x2="-5.080" y2="-2.540" width="0.254" layer="94"/>
              <pin name="1" x="-10.160" y="0.000" length="middle" rot="R0"/>
              <pin name="2" x="10.160" y="0.000" length="middle" rot="R180"/>
              <text x="-5.080" y="3.810" size="1.778" layer="95">&gt;NAME</text>
              <text x="-5.080" y="-5.080" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="HDR_3P_SWD">
              <wire x1="-10.160" y1="-6.350" x2="10.160" y2="-6.350" width="0.254" layer="94"/>
              <wire x1="10.160" y1="-6.350" x2="10.160" y2="6.350" width="0.254" layer="94"/>
              <wire x1="10.160" y1="6.350" x2="-10.160" y2="6.350" width="0.254" layer="94"/>
              <wire x1="-10.160" y1="6.350" x2="-10.160" y2="-6.350" width="0.254" layer="94"/>
              <pin name="SWDIO" x="15.240" y="2.540" length="middle" rot="R180"/>
              <pin name="SWCLK" x="15.240" y="0.000" length="middle" rot="R180"/>
              <pin name="GND" x="15.240" y="-2.540" length="middle" rot="R180"/>
              <text x="-10.160" y="7.620" size="1.778" layer="95">&gt;NAME</text>
              <text x="-10.160" y="-8.890" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="R_AXIAL_762">
              <wire x1="-5.080" y1="-2.540" x2="5.080" y2="-2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="-2.540" x2="5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="2.540" x2="-5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="-5.080" y1="2.540" x2="-5.080" y2="-2.540" width="0.254" layer="94"/>
              <pin name="1" x="-10.160" y="0.000" length="middle" rot="R0"/>
              <pin name="2" x="10.160" y="0.000" length="middle" rot="R180"/>
              <text x="-5.080" y="3.810" size="1.778" layer="95">&gt;NAME</text>
              <text x="-5.080" y="-5.080" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="C_CER_508">
              <wire x1="-5.080" y1="-2.540" x2="5.080" y2="-2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="-2.540" x2="5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="2.540" x2="-5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="-5.080" y1="2.540" x2="-5.080" y2="-2.540" width="0.254" layer="94"/>
              <pin name="1" x="-10.160" y="0.000" length="middle" rot="R0"/>
              <pin name="2" x="10.160" y="0.000" length="middle" rot="R180"/>
              <text x="-5.080" y="3.810" size="1.778" layer="95">&gt;NAME</text>
              <text x="-5.080" y="-5.080" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="C_ELEC_254">
              <wire x1="-5.080" y1="-2.540" x2="5.080" y2="-2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="-2.540" x2="5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="2.540" x2="-5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="-5.080" y1="2.540" x2="-5.080" y2="-2.540" width="0.254" layer="94"/>
              <pin name="+" x="-10.160" y="0.000" length="middle" rot="R0"/>
              <pin name="-" x="10.160" y="0.000" length="middle" rot="R180"/>
              <text x="-5.080" y="3.810" size="1.778" layer="95">&gt;NAME</text>
              <text x="-5.080" y="-5.080" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="C_ELEC_508">
              <wire x1="-5.080" y1="-2.540" x2="5.080" y2="-2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="-2.540" x2="5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="2.540" x2="-5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="-5.080" y1="2.540" x2="-5.080" y2="-2.540" width="0.254" layer="94"/>
              <pin name="+" x="-10.160" y="0.000" length="middle" rot="R0"/>
              <pin name="-" x="10.160" y="0.000" length="middle" rot="R180"/>
              <text x="-5.080" y="3.810" size="1.778" layer="95">&gt;NAME</text>
              <text x="-5.080" y="-5.080" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="BUZZER_762">
              <wire x1="-5.080" y1="-2.540" x2="5.080" y2="-2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="-2.540" x2="5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="2.540" x2="-5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="-5.080" y1="2.540" x2="-5.080" y2="-2.540" width="0.254" layer="94"/>
              <pin name="+" x="-10.160" y="0.000" length="middle" rot="R0"/>
              <pin name="-" x="10.160" y="0.000" length="middle" rot="R180"/>
              <text x="-5.080" y="3.810" size="1.778" layer="95">&gt;NAME</text>
              <text x="-5.080" y="-5.080" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
            <symbol name="LED_5MM">
              <wire x1="-5.080" y1="-2.540" x2="5.080" y2="-2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="-2.540" x2="5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="5.080" y1="2.540" x2="-5.080" y2="2.540" width="0.254" layer="94"/>
              <wire x1="-5.080" y1="2.540" x2="-5.080" y2="-2.540" width="0.254" layer="94"/>
              <pin name="+" x="-10.160" y="0.000" length="middle" rot="R0"/>
              <pin name="-" x="10.160" y="0.000" length="middle" rot="R180"/>
              <text x="-5.080" y="3.810" size="1.778" layer="95">&gt;NAME</text>
              <text x="-5.080" y="-5.080" size="1.524" layer="96">&gt;VALUE</text>
            </symbol>
          </symbols>
          <devicesets>
            <deviceset name="BLACKPILL_V31" prefix="U">
              <gates>
                <gate name="G$1" symbol="BLACKPILL_V31" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="BLACKPILL_V31">
                  <connects>
                    <connect gate="G$1" pin="PB12" pad="PB12"/>
                    <connect gate="G$1" pin="PB13" pad="PB13"/>
                    <connect gate="G$1" pin="PB14" pad="PB14"/>
                    <connect gate="G$1" pin="PB15" pad="PB15"/>
                    <connect gate="G$1" pin="PA8" pad="PA8"/>
                    <connect gate="G$1" pin="PA9" pad="PA9"/>
                    <connect gate="G$1" pin="PA10" pad="PA10"/>
                    <connect gate="G$1" pin="PA11" pad="PA11"/>
                    <connect gate="G$1" pin="PA12" pad="PA12"/>
                    <connect gate="G$1" pin="PA15" pad="PA15"/>
                    <connect gate="G$1" pin="PB3" pad="PB3"/>
                    <connect gate="G$1" pin="PB4" pad="PB4"/>
                    <connect gate="G$1" pin="PB5" pad="PB5"/>
                    <connect gate="G$1" pin="PB6" pad="PB6"/>
                    <connect gate="G$1" pin="PB7" pad="PB7"/>
                    <connect gate="G$1" pin="PB8" pad="PB8"/>
                    <connect gate="G$1" pin="PB9" pad="PB9"/>
                    <connect gate="G$1" pin="5V_L" pad="5V_L"/>
                    <connect gate="G$1" pin="GND_L" pad="GND_L"/>
                    <connect gate="G$1" pin="3V3_L" pad="3V3_L"/>
                    <connect gate="G$1" pin="SWD_3V3" pad="SWD_3V3"/>
                    <connect gate="G$1" pin="SWDIO" pad="SWDIO"/>
                    <connect gate="G$1" pin="VB" pad="VB"/>
                    <connect gate="G$1" pin="PC13" pad="PC13"/>
                    <connect gate="G$1" pin="PC14" pad="PC14"/>
                    <connect gate="G$1" pin="PC15" pad="PC15"/>
                    <connect gate="G$1" pin="NRST" pad="NRST"/>
                    <connect gate="G$1" pin="PA0" pad="PA0"/>
                    <connect gate="G$1" pin="PA1" pad="PA1"/>
                    <connect gate="G$1" pin="PA2" pad="PA2"/>
                    <connect gate="G$1" pin="PA3" pad="PA3"/>
                    <connect gate="G$1" pin="PA4" pad="PA4"/>
                    <connect gate="G$1" pin="PA5" pad="PA5"/>
                    <connect gate="G$1" pin="PA6" pad="PA6"/>
                    <connect gate="G$1" pin="PA7" pad="PA7"/>
                    <connect gate="G$1" pin="PB0" pad="PB0"/>
                    <connect gate="G$1" pin="PB1" pad="PB1"/>
                    <connect gate="G$1" pin="PB2" pad="PB2"/>
                    <connect gate="G$1" pin="PB10" pad="PB10"/>
                    <connect gate="G$1" pin="3V3_R" pad="3V3_R"/>
                    <connect gate="G$1" pin="GND_R" pad="GND_R"/>
                    <connect gate="G$1" pin="5V_R" pad="5V_R"/>
                    <connect gate="G$1" pin="SWCLK" pad="SWCLK"/>
                    <connect gate="G$1" pin="SWD_GND" pad="SWD_GND"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="BMI088_SHUTTLE3" prefix="U">
              <gates>
                <gate name="G$1" symbol="BMI088_SHUTTLE3" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="BMI088_SHUTTLE3">
                  <connects>
                    <connect gate="G$1" pin="VDD" pad="VDD"/>
                    <connect gate="G$1" pin="VDDIO" pad="VDDIO"/>
                    <connect gate="G$1" pin="GND" pad="GND"/>
                    <connect gate="G$1" pin="GPIO0" pad="GPIO0"/>
                    <connect gate="G$1" pin="GPIO1" pad="GPIO1"/>
                    <connect gate="G$1" pin="INT1" pad="INT1"/>
                    <connect gate="G$1" pin="INT2" pad="INT2"/>
                    <connect gate="G$1" pin="CS" pad="CS"/>
                    <connect gate="G$1" pin="SCL" pad="SCL"/>
                    <connect gate="G$1" pin="SDO" pad="SDO"/>
                    <connect gate="G$1" pin="SDA" pad="SDA"/>
                    <connect gate="G$1" pin="CSB2" pad="CSB2"/>
                    <connect gate="G$1" pin="PS" pad="PS"/>
                    <connect gate="G$1" pin="GPIO6" pad="GPIO6"/>
                    <connect gate="G$1" pin="GPIO7" pad="GPIO7"/>
                    <connect gate="G$1" pin="PROM_RW" pad="PROM_RW"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="E22_400T30D" prefix="U">
              <gates>
                <gate name="G$1" symbol="E22_400T30D" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="E22_400T30D">
                  <connects>
                    <connect gate="G$1" pin="M0" pad="M0"/>
                    <connect gate="G$1" pin="M1" pad="M1"/>
                    <connect gate="G$1" pin="RXD" pad="RXD"/>
                    <connect gate="G$1" pin="TXD" pad="TXD"/>
                    <connect gate="G$1" pin="AUX" pad="AUX"/>
                    <connect gate="G$1" pin="VCC" pad="VCC"/>
                    <connect gate="G$1" pin="GND" pad="GND"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="GY63_MS5611" prefix="U">
              <gates>
                <gate name="G$1" symbol="GY63_MS5611" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="GY63_MS5611">
                  <connects>
                    <connect gate="G$1" pin="VCC" pad="VCC"/>
                    <connect gate="G$1" pin="GND" pad="GND"/>
                    <connect gate="G$1" pin="SCL" pad="SCL"/>
                    <connect gate="G$1" pin="SDA" pad="SDA"/>
                    <connect gate="G$1" pin="CSB" pad="CSB"/>
                    <connect gate="G$1" pin="SDO" pad="SDO"/>
                    <connect gate="G$1" pin="PS" pad="PS"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="INA219_MOD" prefix="U">
              <gates>
                <gate name="G$1" symbol="INA219_MOD" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="INA219_MOD">
                  <connects>
                    <connect gate="G$1" pin="VCC" pad="VCC"/>
                    <connect gate="G$1" pin="GND" pad="GND"/>
                    <connect gate="G$1" pin="SCL" pad="SCL"/>
                    <connect gate="G$1" pin="SDA" pad="SDA"/>
                    <connect gate="G$1" pin="VIN-" pad="VIN-"/>
                    <connect gate="G$1" pin="VIN+" pad="VIN+"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="GY_NEO7MV" prefix="U">
              <gates>
                <gate name="G$1" symbol="GY_NEO7MV" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="GY_NEO7MV">
                  <connects>
                    <connect gate="G$1" pin="VCC" pad="VCC"/>
                    <connect gate="G$1" pin="RX" pad="RX"/>
                    <connect gate="G$1" pin="TX" pad="TX"/>
                    <connect gate="G$1" pin="GND" pad="GND"/>
                    <connect gate="G$1" pin="PPS" pad="PPS"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="MICROSD_MOD" prefix="U">
              <gates>
                <gate name="G$1" symbol="MICROSD_MOD" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="MICROSD_MOD">
                  <connects>
                    <connect gate="G$1" pin="VCC" pad="VCC"/>
                    <connect gate="G$1" pin="GND" pad="GND"/>
                    <connect gate="G$1" pin="MISO" pad="MISO"/>
                    <connect gate="G$1" pin="MOSI" pad="MOSI"/>
                    <connect gate="G$1" pin="SCK" pad="SCK"/>
                    <connect gate="G$1" pin="CS" pad="CS"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="TO220_5V" prefix="U">
              <gates>
                <gate name="G$1" symbol="TO220_5V" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="TO220_5V">
                  <connects>
                    <connect gate="G$1" pin="IN" pad="IN"/>
                    <connect gate="G$1" pin="GND" pad="GND"/>
                    <connect gate="G$1" pin="OUT" pad="OUT"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="KF301_2P" prefix="U">
              <gates>
                <gate name="G$1" symbol="KF301_2P" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="KF301_2P">
                  <connects>
                    <connect gate="G$1" pin="1" pad="1"/>
                    <connect gate="G$1" pin="2" pad="2"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="HDR_3P_SWD" prefix="U">
              <gates>
                <gate name="G$1" symbol="HDR_3P_SWD" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="HDR_3P_SWD">
                  <connects>
                    <connect gate="G$1" pin="SWDIO" pad="SWDIO"/>
                    <connect gate="G$1" pin="SWCLK" pad="SWCLK"/>
                    <connect gate="G$1" pin="GND" pad="GND"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="R_AXIAL_762" prefix="U">
              <gates>
                <gate name="G$1" symbol="R_AXIAL_762" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="R_AXIAL_762">
                  <connects>
                    <connect gate="G$1" pin="1" pad="1"/>
                    <connect gate="G$1" pin="2" pad="2"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="C_CER_508" prefix="U">
              <gates>
                <gate name="G$1" symbol="C_CER_508" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="C_CER_508">
                  <connects>
                    <connect gate="G$1" pin="1" pad="1"/>
                    <connect gate="G$1" pin="2" pad="2"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="C_ELEC_254" prefix="U">
              <gates>
                <gate name="G$1" symbol="C_ELEC_254" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="C_ELEC_254">
                  <connects>
                    <connect gate="G$1" pin="+" pad="+"/>
                    <connect gate="G$1" pin="-" pad="-"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="C_ELEC_508" prefix="U">
              <gates>
                <gate name="G$1" symbol="C_ELEC_508" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="C_ELEC_508">
                  <connects>
                    <connect gate="G$1" pin="+" pad="+"/>
                    <connect gate="G$1" pin="-" pad="-"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="BUZZER_762" prefix="U">
              <gates>
                <gate name="G$1" symbol="BUZZER_762" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="BUZZER_762">
                  <connects>
                    <connect gate="G$1" pin="+" pad="+"/>
                    <connect gate="G$1" pin="-" pad="-"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
            <deviceset name="LED_5MM" prefix="U">
              <gates>
                <gate name="G$1" symbol="LED_5MM" x="0" y="0"/>
              </gates>
              <devices>
                <device name="" package="LED_5MM">
                  <connects>
                    <connect gate="G$1" pin="+" pad="+"/>
                    <connect gate="G$1" pin="-" pad="-"/>
                  </connects>
                  <technologies>
                    <technology name=""/>
                  </technologies>
                </device>
              </devices>
            </deviceset>
          </devicesets>
        </library>
      </libraries>
      <classes>
        <class number="0" name="default" width="0.35" drill="0.4"/>
        <class number="1" name="power" width="1.27" drill="0.5"/>
      </classes>
      <parts>
        <part name="J_BAT" library="payload_lib" deviceset="KF301_2P" device="" value="2S_18650 (6.0-8.4V)"/>
        <part name="J_SW" library="payload_lib" deviceset="KF301_2P" device="" value="DC131_DPST_SW"/>
        <part name="U_INA" library="payload_lib" deviceset="INA219_MOD" device="" value="INA219 (0x40)"/>
        <part name="U_REG" library="payload_lib" deviceset="TO220_5V" device="" value="L4940V5 / L7805"/>
        <part name="C_REG_IN" library="payload_lib" deviceset="C_CER_508" device="" value="100nF (330nF 7805)"/>
        <part name="C_REG_OUT1" library="payload_lib" deviceset="C_ELEC_254" device="" value="100uF/16V"/>
        <part name="C_REG_OUT2" library="payload_lib" deviceset="C_CER_508" device="" value="100nF"/>
        <part name="R1" library="payload_lib" deviceset="R_AXIAL_762" device="" value="20k 1%"/>
        <part name="R2" library="payload_lib" deviceset="R_AXIAL_762" device="" value="10k 1%"/>
        <part name="C_ADC" library="payload_lib" deviceset="C_CER_508" device="" value="100nF"/>
        <part name="U_SD" library="payload_lib" deviceset="MICROSD_MOD" device="" value="MicroSD (5V! SPI2)"/>
        <part name="C_SD1" library="payload_lib" deviceset="C_ELEC_254" device="" value="100uF/16V"/>
        <part name="C_SD2" library="payload_lib" deviceset="C_CER_508" device="" value="100nF"/>
        <part name="U_GPS" library="payload_lib" deviceset="GY_NEO7MV" device="" value="GY-NEO7MV (5V)"/>
        <part name="C_GPS1" library="payload_lib" deviceset="C_ELEC_254" device="" value="100uF/16V"/>
        <part name="U_MCU" library="payload_lib" deviceset="BLACKPILL_V31" device="" value="STM32F411 BlackPill"/>
        <part name="J_SWD" library="payload_lib" deviceset="HDR_3P_SWD" device="" value="ST-LINK (NO 3.3V!)"/>
        <part name="U_IMU" library="payload_lib" deviceset="BMI088_SHUTTLE3" device="" value="BMI088 Shuttle 3.0"/>
        <part name="U_BARO" library="payload_lib" deviceset="GY63_MS5611" device="" value="GY-63 MS5611 (0x77)"/>
        <part name="BZ1" library="payload_lib" deviceset="BUZZER_762" device="" value="Buzzer 3.3V Active"/>
        <part name="R3" library="payload_lib" deviceset="R_AXIAL_762" device="" value="330R"/>
        <part name="D1" library="payload_lib" deviceset="LED_5MM" device="" value="LED_STAT1"/>
        <part name="R4" library="payload_lib" deviceset="R_AXIAL_762" device="" value="330R"/>
        <part name="D2" library="payload_lib" deviceset="LED_5MM" device="" value="LED_STAT2"/>
        <part name="U_LORA" library="payload_lib" deviceset="E22_400T30D" device="" value="E22-400T30D (30dBm)"/>
        <part name="C_LORA1" library="payload_lib" deviceset="C_ELEC_508" device="" value="470uF/16V"/>
        <part name="C_LORA2" library="payload_lib" deviceset="C_CER_508" device="" value="100nF"/>
      </parts>
      <sheets>
        <sheet>
          <plain>
            <text x="15.24" y="256.54" size="3.81" layer="97">TEKNOFEST HIGH-ALTITUDE ROCKET PAYLOAD — FULL SCHEMATIC (STM32F411 + BMI088 + MS5611 + INA219 + NEO-7M + SD + E22-30dBm)</text>
            <text x="15.24" y="250.00" size="2.0" layer="97">CRITICAL RULES: 1) PA4=20k/10k divider (8.4V-&gt;2.80V)  2) BMI088 Shuttle 3.0 = 1.27mm pitch, SDO=3.3V (0x19/0x69)  3) MicroSD=5V!  4) ST-LINK 3.3V NC!  5) L4940V5/L7805 Heatsink!</text>
          </plain>
          <instances>
            <instance part="J_BAT" gate="G$1" x="30.480" y="233.680"/>
            <instance part="J_SW" gate="G$1" x="86.360" y="233.680"/>
            <instance part="U_INA" gate="G$1" x="142.240" y="231.140"/>
            <instance part="U_REG" gate="G$1" x="213.360" y="231.140"/>
            <instance part="C_REG_IN" gate="G$1" x="198.120" y="200.660"/>
            <instance part="C_REG_OUT1" gate="G$1" x="254.000" y="200.660"/>
            <instance part="C_REG_OUT2" gate="G$1" x="309.880" y="200.660"/>
            <instance part="R1" gate="G$1" x="30.480" y="177.800"/>
            <instance part="R2" gate="G$1" x="86.360" y="177.800"/>
            <instance part="C_ADC" gate="G$1" x="142.240" y="177.800"/>
            <instance part="U_SD" gate="G$1" x="30.480" y="124.460"/>
            <instance part="C_SD1" gate="G$1" x="91.440" y="132.080"/>
            <instance part="C_SD2" gate="G$1" x="91.440" y="111.760"/>
            <instance part="U_GPS" gate="G$1" x="30.480" y="63.500"/>
            <instance part="C_GPS1" gate="G$1" x="96.520" y="63.500"/>
            <instance part="U_MCU" gate="G$1" x="198.120" y="114.300"/>
            <instance part="J_SWD" gate="G$1" x="198.120" y="27.940"/>
            <instance part="U_IMU" gate="G$1" x="312.420" y="154.940"/>
            <instance part="U_BARO" gate="G$1" x="312.420" y="104.140"/>
            <instance part="BZ1" gate="G$1" x="274.320" y="17.780"/>
            <instance part="R3" gate="G$1" x="335.280" y="25.400"/>
            <instance part="D1" gate="G$1" x="391.160" y="25.400"/>
            <instance part="R4" gate="G$1" x="335.280" y="10.160"/>
            <instance part="D2" gate="G$1" x="391.160" y="10.160"/>
            <instance part="U_LORA" gate="G$1" x="312.420" y="55.880"/>
            <instance part="C_LORA1" gate="G$1" x="381.000" y="63.500"/>
            <instance part="C_LORA2" gate="G$1" x="381.000" y="43.180"/>
          </instances>
          <nets>
            <net name="IMU_INT1" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PA8"/>
                <wire x1="180.340" y1="130.810" x2="172.720" y2="130.810" width="0.254" layer="91"/>
                <label x="173.220" y="131.310" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="INT1"/>
                <wire x1="297.180" y1="152.400" x2="289.560" y2="152.400" width="0.254" layer="91"/>
                <label x="290.060" y="152.900" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="IMU_INT2" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB3"/>
                <wire x1="180.340" y1="115.570" x2="172.720" y2="115.570" width="0.254" layer="91"/>
                <label x="173.220" y="116.070" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="INT2"/>
                <wire x1="297.180" y1="149.860" x2="289.560" y2="149.860" width="0.254" layer="91"/>
                <label x="290.060" y="150.360" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="I2C1_SCL" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB8"/>
                <wire x1="180.340" y1="102.870" x2="172.720" y2="102.870" width="0.254" layer="91"/>
                <label x="173.220" y="103.370" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="SCL"/>
                <wire x1="327.660" y1="162.560" x2="335.280" y2="162.560" width="0.254" layer="91"/>
                <label x="328.160" y="163.060" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_BARO" gate="G$1" pin="SCL"/>
                <wire x1="327.660" y1="106.680" x2="335.280" y2="106.680" width="0.254" layer="91"/>
                <label x="328.160" y="107.180" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_INA" gate="G$1" pin="SCL"/>
                <wire x1="157.480" y1="232.410" x2="165.100" y2="232.410" width="0.254" layer="91"/>
                <label x="157.980" y="232.910" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="I2C1_SDA" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB9"/>
                <wire x1="180.340" y1="100.330" x2="172.720" y2="100.330" width="0.254" layer="91"/>
                <label x="173.220" y="100.830" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="SDA"/>
                <wire x1="327.660" y1="157.480" x2="335.280" y2="157.480" width="0.254" layer="91"/>
                <label x="328.160" y="157.980" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_BARO" gate="G$1" pin="SDA"/>
                <wire x1="327.660" y1="104.140" x2="335.280" y2="104.140" width="0.254" layer="91"/>
                <label x="328.160" y="104.640" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_INA" gate="G$1" pin="SDA"/>
                <wire x1="157.480" y1="229.870" x2="165.100" y2="229.870" width="0.254" layer="91"/>
                <label x="157.980" y="230.370" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="SWDIO" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="SWDIO"/>
                <wire x1="180.340" y1="87.630" x2="172.720" y2="87.630" width="0.254" layer="91"/>
                <label x="173.220" y="88.130" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="J_SWD" gate="G$1" pin="SWDIO"/>
                <wire x1="213.360" y1="30.480" x2="220.980" y2="30.480" width="0.254" layer="91"/>
                <label x="213.860" y="30.980" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="SWCLK" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="SWCLK"/>
                <wire x1="215.900" y1="90.170" x2="223.520" y2="90.170" width="0.254" layer="91"/>
                <label x="216.400" y="90.670" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="J_SWD" gate="G$1" pin="SWCLK"/>
                <wire x1="213.360" y1="27.940" x2="220.980" y2="27.940" width="0.254" layer="91"/>
                <label x="213.860" y="28.440" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="SD_CS" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB12"/>
                <wire x1="180.340" y1="140.970" x2="172.720" y2="140.970" width="0.254" layer="91"/>
                <label x="173.220" y="141.470" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_SD" gate="G$1" pin="CS"/>
                <wire x1="45.720" y1="118.110" x2="53.340" y2="118.110" width="0.254" layer="91"/>
                <label x="46.220" y="118.610" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="SD_SCK" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB13"/>
                <wire x1="180.340" y1="138.430" x2="172.720" y2="138.430" width="0.254" layer="91"/>
                <label x="173.220" y="138.930" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_SD" gate="G$1" pin="SCK"/>
                <wire x1="45.720" y1="120.650" x2="53.340" y2="120.650" width="0.254" layer="91"/>
                <label x="46.220" y="121.150" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="SD_MISO" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB14"/>
                <wire x1="180.340" y1="135.890" x2="172.720" y2="135.890" width="0.254" layer="91"/>
                <label x="173.220" y="136.390" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_SD" gate="G$1" pin="MISO"/>
                <wire x1="45.720" y1="125.730" x2="53.340" y2="125.730" width="0.254" layer="91"/>
                <label x="46.220" y="126.230" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="SD_MOSI" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB15"/>
                <wire x1="180.340" y1="133.350" x2="172.720" y2="133.350" width="0.254" layer="91"/>
                <label x="173.220" y="133.850" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_SD" gate="G$1" pin="MOSI"/>
                <wire x1="45.720" y1="123.190" x2="53.340" y2="123.190" width="0.254" layer="91"/>
                <label x="46.220" y="123.690" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="GPS_RX" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PA9"/>
                <wire x1="180.340" y1="128.270" x2="172.720" y2="128.270" width="0.254" layer="91"/>
                <label x="173.220" y="128.770" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_GPS" gate="G$1" pin="RX"/>
                <wire x1="45.720" y1="66.040" x2="53.340" y2="66.040" width="0.254" layer="91"/>
                <label x="46.220" y="66.540" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="GPS_TX" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PA10"/>
                <wire x1="180.340" y1="125.730" x2="172.720" y2="125.730" width="0.254" layer="91"/>
                <label x="173.220" y="126.230" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_GPS" gate="G$1" pin="TX"/>
                <wire x1="45.720" y1="63.500" x2="53.340" y2="63.500" width="0.254" layer="91"/>
                <label x="46.220" y="64.000" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="GPS_PPS" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PA1"/>
                <wire x1="215.900" y1="125.730" x2="223.520" y2="125.730" width="0.254" layer="91"/>
                <label x="216.400" y="126.230" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_GPS" gate="G$1" pin="PPS"/>
                <wire x1="45.720" y1="58.420" x2="53.340" y2="58.420" width="0.254" layer="91"/>
                <label x="46.220" y="58.920" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LED1_MCU" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB0"/>
                <wire x1="215.900" y1="107.950" x2="223.520" y2="107.950" width="0.254" layer="91"/>
                <label x="216.400" y="108.450" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="R3" gate="G$1" pin="1"/>
                <wire x1="325.120" y1="25.400" x2="317.500" y2="25.400" width="0.254" layer="91"/>
                <label x="318.000" y="25.900" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LED1_A" class="0">
              <segment>
                <pinref part="R3" gate="G$1" pin="2"/>
                <wire x1="345.440" y1="25.400" x2="353.060" y2="25.400" width="0.254" layer="91"/>
                <label x="345.940" y="25.900" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="D1" gate="G$1" pin="+"/>
                <wire x1="381.000" y1="25.400" x2="373.380" y2="25.400" width="0.254" layer="91"/>
                <label x="373.880" y="25.900" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LED2_MCU" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB1"/>
                <wire x1="215.900" y1="105.410" x2="223.520" y2="105.410" width="0.254" layer="91"/>
                <label x="216.400" y="105.910" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="R4" gate="G$1" pin="1"/>
                <wire x1="325.120" y1="10.160" x2="317.500" y2="10.160" width="0.254" layer="91"/>
                <label x="318.000" y="10.660" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LED2_A" class="0">
              <segment>
                <pinref part="R4" gate="G$1" pin="2"/>
                <wire x1="345.440" y1="10.160" x2="353.060" y2="10.160" width="0.254" layer="91"/>
                <label x="345.940" y="10.660" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="D2" gate="G$1" pin="+"/>
                <wire x1="381.000" y1="10.160" x2="373.380" y2="10.160" width="0.254" layer="91"/>
                <label x="373.880" y="10.660" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="BUZZER" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB7"/>
                <wire x1="180.340" y1="105.410" x2="172.720" y2="105.410" width="0.254" layer="91"/>
                <label x="173.220" y="105.910" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="BZ1" gate="G$1" pin="+"/>
                <wire x1="264.160" y1="17.780" x2="256.540" y2="17.780" width="0.254" layer="91"/>
                <label x="257.040" y="18.280" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="BAT_ADC" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PA4"/>
                <wire x1="215.900" y1="118.110" x2="223.520" y2="118.110" width="0.254" layer="91"/>
                <label x="216.400" y="118.610" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="R1" gate="G$1" pin="2"/>
                <wire x1="40.640" y1="177.800" x2="48.260" y2="177.800" width="0.254" layer="91"/>
                <label x="41.140" y="178.300" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="R2" gate="G$1" pin="1"/>
                <wire x1="76.200" y1="177.800" x2="68.580" y2="177.800" width="0.254" layer="91"/>
                <label x="69.080" y="178.300" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_ADC" gate="G$1" pin="1"/>
                <wire x1="132.080" y1="177.800" x2="124.460" y2="177.800" width="0.254" layer="91"/>
                <label x="124.960" y="178.300" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LORA_RXD" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PA2"/>
                <wire x1="215.900" y1="123.190" x2="223.520" y2="123.190" width="0.254" layer="91"/>
                <label x="216.400" y="123.690" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_LORA" gate="G$1" pin="RXD"/>
                <wire x1="327.660" y1="58.420" x2="335.280" y2="58.420" width="0.254" layer="91"/>
                <label x="328.160" y="58.920" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LORA_TXD" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PA3"/>
                <wire x1="215.900" y1="120.650" x2="223.520" y2="120.650" width="0.254" layer="91"/>
                <label x="216.400" y="121.150" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_LORA" gate="G$1" pin="TXD"/>
                <wire x1="327.660" y1="55.880" x2="335.280" y2="55.880" width="0.254" layer="91"/>
                <label x="328.160" y="56.380" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LORA_M0" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB4"/>
                <wire x1="180.340" y1="113.030" x2="172.720" y2="113.030" width="0.254" layer="91"/>
                <label x="173.220" y="113.530" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_LORA" gate="G$1" pin="M0"/>
                <wire x1="327.660" y1="63.500" x2="335.280" y2="63.500" width="0.254" layer="91"/>
                <label x="328.160" y="64.000" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LORA_M1" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB5"/>
                <wire x1="180.340" y1="110.490" x2="172.720" y2="110.490" width="0.254" layer="91"/>
                <label x="173.220" y="110.990" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_LORA" gate="G$1" pin="M1"/>
                <wire x1="327.660" y1="60.960" x2="335.280" y2="60.960" width="0.254" layer="91"/>
                <label x="328.160" y="61.460" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="LORA_AUX" class="0">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="PB6"/>
                <wire x1="180.340" y1="107.950" x2="172.720" y2="107.950" width="0.254" layer="91"/>
                <label x="173.220" y="108.450" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_LORA" gate="G$1" pin="AUX"/>
                <wire x1="327.660" y1="53.340" x2="335.280" y2="53.340" width="0.254" layer="91"/>
                <label x="328.160" y="53.840" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="VBAT_IN" class="1">
              <segment>
                <pinref part="J_BAT" gate="G$1" pin="1"/>
                <wire x1="20.320" y1="233.680" x2="12.700" y2="233.680" width="0.254" layer="91"/>
                <label x="13.200" y="234.180" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="J_SW" gate="G$1" pin="1"/>
                <wire x1="76.200" y1="233.680" x2="68.580" y2="233.680" width="0.254" layer="91"/>
                <label x="69.080" y="234.180" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="VBAT_SW" class="1">
              <segment>
                <pinref part="J_SW" gate="G$1" pin="2"/>
                <wire x1="96.520" y1="233.680" x2="104.140" y2="233.680" width="0.254" layer="91"/>
                <label x="97.020" y="234.180" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_INA" gate="G$1" pin="VIN+"/>
                <wire x1="157.480" y1="224.790" x2="165.100" y2="224.790" width="0.254" layer="91"/>
                <label x="157.980" y="225.290" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="R1" gate="G$1" pin="1"/>
                <wire x1="20.320" y1="177.800" x2="12.700" y2="177.800" width="0.254" layer="91"/>
                <label x="13.200" y="178.300" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="VREG_IN" class="1">
              <segment>
                <pinref part="U_INA" gate="G$1" pin="VIN-"/>
                <wire x1="157.480" y1="227.330" x2="165.100" y2="227.330" width="0.254" layer="91"/>
                <label x="157.980" y="227.830" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_REG" gate="G$1" pin="IN"/>
                <wire x1="200.660" y1="233.680" x2="193.040" y2="233.680" width="0.254" layer="91"/>
                <label x="193.540" y="234.180" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_REG_IN" gate="G$1" pin="1"/>
                <wire x1="187.960" y1="200.660" x2="180.340" y2="200.660" width="0.254" layer="91"/>
                <label x="180.840" y="201.160" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="+3V3" class="1">
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="3V3_L"/>
                <wire x1="180.340" y1="92.710" x2="172.720" y2="92.710" width="0.254" layer="91"/>
                <label x="173.220" y="93.210" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="3V3_R"/>
                <wire x1="215.900" y1="97.790" x2="223.520" y2="97.790" width="0.254" layer="91"/>
                <label x="216.400" y="98.290" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="VDD"/>
                <wire x1="297.180" y1="165.100" x2="289.560" y2="165.100" width="0.254" layer="91"/>
                <label x="290.060" y="165.600" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="VDDIO"/>
                <wire x1="297.180" y1="162.560" x2="289.560" y2="162.560" width="0.254" layer="91"/>
                <label x="290.060" y="163.060" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="CS"/>
                <wire x1="327.660" y1="165.100" x2="335.280" y2="165.100" width="0.254" layer="91"/>
                <label x="328.160" y="165.600" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="SDO"/>
                <wire x1="327.660" y1="160.020" x2="335.280" y2="160.020" width="0.254" layer="91"/>
                <label x="328.160" y="160.520" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="CSB2"/>
                <wire x1="327.660" y1="154.940" x2="335.280" y2="154.940" width="0.254" layer="91"/>
                <label x="328.160" y="155.440" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="PS"/>
                <wire x1="327.660" y1="152.400" x2="335.280" y2="152.400" width="0.254" layer="91"/>
                <label x="328.160" y="152.900" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_BARO" gate="G$1" pin="VCC"/>
                <wire x1="327.660" y1="111.760" x2="335.280" y2="111.760" width="0.254" layer="91"/>
                <label x="328.160" y="112.260" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_BARO" gate="G$1" pin="PS"/>
                <wire x1="327.660" y1="96.520" x2="335.280" y2="96.520" width="0.254" layer="91"/>
                <label x="328.160" y="97.020" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_INA" gate="G$1" pin="VCC"/>
                <wire x1="157.480" y1="237.490" x2="165.100" y2="237.490" width="0.254" layer="91"/>
                <label x="157.980" y="237.990" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="+5V" class="1">
              <segment>
                <pinref part="U_REG" gate="G$1" pin="OUT"/>
                <wire x1="226.060" y1="233.680" x2="233.680" y2="233.680" width="0.254" layer="91"/>
                <label x="226.560" y="234.180" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_REG_OUT1" gate="G$1" pin="+"/>
                <wire x1="243.840" y1="200.660" x2="236.220" y2="200.660" width="0.254" layer="91"/>
                <label x="236.720" y="201.160" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_REG_OUT2" gate="G$1" pin="1"/>
                <wire x1="299.720" y1="200.660" x2="292.100" y2="200.660" width="0.254" layer="91"/>
                <label x="292.600" y="201.160" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="5V_L"/>
                <wire x1="180.340" y1="97.790" x2="172.720" y2="97.790" width="0.254" layer="91"/>
                <label x="173.220" y="98.290" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="5V_R"/>
                <wire x1="215.900" y1="92.710" x2="223.520" y2="92.710" width="0.254" layer="91"/>
                <label x="216.400" y="93.210" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_LORA" gate="G$1" pin="VCC"/>
                <wire x1="327.660" y1="50.800" x2="335.280" y2="50.800" width="0.254" layer="91"/>
                <label x="328.160" y="51.300" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_LORA1" gate="G$1" pin="+"/>
                <wire x1="370.840" y1="63.500" x2="363.220" y2="63.500" width="0.254" layer="91"/>
                <label x="363.720" y="64.000" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_LORA2" gate="G$1" pin="1"/>
                <wire x1="370.840" y1="43.180" x2="363.220" y2="43.180" width="0.254" layer="91"/>
                <label x="363.720" y="43.680" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_SD" gate="G$1" pin="VCC"/>
                <wire x1="45.720" y1="130.810" x2="53.340" y2="130.810" width="0.254" layer="91"/>
                <label x="46.220" y="131.310" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_SD1" gate="G$1" pin="+"/>
                <wire x1="81.280" y1="132.080" x2="73.660" y2="132.080" width="0.254" layer="91"/>
                <label x="74.160" y="132.580" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_SD2" gate="G$1" pin="1"/>
                <wire x1="81.280" y1="111.760" x2="73.660" y2="111.760" width="0.254" layer="91"/>
                <label x="74.160" y="112.260" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_GPS" gate="G$1" pin="VCC"/>
                <wire x1="45.720" y1="68.580" x2="53.340" y2="68.580" width="0.254" layer="91"/>
                <label x="46.220" y="69.080" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_GPS1" gate="G$1" pin="+"/>
                <wire x1="86.360" y1="63.500" x2="78.740" y2="63.500" width="0.254" layer="91"/>
                <label x="79.240" y="64.000" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
            <net name="GND" class="1">
              <segment>
                <pinref part="J_BAT" gate="G$1" pin="2"/>
                <wire x1="40.640" y1="233.680" x2="48.260" y2="233.680" width="0.254" layer="91"/>
                <label x="41.140" y="234.180" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_REG" gate="G$1" pin="GND"/>
                <wire x1="200.660" y1="228.600" x2="193.040" y2="228.600" width="0.254" layer="91"/>
                <label x="193.540" y="229.100" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_REG_IN" gate="G$1" pin="2"/>
                <wire x1="208.280" y1="200.660" x2="215.900" y2="200.660" width="0.254" layer="91"/>
                <label x="208.780" y="201.160" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_REG_OUT1" gate="G$1" pin="-"/>
                <wire x1="264.160" y1="200.660" x2="271.780" y2="200.660" width="0.254" layer="91"/>
                <label x="264.660" y="201.160" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_REG_OUT2" gate="G$1" pin="2"/>
                <wire x1="320.040" y1="200.660" x2="327.660" y2="200.660" width="0.254" layer="91"/>
                <label x="320.540" y="201.160" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="R2" gate="G$1" pin="2"/>
                <wire x1="96.520" y1="177.800" x2="104.140" y2="177.800" width="0.254" layer="91"/>
                <label x="97.020" y="178.300" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_ADC" gate="G$1" pin="2"/>
                <wire x1="152.400" y1="177.800" x2="160.020" y2="177.800" width="0.254" layer="91"/>
                <label x="152.900" y="178.300" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_INA" gate="G$1" pin="GND"/>
                <wire x1="157.480" y1="234.950" x2="165.100" y2="234.950" width="0.254" layer="91"/>
                <label x="157.980" y="235.450" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="GND_L"/>
                <wire x1="180.340" y1="95.250" x2="172.720" y2="95.250" width="0.254" layer="91"/>
                <label x="173.220" y="95.750" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="GND_R"/>
                <wire x1="215.900" y1="95.250" x2="223.520" y2="95.250" width="0.254" layer="91"/>
                <label x="216.400" y="95.750" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_MCU" gate="G$1" pin="SWD_GND"/>
                <wire x1="215.900" y1="87.630" x2="223.520" y2="87.630" width="0.254" layer="91"/>
                <label x="216.400" y="88.130" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="J_SWD" gate="G$1" pin="GND"/>
                <wire x1="213.360" y1="25.400" x2="220.980" y2="25.400" width="0.254" layer="91"/>
                <label x="213.860" y="25.900" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_IMU" gate="G$1" pin="GND"/>
                <wire x1="297.180" y1="160.020" x2="289.560" y2="160.020" width="0.254" layer="91"/>
                <label x="290.060" y="160.520" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_BARO" gate="G$1" pin="GND"/>
                <wire x1="327.660" y1="109.220" x2="335.280" y2="109.220" width="0.254" layer="91"/>
                <label x="328.160" y="109.720" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_BARO" gate="G$1" pin="CSB"/>
                <wire x1="327.660" y1="101.600" x2="335.280" y2="101.600" width="0.254" layer="91"/>
                <label x="328.160" y="102.100" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_SD" gate="G$1" pin="GND"/>
                <wire x1="45.720" y1="128.270" x2="53.340" y2="128.270" width="0.254" layer="91"/>
                <label x="46.220" y="128.770" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_SD1" gate="G$1" pin="-"/>
                <wire x1="101.600" y1="132.080" x2="109.220" y2="132.080" width="0.254" layer="91"/>
                <label x="102.100" y="132.580" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_SD2" gate="G$1" pin="2"/>
                <wire x1="101.600" y1="111.760" x2="109.220" y2="111.760" width="0.254" layer="91"/>
                <label x="102.100" y="112.260" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_GPS" gate="G$1" pin="GND"/>
                <wire x1="45.720" y1="60.960" x2="53.340" y2="60.960" width="0.254" layer="91"/>
                <label x="46.220" y="61.460" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_GPS1" gate="G$1" pin="-"/>
                <wire x1="106.680" y1="63.500" x2="114.300" y2="63.500" width="0.254" layer="91"/>
                <label x="107.180" y="64.000" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="U_LORA" gate="G$1" pin="GND"/>
                <wire x1="327.660" y1="48.260" x2="335.280" y2="48.260" width="0.254" layer="91"/>
                <label x="328.160" y="48.760" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_LORA1" gate="G$1" pin="-"/>
                <wire x1="391.160" y1="63.500" x2="398.780" y2="63.500" width="0.254" layer="91"/>
                <label x="391.660" y="64.000" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="C_LORA2" gate="G$1" pin="2"/>
                <wire x1="391.160" y1="43.180" x2="398.780" y2="43.180" width="0.254" layer="91"/>
                <label x="391.660" y="43.680" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="BZ1" gate="G$1" pin="-"/>
                <wire x1="284.480" y1="17.780" x2="292.100" y2="17.780" width="0.254" layer="91"/>
                <label x="284.980" y="18.280" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="D1" gate="G$1" pin="-"/>
                <wire x1="401.320" y1="25.400" x2="408.940" y2="25.400" width="0.254" layer="91"/>
                <label x="401.820" y="25.900" size="1.27" layer="95" xref="yes"/>
              </segment>
              <segment>
                <pinref part="D2" gate="G$1" pin="-"/>
                <wire x1="401.320" y1="10.160" x2="408.940" y2="10.160" width="0.254" layer="91"/>
                <label x="401.820" y="10.660" size="1.27" layer="95" xref="yes"/>
              </segment>
            </net>
          </nets>
        </sheet>
      </sheets>
    </schematic>
  </drawing>
</eagle>