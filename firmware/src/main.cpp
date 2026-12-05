// RMX PaT, firmware 0.1 per Daisy Seed2 DFM.
//
// Cosa fa già:
//  - legge tutti i comandi del pannello (7 manopole, 5 pad, encoder, TAP);
//  - effetti a manopola FILTER (LPF/HPF), FLANGER (a tempo) e CRUSH, sempre attivi in serie;
//  - tap tempo con LED BEAT, LED CLIP sul picco d'ingresso;
//  - display con BPM, Scene FX scelto ed effetti accesi;
//  - relè di bypass eccitato solo quando l'audio gira, watchdog da 0,5 s.
// Da fare (segue il simulatore in sim/): Scene FX, Roll, X-Pad con campioni in QSPI,
// Release FX, MIX e DEPTH.

#include "daisy_seed.h"
#include "daisysp.h"
#include "dev/oled_ssd130x.h"

#include "knob_fx.h"
#include "pins.h"
#include "tempo.h"
#include "watchdog.h"

using namespace daisy;

static constexpr float    kSampleRate = 48000.f;
static constexpr size_t   kBlock      = 48; // 1 ms
static constexpr float    kClipLevel  = 0.89f; // -1 dBFS
static constexpr uint32_t kRelayDelay = 300;   // ms di audio prima di uscire dal bypass

using Display = OledDisplay<SSD130xI2c128x64Driver>;

DaisySeed hw;
Display   display;

enum Knob
{
    K_DEPTH,
    K_BEAT,
    K_MIX,
    K_RELEASE,
    K_FILTER,
    K_FLANGER,
    K_CRUSH,
    K_COUNT
};
static const Pin kKnobPins[K_COUNT] = {pins::DEPTH,
                                       pins::BEAT,
                                       pins::MIX,
                                       pins::RELEASE,
                                       pins::FILTER,
                                       pins::FLANGER,
                                       pins::CRUSH};
AnalogControl knobs[K_COUNT];

enum Pad
{
    P_ROLL,
    P_KICK,
    P_CLAP,
    P_HAT,
    P_RELEASE,
    P_COUNT
};
static const Pin kPadPins[P_COUNT] = {pins::PAD_ROLL,
                                      pins::PAD_KICK,
                                      pins::PAD_CLAP,
                                      pins::PAD_HAT,
                                      pins::PAD_RELEASE};
Switch pads[P_COUNT];
Switch tap;
Encoder encoder;

GPIO led_clip, led_beat, relay, oled_res;

TapTempo  tempo;
DjFilter  filter;
DjFlanger flanger;
DjCrush   crush;

// Scene FX (come nel README): l'encoder sceglie, la pressione accende/spegne
static const char* kScenes[] = {"BPF ECHO",
                                "ECHO",
                                "NOISE",
                                "SPIRAL UP",
                                "REVERB UP",
                                "HPF ECHO",
                                "LPF ECHO",
                                "CRUSH ECHO",
                                "SPIRAL DOWN",
                                "REVERB DOWN"};
static constexpr int kSceneCount = sizeof(kScenes) / sizeof(kScenes[0]);
int                  scene       = 0;
bool                 scene_on    = false;

// Scambio tra callback audio e ciclo principale
volatile bool     beat_flag = false;
volatile bool     clip_flag = false;

static void AudioCallback(AudioHandle::InputBuffer  in,
                          AudioHandle::OutputBuffer out,
                          size_t                    size)
{
    for(auto& k : knobs)
        k.Process();

    filter.Set(knobs[K_FILTER].Value());
    // flanger: un giro di LFO ogni 2 battute
    flanger.Set(knobs[K_FLANGER].Value(), tempo.Bpm() / 120.f);
    crush.Set(knobs[K_CRUSH].Value());

    for(size_t i = 0; i < size; i++)
    {
        float l = in[0][i], r = in[1][i];
        if(fabsf(l) > kClipLevel || fabsf(r) > kClipLevel)
            clip_flag = true;
        if(tempo.Tick())
            beat_flag = true;

        filter.Process(l, r);
        flanger.Process(l, r);
        crush.Process(l, r);

        out[0][i] = l;
        out[1][i] = r;
    }
}

