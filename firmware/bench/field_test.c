/* Field telemetry stream over the E22 LoRa link (#59 / #83 bench).
 *
 * Same sensors as all_test.c, but the 1 Hz line is SENT OVER THE AIR on
 * USART2 (PA2/PA3, 9600 8N1) to the E22-400T30D-V2 (M0 PB4 = 0, M1 PB5 = 0).
 * The payload can then run on the battery with no SWD tether; the ground
 * station (E15-USB-T2 CH340 at 9600) logs the stream.
 *
 *  - GPS (GY-NEO7MV) on USART1 PA9/PA10 at 9600: NMEA GGA/RMC + UBX queries
 *  - GY-63 (MS5611/MS5607, 0x77) on I2C1: pressure + temperature, 1 Hz
 *  - INA219 (0x40) on I2C1: bus voltage + current, 1 Hz
 *  - line: t=<s> p=<Pa> tc=<C*100> bus=<mV> ma=<mA> fix=<0/1> sat=<n>
 *          nsv=<n> gfix=<0-3> ant=<0-4> lat=<e7> lon=<e7> alt=<cm>\r\n
 *
 * Build:  make field_test
 * Flash:  st-flash --reset write build/field_test.bin 0x08000000
 */
#include "stm32f4xx.h"
#include "board.h"
#include "clock.h"
#include "systick.h"
#include "usart.h"
#include "led.h"
#include "i2c.h"
#include "ms5611.h"
#include "ina219.h"

volatile uint32_t g_field_sent;


/* GPS NMEA slots */
volatile uint32_t g_gps_chars;
volatile uint32_t g_gps_lines;
volatile uint32_t g_gps_gga;
volatile uint32_t g_gps_rmc;
volatile uint32_t g_gps_fix;
volatile uint32_t g_gps_sats;
volatile int32_t  g_gps_lat_e7;
volatile int32_t  g_gps_lon_e7;
volatile int32_t  g_gps_alt_cm;
volatile uint32_t g_gps_utc;
volatile uint32_t g_gps_bad;
volatile char     g_gps_last[96];

/* GPS UBX slots */
volatile uint32_t g_ubx_frames;
volatile uint32_t g_ubx_bad_ck;
volatile uint32_t g_ubx_navsol;
volatile uint32_t g_ubx_gpsfix;
volatile uint32_t g_ubx_numsv;
volatile uint32_t g_ubx_flags;
volatile uint32_t g_ubx_week;
volatile uint32_t g_ubx_monhw;
volatile uint32_t g_ubx_ant_status;   /* 0 init, 1 dontknow, 2 ok, 3 short, 4 open */
volatile uint32_t g_ubx_ant_power;
volatile uint32_t g_ubx_ver_len;
volatile char     g_ubx_ver[128];

/* Barometer slots */
volatile uint32_t g_baro_status;
volatile uint32_t g_baro_reads;
volatile uint32_t g_baro_errors;
volatile int32_t  g_baro_press_pa;
volatile int32_t  g_baro_temp_c_x100;

/* INA219 slots */
volatile uint32_t g_ina_status;
volatile uint32_t g_ina_reads;
volatile uint32_t g_ina_errors;
volatile int32_t  g_ina_bus_mv;
volatile int32_t  g_ina_ma;

/* loop uptime in seconds */
volatile uint32_t g_uptime_s;

/* ---------------- field link: USART2 -> E22-400T30D ---------------- */

static void usart2_init(uint32_t baud)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB1ENR |= RCC_APB1ENR_USART2EN;

    GPIOA->MODER = (GPIOA->MODER & ~((3U << (2U * 2U)) | (3U << (3U * 2U))))
                 | (2U << (2U * 2U)) | (2U << (3U * 2U));
    GPIOA->OSPEEDR |= (3U << (2U * 2U)) | (3U << (3U * 2U));
    GPIOA->AFR[0] = (GPIOA->AFR[0] & ~((0xFU << (2U * 4U)) | (0xFU << (3U * 4U))))
                  | (7U << (2U * 4U)) | (7U << (3U * 4U));

    USART2->CR1 = 0U;
    USART2->CR2 = 0U;
    USART2->CR3 = 0U;
    USART2->BRR = (APB1_HZ + baud / 2U) / baud;
    USART2->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;
}

