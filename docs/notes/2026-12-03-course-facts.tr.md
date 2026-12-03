# 2026-12-03 — dersin platformu ve tarihler

Aşağıdaki her şey 2026-12-03 tarihinde dersin kendi belgelerinden okundu ve her bilgi kaynağını
adlandırıyor; okuyan kişi bu dosyaya güvenmeden kontrol edebilir. Buradakilerin hiçbiri karar
değildir; karar bekleyen maddeler sonda.

Kaynaklar kasada duruyor: `/mnt/vault/MAIN/02-UNI/Sem_11/EE304 Embedded Systems/` (nota çevrilmiş
Canvas duyuruları ve kitlerle birlikte verilen laboratuvar klasörleri).

## Platform

| Bilgi | Değer | Kaynak |
|---|---|---|
| Kart | EasyMx PRO v7 for STM32 (MikroElektronika) | `Week 1 - Embedded Systems and ARM.md`, satır 95 |
| İşlemci | STM32F107VC, Cortex-M3, 72 MHz | `LABs/LAB-1/01_Led_Blinking/PRELAB.md`, satır 3 |
| Araç zinciri | Keil µVision 5, Arm Compiler 6 | aynı satır |
| Programlama | ST-Link, verilen `.hex` dosyasıyla | `Announcements/03 - 2026-10-09 - Labs.md` |
| Kit | her 2 kişilik gruba bir tane, 2026-10-08'de EE LAB F0D09'da dağıtıldı | `Announcements/02 - 2026-10-07 - STM Dev Kits.md` |

Kartın pin haritası bizim için zaten yazılmış: `LABs/LAB-5/common/lib/inc/board.h` EasyTFT'yi
(ILI9341, 8 bit 8080 veriyolu) GPIOE'ye, dirençli dokunmatik paneli GPIOB'ye, yön tuşlarını
PD4/PB5/PD2/PA6/PC13'e, piezo buzzer'ı TIM1_CH4'e (PE14), LM35'i ADC kanal 10'a (PC0), DS1820
one-wire hattını PB10'a ve 24C02 EEPROM'u I2C1'e bağlıyor; her satır hangi DIP anahtarının ON
olması gerektiğini de söylüyor. Bizim pin haritamız bu dosyadan başlar ve bu bir haftalık tersine
mühendislik işini kurtarır.

**Bu notta doğrulanmayanlar:** flash ve RAM boyutu, parçada kaç USART/SPI/I2C olduğu (F107
veri sayfasından okunmalı), kitin laboratuvardan çıkarılıp çıkarılamayacağı ve görev yükünün bu kart
üzerine kurulup kurulamayacağı.

## Tarihler

| Tarih | Ne | Kaynak |
|---|---|---|
| 2026-12-09, 23:59 | teklif teslimi | `Announcements/21 - 2026-12-03 - Proposal Deadline.md` |
| 2026-12-10 | ara sınav, bilgisayarda | `Announcements/20 - 2026-12-03 - Midterm.md` |
| duyurulmadı | final raporu, demo | — |

Laboratuvar oturumları artık proje çalışma oturumu: `Announcements/19 - 2026-12-01 - Lab sessions
for project.md`.

## Hâlâ açık

- **Kurulum yolu** — laboratuvar geliştirme kartı modüler, delikli pertinaks veya özel PCB. Karar
  verilmedi (issue #32, 2026-12-03 tarihli yorum).
- **Görev yükünün taşıyacağı bir ek ölçüm.** Seçilmedi (issue #32).
- **TEKNOFEST çerçevesi** — güncel şartname olmadan ayakta kalıp kalmayacağı (issue #32).
