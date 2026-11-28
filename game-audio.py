"""Smooth Retro Arcade Synth Music & SFX for Pixel Blaster DX & Ledgebound"""
import math
import struct

try:
	import pygame
except ImportError:
	pygame = None

_current_mode = None
_music_channel = None
_music_cache = {}
_sfx_cache = {}

SFX_PRESETS = {
	'shoot': (780, 320, 0.08, 0.14),
	'boom': (180, 52, 0.24, 0.20),
	'power': (440, 980, 0.18, 0.16),
	'hit': (160, 75, 0.16, 0.18),
}


def _ensure_mixer():
	if pygame is None:
		return False
	try:
		if not pygame.mixer.get_init():
			pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=1024)
		return True
	except Exception:
		return False


def _warm_tone(freq, bass_freq, dur, vol=0.14):
	sr = 22050
	n = max(1, int(sr * dur))
	out = []
	for i in range(n):
		t = i / sr
		prog = i / n
		env = math.sin(math.pi * min(1.0, prog * 1.15)) ** 0.7
		# Warm triangle + soft sine melody + gentle bass octave
		phase = (freq * t) % 1.0
		tri = 4.0 * abs(phase - 0.5) - 1.0
		sine = math.sin(2.0 * math.pi * freq * t)
		bass = math.sin(2.0 * math.pi * bass_freq * t) * 0.45
		sample = (tri * 0.45 + sine * 0.55 + bass) * env * vol
		out.append(int(max(-32767, min(32767, sample * 32767))))
	return out


def _build_loop_sound(mode):
	if mode == "menu":
		step = 0.28
		seq = ((261.63, 130.81), (329.63, 130.81), (392.00, 130.81), (523.25, 130.81), (440.00, 110.00), (392.00, 110.00), (329.63, 130.81), (293.66, 146.83))
	elif mode == "boss":
		step = 0.18
		seq = ((146.83, 73.42), (174.61, 73.42), (220.00, 73.42), (174.61, 73.42), (164.81, 82.41), (196.00, 82.41), (246.94, 82.41), (196.00, 82.41))
	else:
		step = 0.20
		seq = ((329.63, 130.81), (392.00, 130.81), (523.25, 130.81), (392.00, 130.81), (349.23, 110.00), (440.00, 110.00), (523.25, 110.00), (493.88, 98.00))
	samples = []
	for f_mel, f_bass in seq:
		samples.extend(_warm_tone(f_mel, f_bass, step, 0.13))
	buf = bytearray(len(samples) * 2)
	for idx, val in enumerate(samples):
		struct.pack_into('<h', buf, idx * 2, val)
	return pygame.mixer.Sound(buffer=bytes(buf))


def play_sfx(name):
	if not _ensure_mixer() or name not in SFX_PRESETS:
		return
	try:
		if name not in _sfx_cache:
			f0, f1, dur, vol = SFX_PRESETS[name]
			sr = 22050
			n = max(1, int(sr * dur))
			buf = bytearray(n * 2)
			phase = 0.0
			for i in range(n):
				prog = i / n
				freq = f0 + (f1 - f0) * prog
				phase += (2.0 * math.pi * freq) / sr
				env = math.sin(math.pi * min(1.0, prog * 1.2))
				val = int(max(-32767, min(32767, math.sin(phase) * env * vol * 32767)))
				struct.pack_into('<h', buf, i * 2, val)
			_sfx_cache[name] = pygame.mixer.Sound(buffer=bytes(buf))
		_sfx_cache[name].play()
	except Exception:
		pass


def _set_music(mode):
	global _current_mode, _music_channel
	if not _ensure_mixer():
		return
	if _current_mode == mode and _music_channel is not None and _music_channel.get_busy():
		return
	stop_audio()
	try:
		if mode not in _music_cache:
			_music_cache[mode] = _build_loop_sound(mode)
		_music_channel = _music_cache[mode].play(loops=-1)
		_current_mode = mode
	except Exception:
		pass


def play_menu_music():
	_set_music('menu')


def play_game_music():
	_set_music('game')


def play_boss_music():
	_set_music('boss')


def stop_audio():
	global _current_mode, _music_channel
	_current_mode = None
	if _music_channel is not None:
		try:
			_music_channel.stop()
		except Exception:
			pass
		_music_channel = None