/* Non-blocking line TX: field_send() fills txbuf; the main loop clocks out one byte
 * per pass when TXE is set, so the GPS USART1 drain is never stalled (overrun). */
static char     txbuf[192];
static uint16_t txlen;
static uint16_t txpos;

static void tx_putc(uint8_t b)
{
    if (txlen < (uint16_t)sizeof(txbuf)) {
        txbuf[txlen++] = (char)b;
    }
}

static void buzzer_init(void)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    GPIOB->MODER = (GPIOB->MODER & ~(3U << (7U * 2U))) | (1U << (7U * 2U));
    GPIOB->OTYPER &= ~(1U << 7U);
    GPIOB->BSRR = (1U << (7U + 16U));      /* low */
}

static void buzzer_set(int on)
{
    GPIOB->BSRR = on ? (1U << 7U) : (1U << (7U + 16U));
}

static void put_s(const char *s)
{
    while (*s != '\0') {
        tx_putc((uint8_t)*s++);
    }
}

static void put_u(uint32_t v)
{
    char buf[12];
    int i = 0;

    if (v == 0U) {
        tx_putc('0');
        return;
    }
    while (v > 0U && i < 10) {
        buf[i++] = (char)('0' + (v % 10U));
        v /= 10U;
    }
    while (i > 0) {
        tx_putc((uint8_t)buf[--i]);
    }
}

static void put_i(int32_t v)
{
    if (v < 0) {
        tx_putc('-');
        put_u((uint32_t)(-v));
    } else {
        put_u((uint32_t)v);
    }
}

static void field_send(void)
{
    txlen = 0U;
    txpos = 0U;
    put_s("t=");   put_u(g_uptime_s);
    put_s(" p=");  put_i(g_baro_press_pa);
    put_s(" tc="); put_i(g_baro_temp_c_x100);
    put_s(" bus="); put_i(g_ina_bus_mv);
    put_s(" ma="); put_i(g_ina_ma);
    put_s(" fix="); put_u(g_gps_fix);
    put_s(" sat="); put_u(g_gps_sats);
    put_s(" nsv="); put_u(g_ubx_numsv);
    put_s(" gfix="); put_u(g_ubx_gpsfix);
    put_s(" ant="); put_u(g_ubx_ant_status);
    put_s(" lat="); put_i(g_gps_lat_e7);
    put_s(" lon="); put_i(g_gps_lon_e7);
    put_s(" alt="); put_i(g_gps_alt_cm);
    put_s("\r\n");
    g_field_sent++;
}


#define LINE_MAX 128U
static char g_line[LINE_MAX];
static uint32_t g_len;

/* ---------------- UBX frame builder / parser ---------------- */

static void ubx_send(uint8_t cls, uint8_t id, const uint8_t *payload, uint16_t len)
{
    uint8_t ck_a = 0U;
    uint8_t ck_b = 0U;
    uint8_t hdr[4];

    hdr[0] = cls;
    hdr[1] = id;
    hdr[2] = (uint8_t)(len & 0xFFU);
    hdr[3] = (uint8_t)(len >> 8);

    usart1_putc((char)0xB5);
    usart1_putc((char)0x62);
    for (int i = 0; i < 4; i++) {
        usart1_putc((char)hdr[i]);
        ck_a += hdr[i];
        ck_b += ck_a;
    }
    for (uint16_t i = 0U; i < len; i++) {
        usart1_putc((char)payload[i]);
        ck_a += payload[i];
        ck_b += ck_a;
    }
    usart1_putc((char)ck_a);
    usart1_putc((char)ck_b);
}

/* UBX parser state */
static uint8_t ubx_state;      /* 0 idle, 1 b5, 2 62, 3 cls, 4 id, 5 lenl, 6 lenh, 7 payload, 8 cka, 9 ckb */
static uint8_t ubx_cls, ubx_id;
static uint16_t ubx_len, ubx_idx;
static uint8_t ubx_payload[128];
static uint8_t ubx_cka, ubx_ckb, ubx_cka_calc, ubx_ckb_calc;

