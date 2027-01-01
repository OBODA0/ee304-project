#include "stm32f4xx.h"
#include "system_stm32f4xx.h"
#include "board.h"
#include "clock.h"

#define CLOCK_TIMEOUT 1000000U

int clock_init(void)
{
    uint32_t timeout;

    /* 1. HSE on: 25 MHz crystal on the BlackPill V3.1 */
    RCC->CR |= RCC_CR_HSEON;
    timeout = CLOCK_TIMEOUT;
    while ((RCC->CR & RCC_CR_HSERDY) == 0U) {
        if (--timeout == 0U) {
            return -1;
        }
    }

    /* 2. Regulator voltage scale 1 (up to 100 MHz) */
    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    (void)RCC->APB1ENR;
    PWR->CR |= PWR_CR_VOS;   /* VOS[1:0] = 11: scale 1 */

    /* 3. Flash: 3 wait states at 100 MHz / 3.3 V, prefetch and caches on */
    FLASH->ACR = FLASH_ACR_LATENCY_3WS | FLASH_ACR_PRFTEN | FLASH_ACR_ICEN | FLASH_ACR_DCEN;
    while ((FLASH->ACR & FLASH_ACR_LATENCY) != FLASH_ACR_LATENCY_3WS) {
    }

    /* 4. PLL: 25 MHz / 25 = 1 MHz VCO in; x 200 = 200 MHz VCO; / 2 = 100 MHz SYSCLK; / 4 = 50 MHz */
    RCC->PLLCFGR = (25U << RCC_PLLCFGR_PLLM_Pos)
                 | (200U << RCC_PLLCFGR_PLLN_Pos)
                 | (0U << RCC_PLLCFGR_PLLP_Pos)
                 | RCC_PLLCFGR_PLLSRC_HSE
                 | (4U << RCC_PLLCFGR_PLLQ_Pos);
    RCC->CR |= RCC_CR_PLLON;
    timeout = CLOCK_TIMEOUT;
    while ((RCC->CR & RCC_CR_PLLRDY) == 0U) {
        if (--timeout == 0U) {
            return -1;
        }
    }

    /* 5. Bus prescalers: AHB /1 (100 MHz), APB1 /2 (50 MHz), APB2 /1 (100 MHz) */
    RCC->CFGR = (RCC->CFGR & ~(RCC_CFGR_HPRE | RCC_CFGR_PPRE1 | RCC_CFGR_PPRE2))
              | RCC_CFGR_HPRE_DIV1 | RCC_CFGR_PPRE1_DIV2 | RCC_CFGR_PPRE2_DIV1;

    /* 6. Switch SYSCLK to the PLL */
    RCC->CFGR = (RCC->CFGR & ~RCC_CFGR_SW) | RCC_CFGR_SW_PLL;
    timeout = CLOCK_TIMEOUT;
    while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {
        if (--timeout == 0U) {
            return -1;
        }
    }

    SystemCoreClock = SYSCLK_HZ;
    return 0;
}