static void InitControls()
{
    AdcChannelConfig cfg[K_COUNT];
    for(int i = 0; i < K_COUNT; i++)
        cfg[i].InitSingle(kKnobPins[i]);
    hw.adc.Init(cfg, K_COUNT);
    float rate = hw.AudioCallbackRate();
    for(int i = 0; i < K_COUNT; i++)
        knobs[i].Init(hw.adc.GetPtr(i), rate);
    hw.adc.Start();

    for(int i = 0; i < P_COUNT; i++)
        pads[i].Init(kPadPins[i], 1000.f, Switch::TYPE_MOMENTARY, Switch::POLARITY_INVERTED);
    tap.Init(pins::TAP, 1000.f, Switch::TYPE_MOMENTARY, Switch::POLARITY_INVERTED);
    encoder.Init(pins::ENC_A, pins::ENC_B, pins::ENC_CLICK);

    led_clip.Init(pins::LED_CLIP, GPIO::Mode::OUTPUT);
    led_beat.Init(pins::LED_BEAT, GPIO::Mode::OUTPUT);
}

static void InitDisplay()
{
    // L'SSD1309 vuole un impulso sul RES prima dei comandi
    oled_res.Init(pins::OLED_RES, GPIO::Mode::OUTPUT);
    oled_res.Write(false);
    System::Delay(10);
    oled_res.Write(true);
    System::Delay(10);

    Display::Config cfg;
    auto&           t = cfg.driver_config.transport_config;
    t.i2c_config.pin_config.scl = pins::OLED_SCL;
    t.i2c_config.pin_config.sda = pins::OLED_SDA;
    t.i2c_config.speed          = I2CHandle::Config::Speed::I2C_400KHZ;
    t.i2c_address               = 0x3C;
    display.Init(cfg);
}

static void DrawDisplay()
{
    char line[24];
    display.Fill(false);

    snprintf(line, sizeof(line), "%3d BPM", (int)(tempo.Bpm() + 0.5f));
    display.SetCursor(0, 0);
    display.WriteString(line, Font_11x18, true);

    display.SetCursor(0, 24);
    display.WriteString(kScenes[scene], Font_7x10, true);
    display.SetCursor(100, 24);
    display.WriteString(scene_on ? "ON" : "--", Font_7x10, true);

    // effetti a manopola accesi
    display.SetCursor(0, 40);
    display.WriteString(filter.Active() ? "FLT" : "   ", Font_7x10, true);
    display.SetCursor(35, 40);
    display.WriteString(flanger.Active() ? "FLG" : "   ", Font_7x10, true);
    display.SetCursor(70, 40);
    display.WriteString(crush.Active() ? "CRU" : "   ", Font_7x10, true);

    // pad premuti (per il collaudo dei collegamenti)
    static const char* kPadNames[P_COUNT] = {"R", "K", "C", "H", "X"};
    for(int i = 0; i < P_COUNT; i++)
    {
        display.SetCursor(i * 14, 54);
        display.WriteString(pads[i].Pressed() ? kPadNames[i] : ".", Font_7x10, true);
    }
    display.Update();
}

int main(void)
{
    // A riposo il relè è in bypass (Q401 spento, R402 tiene basso il gate)
    hw.Init();
    relay.Init(pins::RELAY, GPIO::Mode::OUTPUT);
    relay.Write(false);

    hw.SetAudioSampleRate(SaiHandle::Config::SampleRate::SAI_48KHZ);
    hw.SetAudioBlockSize(kBlock);

    tempo.Init(kSampleRate);
    filter.Init(kSampleRate);
    flanger.Init(kSampleRate);
    crush.Init(kSampleRate);

    InitControls();
    InitDisplay();

    hw.StartAudio(AudioCallback);
    watchdog::Start(500);

    uint32_t start      = System::GetNow();
    uint32_t last_ctrl  = start;
    uint32_t last_draw  = start;
    uint32_t clip_until = 0, beat_until = 0;

    for(;;)
    {
        uint32_t now = System::GetNow();
        watchdog::Kick();

        // relè fuori bypass solo quando l'audio gira da un po'
        if(now - start > kRelayDelay)
            relay.Write(true);

        if(now != last_ctrl) // comandi a 1 kHz
        {
            last_ctrl = now;
            for(auto& p : pads)
                p.Debounce();
            tap.Debounce();
            encoder.Debounce();

            if(tap.RisingEdge())
                tempo.Tap(now);
            int inc = encoder.Increment();
            if(inc != 0)
                scene = (scene + inc + kSceneCount) % kSceneCount;
            if(encoder.RisingEdge())
                scene_on = !scene_on;
        }

        if(clip_flag)
        {
            clip_flag  = false;
            clip_until = now + 100;
        }
        if(beat_flag)
        {
            beat_flag  = false;
            beat_until = now + 60;
        }
        led_clip.Write(now < clip_until);
        led_beat.Write(now < beat_until);

        if(now - last_draw >= 50) // display a 20 Hz
        {
            last_draw = now;
            DrawDisplay();
        }
    }
}