static void ubx_handle(uint8_t cls, uint8_t id, const uint8_t *p, uint16_t len)
{
    g_ubx_frames++;

    if (cls == 0x01U && id == 0x06U && len >= 34U) {
        /* NAV-SOL: iTOW(4) fTOW(4) week(2) gpsFix(1) flags(1) ecef(12) pDOP(4)
         *          reserved1(1) numSV(1) reserved2(4) */
        g_ubx_week = (uint32_t)p[8] | ((uint32_t)p[9] << 8);
        g_ubx_gpsfix = p[10];
        g_ubx_flags = p[11];
        g_ubx_numsv = p[29];
        g_ubx_navsol++;
    } else if (cls == 0x0AU && id == 0x09U && len >= 22U) {
        /* MON-HW: ... aStatus at offset 20, aPower at 21 */
        g_ubx_ant_status = p[20];
        g_ubx_ant_power = p[21];
        g_ubx_monhw++;
    } else if (cls == 0x0AU && id == 0x04U) {
        /* MON-VER: NUL-terminated strings */
        uint16_t n = (len < 127U) ? len : 127U;
        for (uint16_t i = 0U; i < n; i++) {
            g_ubx_ver[i] = (p[i] == 0U) ? '|' : (char)p[i];
        }
        g_ubx_ver[n] = '\0';
        g_ubx_ver_len = len;
    }
}

static void ubx_feed(uint8_t b)
{
    switch (ubx_state) {
    case 0U:
        if (b == 0xB5U) {
            ubx_state = 1U;
        }
        break;
    case 1U:
        ubx_state = (b == 0x62U) ? 2U : (b == 0xB5U ? 1U : 0U);
        break;
    case 2U:
        ubx_cls = b;
        ubx_state = 3U;
        break;
    case 3U:
        ubx_id = b;
        ubx_state = 4U;
        break;
    case 4U:
        ubx_len = b;
        ubx_state = 5U;
        break;
    case 5U:
        ubx_len |= (uint16_t)((uint16_t)b << 8);
        ubx_idx = 0U;
        ubx_cka_calc = 0U;
        ubx_ckb_calc = 0U;
        if (ubx_len > sizeof(ubx_payload)) {
            ubx_state = 0U;
        } else {
            ubx_state = (ubx_len == 0U) ? 7U : 6U;
        }
        break;
    case 6U:
        ubx_payload[ubx_idx++] = b;
        if (ubx_idx >= ubx_len) {
            ubx_state = 7U;
        }
        break;
    case 7U:
        /* compute checksum over cls, id, len, payload */
        ubx_cka_calc = 0U;
        ubx_ckb_calc = 0U;
        {
            uint8_t hdr[4];
            hdr[0] = ubx_cls;
            hdr[1] = ubx_id;
            hdr[2] = (uint8_t)(ubx_len & 0xFFU);
            hdr[3] = (uint8_t)(ubx_len >> 8);
            for (int i = 0; i < 4; i++) {
                ubx_cka_calc = (uint8_t)(ubx_cka_calc + hdr[i]);
                ubx_ckb_calc = (uint8_t)(ubx_ckb_calc + ubx_cka_calc);
            }
            for (uint16_t i = 0U; i < ubx_len; i++) {
                ubx_cka_calc = (uint8_t)(ubx_cka_calc + ubx_payload[i]);
                ubx_ckb_calc = (uint8_t)(ubx_ckb_calc + ubx_cka_calc);
            }
        }
        ubx_cka = b;
        ubx_state = 8U;
        break;
    case 8U:
        ubx_ckb = b;
        if (ubx_cka == ubx_cka_calc && ubx_ckb == ubx_ckb_calc) {
            ubx_handle(ubx_cls, ubx_id, ubx_payload, ubx_len);
        } else {
            g_ubx_bad_ck++;
        }
        ubx_state = 0U;
        break;
    default:
        ubx_state = 0U;
        break;
    }
}

/* ---------------- NMEA text parser ---------------- */

static int ends_with(const char *s, const char *suffix)
{
    uint32_t n = 0U;
    uint32_t m = 0U;

    while (s[n] != '\0') {
        n++;
    }
    while (suffix[m] != '\0') {
        m++;
    }
    if (m > n) {
        return 0;
    }
    for (uint32_t i = 0U; i < m; i++) {
        if (s[n - m + i] != suffix[i]) {
            return 0;
        }
    }
    return 1;
}

static uint32_t parse_u32(const char *s)
{
    uint32_t v = 0U;

    while (*s >= '0' && *s <= '9') {
        v = v * 10U + (uint32_t)(*s - '0');
        s++;
    }
    return v;
}

