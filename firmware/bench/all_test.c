/* Bench monitor for all wired modules (#59 bench).
 *
 *  - GPS (GY-NEO7MV) on USART1 PA9/PA10 at 9600: NMEA GGA/RMC parsed continuously
 *  - GY-63 (MS5611/MS5607, 0x77) on I2C1: pressure + temperature, 1 Hz
 *  - INA219 (0x40) on I2C1: bus voltage + current, 1 Hz
 *  - LED on PB0 breathes (TIM3 PWM) so the loop is visibly alive
 *
 * No console output (USART1 is the GPS link): everything is exposed in RAM
 * slots read over SWD by bench/stream_all.py.
 *
 * Build:  make monitor
 * Flash:  st-flash --reset write build/all_test.bin 0x08000000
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

/* GPS slots */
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

#define LINE_MAX 128U
static char g_line[LINE_MAX];
static uint32_t g_len;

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
    i2c1_init();
    led_init();
    led_set(500U);

    g_baro_status = (uint32_t)ms5611_init();
    g_ina_status = (uint32_t)ina219_init();

    uint32_t last_breath = millis();
    uint32_t last_sensor = millis();
    uint16_t duty = 0U;
    int dir = 1;

    for (;;) {
        while ((USART1->SR & USART_SR_RXNE) != 0U) {
            char c = (char)(USART1->DR & 0xFFU);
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
                    g_line[g_len++] = c;
                } else {
                    g_len = 0U;
                }
            }
        }

        uint32_t now = millis();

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
        }
    }
}
