// Effetti a manopola: FILTER (HPF/LPF), FLANGER, WAH. Stereo, sempre in serie.
// Manopola a 0 (o al centro per FILTER) = effetto spento e segnale intatto.
#pragma once
#include <cmath>
#include "daisysp.h"

// Interpolazione esponenziale tra due frequenze, t in 0..1
inline float ExpMap(float t, float f0, float f1)
{
    return f0 * powf(f1 / f0, t);
}

class DjFilter
{
  public:
    void Init(float sr)
    {
        for(auto& f : svf_)
        {
            f.Init(sr);
            f.SetRes(0.25f);
            f.SetDrive(0.f);
        }
    }

    // knob 0..1: 0-0,45 LPF, 0,45-0,55 spento, 0,55-1 HPF
    void Set(float knob)
    {
        if(knob < 0.45f)
        {
            mode_ = LP;
            freq_ = ExpMap(knob / 0.45f, 120.f, 15000.f);
        }
        else if(knob > 0.55f)
        {
            mode_ = HP;
            freq_ = ExpMap((knob - 0.55f) / 0.45f, 20.f, 6000.f);
        }
        else
            mode_ = OFF;
        for(auto& f : svf_)
            f.SetFreq(freq_);
    }

    void Process(float& l, float& r)
    {
        if(mode_ == OFF)
            return;
        svf_[0].Process(l);
        svf_[1].Process(r);
        l = mode_ == LP ? svf_[0].Low() : svf_[0].High();
        r = mode_ == LP ? svf_[1].Low() : svf_[1].High();
    }

    bool Active() const { return mode_ != OFF; }

  private:
    enum Mode
    {
        OFF,
        LP,
        HP
    };
    daisysp::Svf svf_[2];
    Mode         mode_ = OFF;
    float        freq_ = 1000.f;
};

class DjFlanger
{
  public:
    void Init(float sr)
    {
        for(auto& f : fl_)
        {
            f.Init(sr);
            f.SetDelayMs(1.f);
        }
    }

    // knob = quantità (profondità e feedback); lfo_hz legato al tempo
    void Set(float knob, float lfo_hz)
    {
        amount_ = knob < 0.03f ? 0.f : knob;
        for(auto& f : fl_)
        {
            f.SetLfoDepth(0.3f + 0.6f * amount_);
            f.SetFeedback(0.2f + 0.6f * amount_);
            f.SetLfoFreq(lfo_hz);
        }
    }

    void Process(float& l, float& r)
    {
        float wl = fl_[0].Process(l), wr = fl_[1].Process(r);
        if(amount_ <= 0.f)
            return; // i flanger girano comunque, così riaccendendo non c'è il salto
        float m = 0.5f * fminf(1.f, amount_ * 4.f);
        l       = l * (1.f - m) + wl * m;
        r       = r * (1.f - m) + wr * m;
    }

    bool Active() const { return amount_ > 0.f; }

  private:
    daisysp::Flanger fl_[2];
    float            amount_ = 0.f;
};

// Wah manuale: la manopola sposta un passa-banda risonante da 350 Hz a 2,5 kHz.
class DjWah
{
  public:
    void Init(float sr)
    {
        for(auto& f : svf_)
        {
            f.Init(sr);
            f.SetRes(0.7f);
            f.SetDrive(0.f);
        }
    }

    void Set(float knob)
    {
        mix_ = knob < 0.03f ? 0.f : fminf(1.f, (knob - 0.03f) * 8.f);
        float f = ExpMap(knob, 350.f, 2500.f);
        for(auto& s : svf_)
            s.SetFreq(f);
    }

    void Process(float& l, float& r)
    {
        svf_[0].Process(l);
        svf_[1].Process(r);
        if(mix_ <= 0.f)
            return;
        // passa-banda con un po' di guadagno per compensare il volume perso
        l = l * (1.f - mix_) + svf_[0].Band() * 2.f * mix_;
        r = r * (1.f - mix_) + svf_[1].Band() * 2.f * mix_;
    }

    bool Active() const { return mix_ > 0.f; }

  private:
    daisysp::Svf svf_[2];
    float        mix_ = 0.f;
};
