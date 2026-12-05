// Mappa dei pin RMX PaT: deve coincidere con J101 (docs/03-scheda-base.md)
// e con i collegamenti del pannello (docs/04-pannello-e-case.md).
#pragma once
#include "daisy_seed.h"

namespace pins
{
using namespace daisy;

// Manopole (estremi a +3.3VA e GND, centrale all'ingresso)
constexpr Pin DEPTH   = seed::A0;  // J101.3
constexpr Pin BEAT    = seed::A1;  // J101.4
constexpr Pin MIX     = seed::A2;  // J101.5
constexpr Pin RELEASE = seed::A3;  // J101.6
constexpr Pin FILTER  = seed::A9;  // J101.14
constexpr Pin FLANGER = seed::A10; // J101.15
constexpr Pin WAH     = seed::A11; // J101.16

// Pad (Sanwa, COM a massa, pull-up interno)
constexpr Pin PAD_ROLL    = seed::D19; // A4, J101.7
constexpr Pin PAD_KICK    = seed::D20; // A5, J101.8
constexpr Pin PAD_CLAP    = seed::D21; // A6, J101.9
constexpr Pin PAD_HAT     = seed::D22; // A7, J101.10
constexpr Pin PAD_RELEASE = seed::D23; // A8, J101.13

// Encoder SCENE FX e TAP
constexpr Pin ENC_A     = seed::D7;  // J101.17
constexpr Pin ENC_B     = seed::D8;  // J101.18
constexpr Pin ENC_CLICK = seed::D9;  // J101.19
constexpr Pin TAP       = seed::D10; // J101.20

// Display OLED 2,42" SSD1309 in I2C
constexpr Pin OLED_SCL = seed::D11; // J101.23
constexpr Pin OLED_SDA = seed::D12; // J101.24
constexpr Pin OLED_RES = seed::D13; // J101.25

// LED (anodo tramite 220 ohm)
constexpr Pin LED_CLIP = seed::D0;  // J101.27
constexpr Pin LED_BEAT = seed::D27; // J101.28

// Relè di bypass sulla scheda (Q401): alto = segnale dal Daisy, basso = bypass
constexpr Pin RELAY = seed::D26;

// Liberi: D1-D6 (J101.33-38, ex microSD), D14, D31, D32 -> LED dei pad in futuro
} // namespace pins