static int32_t parse_coord_e7(const char *s, char hemi)
{
    int32_t v = 0;
    int32_t frac = 0;
    int fd = 0;
    int i = 0;
    int32_t deg;
    int32_t min_int;
    int32_t total;

    if (s == 0 || s[0] == '\0') {
        return 0;
    }
    while (s[i] >= '0' && s[i] <= '9') {
        v = v * 10 + (s[i] - '0');
        i++;
    }
    if (s[i] == '.') {
        i++;
        while (s[i] >= '0' && s[i] <= '9' && fd < 4) {
            frac = frac * 10 + (s[i] - '0');
            fd++;
            i++;
        }
    }
    while (fd < 4) {
        frac *= 10;
        fd++;
    }
    deg = v / 100;
    min_int = v % 100;
    total = deg * 10000000 + (min_int * 10000 + frac) * 1000 / 60;
    if (hemi == 'S' || hemi == 'W') {
        total = -total;
    }
    return total;
}

static int32_t parse_cm(const char *s)
{
    int32_t v = 0;
    int32_t frac = 0;
    int fd = 0;
    int neg = 0;

    if (s == 0 || s[0] == '\0') {
        return 0;
    }
    if (*s == '-') {
        neg = 1;
        s++;
    }
    while (*s >= '0' && *s <= '9') {
        v = v * 10 + (*s - '0');
        s++;
    }
    if (*s == '.') {
        s++;
        while (*s >= '0' && *s <= '9' && fd < 2) {
            frac = frac * 10 + (*s - '0');
            fd++;
            s++;
        }
    }
    while (fd < 2) {
        frac *= 10;
        fd++;
    }
    v = v * 100 + frac;
    return neg ? -v : v;
}

static char *next_field(char **p)
{
    char *start = *p;

    while (**p != '\0' && **p != ',') {
        (*p)++;
    }
    if (**p == ',') {
        **p = '\0';
        (*p)++;
    }
    return start;
}

static void handle_line(char *s, uint32_t n)
{
    char *p;
    char *f[16];
    int nf = 0;

    if (n < 6U || s[0] != '$') {
        g_gps_bad++;
        return;
    }
    for (uint32_t i = 0U; i < n && i < 95U; i++) {
        g_gps_last[i] = s[i];
    }
    g_gps_last[(n < 96U) ? n : 95U] = '\0';

    for (uint32_t i = 1U; i < n; i++) {
        if (s[i] == '*') {
            s[i] = '\0';
            break;
        }
    }
    p = s + 1;
    while (nf < (int)(sizeof(f) / sizeof(f[0]))) {
        f[nf++] = next_field(&p);
        if (*p == '\0' && p > s) {
            break;
        }
    }
    if (nf < 2) {
        g_gps_bad++;
        return;
    }
    if (ends_with(f[0], "GGA") && nf >= 10) {
        g_gps_gga++;
        g_gps_utc = parse_u32(f[1]);
        if (f[2][0] != '\0') {
            g_gps_lat_e7 = parse_coord_e7(f[2], f[3][0]);
            g_gps_lon_e7 = parse_coord_e7(f[4], f[5][0]);
        }
        g_gps_fix = parse_u32(f[6]) > 0U ? 1U : 0U;
        g_gps_sats = parse_u32(f[7]);
        if (f[9][0] != '\0') {
            g_gps_alt_cm = parse_cm(f[9]);
        }
    } else if (ends_with(f[0], "RMC") && nf >= 7) {
        g_gps_rmc++;
        g_gps_utc = parse_u32(f[1]);
        g_gps_fix = (f[2][0] == 'A') ? 1U : 0U;
        if (f[3][0] != '\0') {
            g_gps_lat_e7 = parse_coord_e7(f[3], f[4][0]);
            g_gps_lon_e7 = parse_coord_e7(f[5], f[6][0]);
        }
    }
}

