# 2026-12-03 — dersin platformu ve tarihler

Aşağıdaki her şey 2026-12-03 tarihinde dersin kendi belgelerinden okundu ve her bilgi kaynağını
adlandırıyor; okuyan kişi bu dosyaya güvenmeden kontrol edebilir. Buradakilerin hiçbiri karar
değildir; karar bekleyen maddeler sonda.

Kaynaklar kasada duruyor: `/mnt/vault/MAIN/02-UNI/Sem_11/EE304 Embedded Systems/` (nota çevrilmiş
Canvas duyuruları ve Canvas'ta Files → LABs altında yayımlanan laboratuvar dosyaları; duyuru 04
böyle diyor).

## Platform

| Bilgi | Değer | Kaynak |
|---|---|---|
| Kart | EasyMx PRO v7 for STM32 | `Week 1 - Embedded Systems and ARM.md`, satır 95 |
| İşlemci | STM32F107VC, Cortex-M3, 72 MHz | `LABs/LAB-1/01_Led_Blinking/PRELAB.md`, satır 3 |
| Araç zinciri | Keil µVision 5, Arm Compiler 6 | aynı satır |
| Programlama | ST-Link, laboratuvar duyurusunda verilen bir test `.hex` dosyasıyla | `Announcements/03 - 2026-10-09 - Labs.md` |
| Kit | dağıtımı 2026-10-08'de EE LAB F0D09'da duyuruldu, gruplar iki kişilik; sonraki duyurular "kitiniz" diye söz ediyor | `Announcements/02 - 2026-10-07 - STM Dev Kits.md`, `Announcements/07 - 2026-10-20 - Dev Kit errors and datasheets.md` |

Kartın pin haritası bizim için zaten yazılmış: `LABs/LAB-5/common/lib/inc/board.h` EasyTFT'yi
(ILI9341, 8 bit 8080 veriyolu; anahtar SW11) GPIOE'ye, dirençli dokunmatik paneli (SW11) GPIOB'ye,
yön tuşlarını PD4/PB5/PD2/PA6/PC13'e, piezo buzzer'ı TIM1_CH4'e (PE14), LM35'i ADC kanal 10'a (PC0;
SW14.6), DS1820 one-wire hattını PB10'a, 24C02 EEPROM'u I2C1'e (PB6/PB7; SW14 EEPROM), bir USB-UART'ı
USART1'e (PA9/PA10; SW12.1-2), diğerini yeniden eşlenmiş USART2'ye (PD5/PD6; SW12.3-4), SPI3'ü
PC10/PC11/PC12'ye (SW13.1-3) seri flash chip select (SW13.8) ve microSD chip select (SW14.3-4) ile,
bir VS1053 kodeği (SW13.1-7), GPIOE'yi TFT ile paylaşan bir 128x64 GLCD'yi ve ADC kanal 3'te bir
potansiyometreyi (J8/J9) eşliyor.

Yön tuşları, buzzer, one-wire hattı, GLCD ve potansiyometre satırları hiçbir DIP anahtarı
adlandırmıyor; dosyanın başlığı ise her satırın adlandırdığını iddia ediyor — yani başlığa değil
satırlara bakılır.

Diğer başvuru kaynağı kartın kullanım kılavuzu: `Announcements/07 - 2026-10-20 - Dev Kit errors and
datasheets.md` kılavuzun bağlantısını veriyor, kitin yanında geldiğini söylüyor ve anahtar
yapılandırma grupları için 15. sayfayı gösteriyor.

**Bu notta doğrulanmayanlar:** flash ve RAM boyutu, parçada kaç USART/SPI/I2C olduğu (F107 veri
sayfasından okunmalı), kitin laboratuvardan çıkarılıp çıkarılamayacağı ve görev yükü elektroniğimizin
bu kart üzerine kurulup kurulamayacağı.

## Tarihler

| Tarih | Ne | Kaynak |
|---|---|---|
| 2026-12-09, 23:59 | teklif teslimi | `Announcements/21 - 2026-12-03 - Proposal Deadline.md` |
| 2026-12-10 | ara sınav, ders saatinde, bilgisayarda | `Announcements/20 - 2026-12-03 - Midterm.md` |
| yansıtılan duyurularda yok | final raporu, demo | — |

Laboratuvar oturumları artık proje çalışma oturumu: `Announcements/19 - 2026-12-01 - Lab sessions
for project.md`.

## Hâlâ açık

- **Kurulum hedefi ve yolu** — laboratuvar kartı belli (yukarıda), ama görev yükünün bu kart üzerine
  mi kurulacağı, delikli pertinaksa mı taşınacağı, yoksa özel PCB'ye mi gidileceği belli değil. Karar
  verilmedi (issue #32, 2026-12-03 tarihli yorum).
- **Görev yükünün taşıyacağı bir ek ölçüm.** Seçilmedi (issue #32).
- **TEKNOFEST çerçevesi** — güncel şartname olmadan ayakta kalıp kalmayacağı (issue #32).
