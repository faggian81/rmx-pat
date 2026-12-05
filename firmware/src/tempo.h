// Tap tempo e fase della battuta, calcolata nel callback audio.
#pragma once
#include <cstdint>

class TapTempo
{
  public:
    void Init(float sample_rate)
    {
        sr_    = sample_rate;
        bpm_   = 120.f;
        phase_ = 0.f;
        count_ = 0;
    }

    // Chiamare a ogni pressione di TAP con il tempo in millisecondi.
    void Tap(uint32_t now_ms)
    {
        uint32_t dt = now_ms - last_ms_;
        last_ms_    = now_ms;
        if(dt > 2000 || dt < 250) // pausa lunga o rimbalzo: si riparte
        {
            count_ = 0;
            phase_ = 0.f; // il tap rimette in fase la battuta
            return;
        }
        hist_[count_ % kHist] = dt;
        count_++;
        int   n   = count_ < kHist ? count_ : kHist;
        float sum = 0.f;
        for(int i = 0; i < n; i++)
            sum += hist_[i];
        float bpm = 60000.f / (sum / n);
        if(bpm >= 60.f && bpm <= 200.f)
            bpm_ = bpm;
        phase_ = 0.f;
    }

    // Avanza di un campione; restituisce true sul primo campione di ogni battito.
    bool Tick()
    {
        phase_ += bpm_ / (60.f * sr_);
        if(phase_ >= 1.f)
        {
            phase_ -= 1.f;
            return true;
        }
        return false;
    }

    float Bpm() const { return bpm_; }
    float Phase() const { return phase_; }
    // Durata di un battito in campioni
    float BeatSamples() const { return 60.f * sr_ / bpm_; }

  private:
    static constexpr int kHist = 4;
    float                sr_, bpm_, phase_;
    uint32_t             hist_[kHist] = {};
    uint32_t             last_ms_     = 0;
    int                  count_;
};
