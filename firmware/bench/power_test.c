/* Power stage bench test (#58).
 *
 * Measures the power chain 2S pack -> BMS -> DC131 -> L7805 -> INA219 -> 5 V rail:
 *   - INA219 on I2C1 (0x40): 5 V rail bus voltage (mV) and current (mA)
 *   - PA4 ADC (ADC1_IN4): battery divider 20k/10k -> V_bat = adc * VDD/4095 * 3
 *   - VREFINT (ADC1_IN17): internal 1.21 V reference -> VDD (the 3.3 V rail)
 *
 * Slots are read over SWD by bench/read_power.py.
 * Build:  make powerbench
 * Flash:  st-flash --reset write build/power_test.bin 0x08000000
 */
#include "stm32f4xx.h"
#include "board.h"
#include "clock.h"
#include "systick.h"
#include "led.h"
#include "i2c.h"
#include "ina219.h"

volatile uint32_t g_pw_ina_status;
volatile uint32_t g_pw_ina_reads;
volatile uint32_t g_pw_ina_errors;
volatile int32_t  g_pw_ina_bus_mv;
volatile int32_t  g_pw_ina_ma;
volatile uint32_t g_pw_adc_bat;
volatile uint32_t g_pw_bat_mv;
volatile uint32_t g_pw_adc_vref;
volatile uint32_t g_pw_vdd_mv;
volatile uint32_t g_pw_vref_cal;
volatile uint32_t g_pw_ticks;

static void delay_ms(uint32_t ms);

static void adc_init(void)
{
    RCC->APB2ENR |= RCC_APB2ENR_ADC1EN;
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;

    /* PA4 analog, no pull */
    GPIOA->MODER |= (3U << (4U * 2U));
    GPIOA->PUPDR &= ~(3U << (4U * 2U));

    /* ADC clock: PCLK2/4 = 25 MHz (max 36 MHz) */
    ADC->CCR = (ADC->CCR & ~ADC_CCR_ADCPRE) | ADC_CCR_ADCPRE_1;
    ADC->CCR |= ADC_CCR_TSVREFE;          /* enable VREFINT channel */

    ADC1->CR1 = 0U;                        /* 12-bit, no scan */
    ADC1->CR2 = ADC_CR2_ADON;              /* STM32F4 ADC needs no calibration */
    delay_ms(1U);

    /* sample times: ch4 in SMPR2 (bits 12..14), ch17 (VREFINT) in SMPR1 (bits 21..23) */
    ADC1->SMPR2 = (ADC1->SMPR2 & ~(7U << 12U)) | (7U << 12U);   /* 480 cycles */
    ADC1->SMPR1 = (ADC1->SMPR1 & ~(7U << 21U)) | (7U << 21U);
    ADC1->SQR1 = 0U;                       /* 1 conversion */
}

static uint32_t adc_read(uint8_t ch)
{
    uint32_t t;

    ADC1->SQR3 = ch;
    ADC1->CR2 |= ADC_CR2_SWSTART;
    t = millis();
    while ((ADC1->SR & ADC_SR_EOC) == 0U) {
        if ((uint32_t)(millis() - t) > 50U) {
            return 0U;
        }
    }
    return ADC1->DR & 0xFFFU;
}

static void delay_ms(uint32_t ms)
{
    uint32_t t = millis();

    while ((uint32_t)(millis() - t) < ms) {
    }
}

int main(void)
{
    (void)clock_init();
    (void)systick_init();
    led_init();
    i2c1_init();

    adc_init();
    g_pw_vref_cal = *(volatile uint16_t *)0x1FFF7A2AU;

    g_pw_ina_status = (uint32_t)ina219_init();

    uint32_t last_breath = millis();
    uint32_t last_read = millis();
    uint16_t duty = 0U;
    int dir = 1;

    for (;;) {
        uint32_t now = millis();

        if ((uint32_t)(now - last_breath) >= 10U) {
            last_breath = now;
            if (dir > 0) {
                duty = (uint16_t)(duty + 10U);
                if (duty >= 1000U) { duty = 1000U; dir = -1; }
            } else if (duty >= 10U) {
                duty = (uint16_t)(duty - 10U);
            } else { duty = 0U; dir = 1; }
            led_set(duty);
        }

        if ((uint32_t)(now - last_read) >= 1000U) {
            int32_t mv = 0;
            int32_t ma = 0;

            last_read = now;
            g_pw_ticks++;

            if (ina219_read(&mv, &ma) == 0) {
                g_pw_ina_bus_mv = mv;
                g_pw_ina_ma = ma;
                g_pw_ina_reads++;
            } else {
                g_pw_ina_errors++;
            }

            uint32_t vref = adc_read(17U);
            g_pw_adc_vref = vref;
            uint32_t vdd_mv = 3300U;
            if (vref > 0U) {
                if (g_pw_vref_cal > 100U && g_pw_vref_cal < 4000U) {
                    vdd_mv = (3300U * g_pw_vref_cal) / vref;
                } else {
                    vdd_mv = (1210U * 4095U) / vref;
                }
            }
            g_pw_vdd_mv = vdd_mv;

            uint32_t bat = adc_read(4U);
            g_pw_adc_bat = bat;
            g_pw_bat_mv = (bat * vdd_mv / 4095U) * 3U;
        }
    }
}
