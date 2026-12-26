(function () {
    const STORAGE_KEY = 'matharena_sound_muted';
    let audioCtx = null;

    function isMuted() {
        try {
            return localStorage.getItem(STORAGE_KEY) !== '0';
        } catch (e) {
            return true;
        }
    }

    function setMuted(muted) {
        try {
            localStorage.setItem(STORAGE_KEY, muted ? '1' : '0');
        } catch (e) {}
        updateToggleButtons();
    }

    function getContext() {
        const AudioContextClass = window.AudioContext || window.webkitAudioContext;
        if (!AudioContextClass) return null;
        if (!audioCtx) {
            audioCtx = new AudioContextClass();
        }
        if (audioCtx.state === 'suspended') {
            audioCtx.resume().catch(function () {});
        }
        return audioCtx;
    }

    function playTone(ctx, freq, startOffset, duration, type, peakGain) {
        const now = ctx.currentTime + startOffset;
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = type || 'triangle';
        osc.frequency.setValueAtTime(freq, now);
        gain.gain.setValueAtTime(0.0001, now);
        gain.gain.linearRampToValueAtTime(peakGain, now + 0.015);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + duration);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now);
        osc.stop(now + duration + 0.02);
    }

    function playCorrect() {
        if (isMuted()) return;
        const ctx = getContext();
        if (!ctx) return;
        // Bright ascending major arpeggio (C5 - E5 - G5)
        playTone(ctx, 523.25, 0.00, 0.14, 'triangle', 0.16);
        playTone(ctx, 659.25, 0.09, 0.16, 'triangle', 0.16);
        playTone(ctx, 783.99, 0.18, 0.28, 'sine', 0.18);
    }

    function playWrong() {
        if (isMuted()) return;
        const ctx = getContext();
        if (!ctx) return;
        // Soft descending two-tone thud (E3 -> C3)
        playTone(ctx, 196.00, 0.00, 0.18, 'triangle', 0.16);
        playTone(ctx, 146.83, 0.14, 0.28, 'sawtooth', 0.08);
    }

    function playBadge() {
        if (isMuted()) return;
        const ctx = getContext();
        if (!ctx) return;
        // Celebratory ascending fanfare (C5 - E5 - G5 - C6)
        playTone(ctx, 523.25, 0.00, 0.16, 'triangle', 0.15);
        playTone(ctx, 659.25, 0.10, 0.16, 'triangle', 0.15);
        playTone(ctx, 783.99, 0.20, 0.20, 'triangle', 0.17);
        playTone(ctx, 1046.50, 0.30, 0.55, 'sine', 0.20);
        playTone(ctx, 1318.51, 0.30, 0.55, 'sine', 0.09);
    }

    function playTimerFiveMin() {
        if (isMuted()) return;
        const ctx = getContext();
        if (!ctx) return;
        // 5-minute warning: single soft chime
        playTone(ctx, 523.25, 0.00, 0.28, 'sine', 0.14);
    }

    function playTimerWarning() {
        if (isMuted()) return;
        const ctx = getContext();
        if (!ctx) return;
        // 1-minute warning: clear double beep
        playTone(ctx, 660.00, 0.00, 0.14, 'sine', 0.18);
        playTone(ctx, 660.00, 0.22, 0.14, 'sine', 0.18);
    }

    function playTimerUrgent() {
        if (isMuted()) return;
        const ctx = getContext();
        if (!ctx) return;
        // 20-second urgent warning: rapid ascending triple beep
        playTone(ctx, 880.00, 0.00, 0.10, 'square', 0.10);
        playTone(ctx, 987.77, 0.14, 0.10, 'square', 0.10);
        playTone(ctx, 1174.66, 0.28, 0.16, 'square', 0.12);
    }

    function playFeedback(opts) {
        opts = opts || {};
        if (opts.correct) {
            playCorrect();
        } else if (opts.wrong) {
            playWrong();
        }
        if (opts.badge) {
            const delayMs = (opts.correct || opts.wrong) ? 320 : 0;
            if (delayMs > 0) {
                setTimeout(playBadge, delayMs);
            } else {
                playBadge();
            }
        }
    }

    function updateToggleButtons() {
        const muted = isMuted();
        document.querySelectorAll('.sound-toggle-btn').forEach(function (btn) {
            btn.setAttribute('aria-pressed', muted ? 'true' : 'false');
            btn.setAttribute('title', muted ? 'Unmute sound effects' : 'Mute sound effects');
            btn.setAttribute('aria-label', muted ? 'Unmute sound effects' : 'Mute sound effects');
            const label = btn.querySelector('.sound-toggle-icon');
            if (label) {
                label.textContent = muted ? '🔇' : '🔊';
            }
        });
    }

    function toggleMute() {
        const nextMuted = !isMuted();
        setMuted(nextMuted);
        if (!nextMuted) {
            // Brief confirmation chime when unmuting (also unlocks AudioContext)
            playTone(getContext(), 659.25, 0.0, 0.12, 'sine', 0.10);
        }
    }

    window.MathArenaSounds = {
        isMuted: isMuted,
        setMuted: setMuted,
        toggleMute: toggleMute,
        playCorrect: playCorrect,
        playWrong: playWrong,
        playBadge: playBadge,
        playTimerFiveMin: playTimerFiveMin,
        playTimerWarning: playTimerWarning,
        playTimerUrgent: playTimerUrgent,
        playFeedback: playFeedback,
    };

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', updateToggleButtons);
    } else {
        updateToggleButtons();
    }
})();
