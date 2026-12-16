function P = sim3pwr_params()
% SIM3-PWR tham so. Nguon ghi o tung khoi. DS = datasheet (tr. trong references/datasheets), ASSUME = gia dinh.
% --- Pin 3xAA alkaline (Energizer E91 / Alkaline Handbook appman) ---
% fig.12 tr.11: CCV 100 mA @21C (t[h] -> V/cell), dung luong 2500 mAh den 0.8 V (24.5 h). So hoa tay (DIGITISED, +-0.02 V)
P.ccv_t = [0 .5 1 2 3 5 7 10 13 15 17 19 20 21 22 23 24 24.5];
P.ccv_v = [1.58 1.50 1.45 1.38 1.35 1.31 1.275 1.25 1.225 1.20 1.175 1.145 1.12 1.09 1.04 0.96 0.85 0.80];
P.ccv_Q100 = 2470;                 % mAh, fig.13 tr.11 (bar ~2470; text 2500)
% fig.13: dung luong den 0.8 V theo dong (mAh) @21C
P.Q_I = [25 100 250 500]; P.Q_mAh = [2850 2470 1900 1400];
% fig.10 tr.9: Ri 1 s tang theo DoD (so hoa): he so so voi luc moi
P.ri_dod = [0 .46 .70 .83 .93 1.0]; P.ri_mult = [1 1.33 2.0 3.3 4.0 4.3];
% fig.11 tr.10: Ri theo nhiet do (so hoa) chuan hoa ve 21C
P.ri_T = [-40 -20 0 20 40]; P.ri_Tf = [0.90 .42 .23 .15 .09]/0.145;
P.Ri0_cell = 0.20;                 % ohm/cell luc moi 21C: E91 tr.1 "150-300 mohm" (giua dai) ; MC: x U(0.75,1.5)
% fig.6/8 tr.5-6: he so dung luong theo nhiet do @25 mA va @250 mA (so voi 21C) - so hoa
P.capT_C = [0 20 40]; P.capT_25 = [0.98 1.0 1.10]; P.capT_250 = [0.42 1.0 1.13];
P.ncell = 3; P.R_hold = 0.05;      % ASSUME: holder+day+CN1 (HV-A dung 50 mohm)
% --- Q1 AO3401A: Rds(on) 60 mohm @Vgs=-4.5V max (DS), Vth -0.9 V typ
P.Q1_Rds = 0.060; P.Q1_Vgs = -4.5; P.Q1_Id = -2.5; P.Q1_Vth = -0.9; P.R_J1 = 0.020; % jumper (HV-A ASSUME)
% --- AP2112K-3.3 (DS39724 Rev2-2 tr.3,8): Vout 3.3 +-1.5%, dropout 125/200 mV @300 mA, 250/400 mV @600 mA, Iq 55/80 uA, Imax 600 mA, Ishort 50 mA, thetaJA SOT25 184 C/W
P.Vreg = 3.3; P.Vtol = 0.015; P.Rdo_typ = 0.125/0.3; P.Rdo_max = 0.200/0.3; P.Iq = 55e-6; P.Iq_max = 80e-6; P.Ilim = 0.6;
P.Rs_ldo = 0.08;                   % ASSUME tro khang ra dong cua LDO (HV-A droop 27 mV @ 355 mA ~ 0.08 ohm): bao thu
P.tau_ldo = 2e-6;                  % ASSUME cuc LDO
P.C1 = 1e-6; P.C5 = 22e-6; P.C4 = 100e-9; P.ESR5 = 0.005;  % C5 22uF: dung sai/DC-bias khong ghi (HV-A A7)
P.thJA = 184; P.Tj_max = 150; P.Cth = 0.05;                % Cth ASSUME 0.05 J/K
% --- ESP32-S3-WROOM-1 v1.8 (tr.27-29): mA
P.I_idle = 42.3;   % Bang 6-6 tr.29, 160 MHz WAITI, Typ2 (ngoai vi bat)
P.I_cpu  = 64.1;   % Bang 6-6, 160 MHz dual-core 32-bit data access, Typ2
P.I_cpu_lo = 49.6; % cung dong, Typ1
P.I_cpu240 = 81.3; % 240 MHz dual 32-bit Typ2 (do nhay)
P.I_ble_tx = 202; P.I_ble_tx20 = 344; P.I_ble_rx = 93; % Bang 6-5 tr.28: TX 9 dBm / 20 dBm, RX
P.I_wifi_pk = 355; % Bang 6-4 tr.28: can tren dinh (boot/PHY cal) dung nhu stress
P.I_mic = 0.65;    % de bai 0.3-1 mA (ICS-43434 dung ASSUME giua dai)
P.I_cart = 0;      % 3V3_CART: KHONG co so lieu -> 0; do nhay +10 mA ghi rieng
P.Vbo = 2.98; P.Vmin_mod = 3.0;   % brownout D35 / VDD min Bang 6-2 tr.27
% BLE (ASSUME giao thuc): PCM16 16 kHz = 32 kB/s, MTU 247 (sdkconfig.defaults.ble), 1M PHY: 261 B*8us = 2.09 ms/goi
P.ble_rate_Bps = 32000; P.ble_payload = 244; P.ble_pkt_ms = 2.09 + 0.15 + 0.08 + 0.15; P.ble_tx_ms = 2.09; P.ble_rx_ms = 0.08;
P.CI_ms = 30;     % connection interval nominal (dai 7.5-50)
P.adv_ms = 100; P.adv_evt_ms = 3.0; P.adv_tx_ms = 1.9; % ASSUME
P.boot_pk_ms = 5; % ASSUME thoi gian dinh PHY cal
% --- Firmware (battery_state.c, Kconfig.projbuild)
P.fw.stop=4000; P.fw.warn=4100; P.fw.hyst=50; P.fw.deb=3; P.fw.period=0.1; P.fw.n=16;
P.R14 = 160e3; P.R15 = 51e3; P.Rtol = 0.01;   % 1% (BOM chua ghi, HV-A A13)
P.adc_err_mV = 10;      % ESP32-S3 Bang 5-6 tr.66 ATTEN2 total error +-10 mV tai chan (thu tu cot suy tu PDF: kiem lai)
P.adc_noise_mV = 3;     % ASSUME nhieu RMS tai chan sau TB 16 mau (DNL/INL 4/8 LSB khong tinh rieng)
P.usbV = 5.0; P.usbR = 0.30;  % ASSUME cap USB: 5.0 V, 0.3 ohm (HV-A 0.1-0.5)
end