int main(void)
{
    (void)clock_init();
    (void)systick_init();
    usart1_init(9600U);
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN;
    /* E22: M0 PB4 = 0, M1 PB5 = 0 (transmission mode), AUX PB6 input */
    GPIOB->MODER = (GPIOB->MODER & ~((3U << (4U * 2U)) | (3U << (5U * 2U))))
                 | (1U << (4U * 2U)) | (1U << (5U * 2U));
    GPIOB->BSRR = (1U << (4U + 16U)) | (1U << (5U + 16U));
    GPIOB->MODER &= ~(3U << (6U * 2U));
    GPIOB->PUPDR = (GPIOB->PUPDR & ~(3U << (6U * 2U))) | (1U << (6U * 2U));
    usart2_init(9600U);
    i2c1_init();
    led_init();
    buzzer_init();
    led_set(500U);

    g_baro_status = (uint32_t)ms5611_init();
    g_ina_status = (uint32_t)ina219_init();

    uint32_t last_breath = millis();
    uint32_t last_sensor = millis();
    uint32_t beep_until = 0U;
    uint32_t fix_prev = 0U;
    uint32_t last_ubx = millis();
    uint32_t last_ver = millis();
    uint16_t duty = 0U;
    int dir = 1;
    int sent_ids = 0;

    for (;;) {
        while ((USART1->SR & USART_SR_RXNE) != 0U) {
            uint8_t c = (uint8_t)(USART1->DR & 0xFFU);
            int in_ubx = (ubx_state != 0U);

            ubx_feed(c);
            if (in_ubx || c == 0xB5U) {
                continue;                      /* binary UBX traffic, not NMEA */
            }
            if ((c >= 0x20U && c < 0x7FU) || c == '\r' || c == '\n') {
                g_gps_chars++;
                if (c == '\n') {
                    g_line[g_len] = '\0';
                    if (g_len > 0U) {
                        handle_line(g_line, g_len);
                        g_gps_lines++;
                    }
                    g_len = 0U;
                } else if (c != '\r') {
                    if (g_len < (LINE_MAX - 1U)) {
                        g_line[g_len++] = (char)c;
                    } else {
                        g_len = 0U;
                    }
                }
            }
        }

        uint32_t now = millis();

        if (txpos < txlen && (USART2->SR & USART_SR_TXE) != 0U) {
            USART2->DR = (uint32_t)(uint8_t)txbuf[txpos++];
        }

        if ((uint32_t)(now - last_breath) >= 10U) {
            last_breath = now;
            if (dir > 0) {
                duty = (uint16_t)(duty + 10U);
                if (duty >= 1000U) {
                    duty = 1000U;
                    dir = -1;
                }
            } else if (duty >= 10U) {
                duty = (uint16_t)(duty - 10U);
            } else {
                duty = 0U;
                dir = 1;
            }
            led_set(duty);
        }

        /* Identification queries after 1 s of uptime; MON-VER retried until answered */
        if (sent_ids == 0 && now > 1000U) {
            sent_ids = 1;
            ubx_send(0x0AU, 0x09U, 0, 0);   /* MON-HW (antenna status) */
        }
        if (g_ubx_ver_len == 0U && (uint32_t)(now - last_ver) >= 3000U && now > 1000U) {
            last_ver = now;
            ubx_send(0x0AU, 0x04U, 0, 0);   /* MON-VER */
        }

        if ((uint32_t)(now - last_ubx) >= 1000U) {
            last_ubx = now;
            ubx_send(0x01U, 0x06U, 0, 0);   /* NAV-SOL: fix type + numSV */
        }

        if ((uint32_t)(now - last_sensor) >= 1000U) {
            int32_t p = 0;
            int32_t t = 0;
            int32_t mv = 0;
            int32_t ma = 0;

            last_sensor = now;
            g_uptime_s++;

            if (ms5611_read(&p, &t) == 0) {
                g_baro_press_pa = p;
                g_baro_temp_c_x100 = t;
                g_baro_reads++;
            } else {
                g_baro_errors++;
            }
            if (ina219_read(&mv, &ma) == 0) {
                g_ina_bus_mv = mv;
                g_ina_ma = ma;
                g_ina_reads++;
            } else {
                g_ina_errors++;
            }

            field_send();

            /* beep once when a GPS fix is acquired */
            uint32_t fixnow = (g_gps_fix != 0U || g_ubx_gpsfix >= 2U) ? 1U : 0U;
            if (fixnow != 0U && fix_prev == 0U) {
                buzzer_set(1);
                beep_until = now + 200U;
            }
            fix_prev = fixnow;
        }

        if (beep_until != 0U && (int32_t)(now - beep_until) >= 0) {
            buzzer_set(0);
            beep_until = 0U;
        }
    }
}
