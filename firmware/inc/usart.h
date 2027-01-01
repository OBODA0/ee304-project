#ifndef USART_H
#define USART_H

#include <stdint.h>

/* USART1 on PA9 (TX) / PA10 (RX), 8N1. */
void usart1_init(uint32_t baud);
void usart1_putc(char c);
void usart1_puts(const char *s);
void usart1_putu(uint32_t v);
void usart1_puthex(uint8_t v);

#endif /* USART_H */
