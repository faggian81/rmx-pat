// Watchdog indipendente (IWDG1) dell'STM32H750: se il firmware si blocca per più di
// ~0,5 s il chip si riavvia, il relè ricade in bypass e il mixer continua a suonare.
// Una volta acceso si spegne solo con un reset, che per il watchdog avviato da
// software basta anche a entrare nel bootloader DFU.
#pragma once
#include "stm32h7xx.h"

namespace watchdog
{
inline void Start(uint32_t timeout_ms)
{
    IWDG1->KR = 0xCCCC; // avvia (LSI ~32 kHz)
    IWDG1->KR = 0x5555; // sblocca PR e RLR
    IWDG1->PR = 3;      // /32 -> circa 1 kHz
    IWDG1->RLR = timeout_ms > 4095 ? 4095 : timeout_ms;
    while(IWDG1->SR) {} // attende che i registri siano aggiornati
    IWDG1->KR = 0xAAAA;
}

inline void Kick()
{
    IWDG1->KR = 0xAAAA;
}
} // namespace watchdog
