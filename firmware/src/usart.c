#include "stm32f4xx.h"
#include "system_stm32f4xx.h"
#include "board.h"
#include "usart.h"

void usart1_init(uint32_t baud)
{
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    RCC->APB2ENR |= RCC_APB2ENR_USART1EN;

    /* PA9 = TX, PA10 = RX, AF7, push-pull, pull-up, high speed */
    GPIOA->MODER = (GPIOA->MODER
                    & ~((3U << (USART1_TX_PIN * 2)) | (3U << (USART1_RX_PIN * 2))))
                 | (2U << (USART1_TX_PIN * 2)) | (2U << (USART1_RX_PIN * 2));
    GPIOA->OSPEEDR |= (3U << (USART1_TX_PIN * 2)) | (3U << (USART1_RX_PIN * 2));
    GPIOA->PUPDR = (GPIOA->PUPDR
                    & ~((3U << (USART1_TX_PIN * 2)) | (3U << (USART1_RX_PIN * 2))))
                 | (1U << (USART1_TX_PIN * 2)) | (1U << (USART1_RX_PIN * 2));
    GPIOA->AFR[1] = (GPIOA->AFR[1]
                     & ~((0xFU << ((USART1_TX_PIN - 8U) * 4U)) | (0xFU << ((USART1_RX_PIN - 8U) * 4U))))
                  | (7U << ((USART1_TX_PIN - 8U) * 4U)) | (7U << ((USART1_RX_PIN - 8U) * 4U));

    USART1->CR1 = 0U;
    USART1->CR2 = 0U;
    USART1->CR3 = 0U;
    /* APB2 = HCLK = SystemCoreClock (PPRE2 = /1), so the same formula works on the HSI fallback */
    USART1->BRR = (SystemCoreClock + baud / 2U) / baud;
    USART1->CR1 = USART_CR1_UE | USART_CR1_TE | USART_CR1_RE;
}

void usart1_putc(char c)
{
    while ((USART1->SR & USART_SR_TXE) == 0U) {
    }
    USART1->DR = (uint32_t)(uint8_t)c;
}

void usart1_puts(const char *s)
{
    while (*s != '\0') {
        usart1_putc(*s++);
    }
}

void usart1_putu(uint32_t v)
{
    char buf[10];
    int n = 0;

    if (v == 0U) {
        usart1_putc('0');
        return;
    }
    while (v > 0U && n < (int)sizeof(buf)) {
        buf[n++] = (char)('0' + (v % 10U));
        v /= 10U;
    }
    while (n > 0) {
        usart1_putc(buf[--n]);
    }
}

void usart1_puthex(uint8_t v)
{
    static const char digits[] = "0123456789ABCDEF";
    usart1_putc(digits[v >> 4]);
    usart1_putc(digits[v & 0x0FU]);
}
