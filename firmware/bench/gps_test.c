/* GPS bench test (GY-NEO7MV on USART1 PA9/PA10, 9600 8N1 NMEA) (#59 bench).
 *
 * USART1 is the GPS link here, so there is no console output. The parsed
 * result lives in diagnostic RAM slots that are read over SWD:
 *   g_gps_chars, g_gps_lines, g_gps_gga, g_gps_rmc, g_gps_fix, g_gps_sats,
 *   g_gps_lat_e7, g_gps_lon_e7, g_gps_alt_cm, g_gps_utc, g_gps_bad
 * LED on PB0 breathes (TIM3 PWM) so the loop is visibly alive.
 *
 * Build:  make gpsbench
 * Flash:  st-flash --reset write build/gps_test.bin 0x08000000
 */
#include "stm32f4xx.h"
#include "board.h"
#include "clock.h"
#include "systick.h"
#include "usart.h"
#include "led.h"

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
volatile char     g_gps_raw[256];
volatile uint32_t g_gps_raw_pos;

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

/* NMEA ddmm.mmmm -> degrees * 1e7 (signed by hemisphere) */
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

/* "545.4" or "-12.3" -> centimetres */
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
    /* strip the *checksum */
    for (uint32_t i = 1U; i < n; i++) {
        if (s[i] == '*') {
            s[i] = '\0';
            break;
        }
    }
    p = s + 1;
    while (nf < (int)(sizeof(f) / sizeof(f[0]))) {
        f[nf++] = next_field(&p);
        if (p[-1] == '\0' && *p == '\0') {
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
    led_init();
    led_set(500U);

    uint32_t last_breath = millis();
    uint16_t duty = 0U;
    int dir = 1;

    for (;;) {
        while ((USART1->SR & USART_SR_RXNE) != 0U) {
            char c = (char)(USART1->DR & 0xFFU);
            g_gps_chars++;
            g_gps_raw[g_gps_raw_pos & 255U] = c;
            g_gps_raw_pos++;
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
    }
}
