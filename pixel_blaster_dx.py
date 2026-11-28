"""Pixel Blaster DX - 10-Wave Arcade Space Shooter by Muhammad Ali (60 FPS)"""
import math
import os
import random
import sys

_APP_DIR = os.path.dirname(os.path.abspath(__file__))
if _APP_DIR not in sys.path:
	sys.path.insert(0, _APP_DIR)

try:
	import pygame
except ImportError:
	pygame = None

import importlib.util

def _load_game_audio():
	for fname in ('game-audio.py', 'game_audio.py'):
		path = os.path.join(_APP_DIR, fname)
		if os.path.isfile(path):
			spec = importlib.util.spec_from_file_location('pbd_game_audio', path)
			mod = importlib.util.module_from_spec(spec)
			spec.loader.exec_module(mod)
			return mod
	return None

_ga = _load_game_audio()
play_menu_music = _ga.play_menu_music if _ga else (lambda: None)
play_game_music = _ga.play_game_music if _ga else (lambda: None)
play_boss_music = _ga.play_boss_music if _ga else (lambda: None)
play_sfx = _ga.play_sfx if _ga else (lambda name: None)
stop_audio = _ga.stop_audio if _ga else (lambda: None)

WIDTH, HEIGHT = 640, 720
FPS = 60


def spawn_wave(wave):
	enemies = []
	boss = None
	if wave in (5, 10):
		bname = 'DREADNOUGHT CORE' if wave == 5 else 'OMEGA OVERLORD'
		bhp = 420 if wave == 5 else 850
		boss = {'name': bname, 'x': WIDTH / 2.0, 'y': 110.0, 'vx': 2.6, 'hp': bhp, 'max_hp': bhp, 'cool': 45}
	else:
		rows = 2 if wave <= 3 else 3
		cols = 6
		for r in range(rows):
			for c in range(cols):
				ex = 95.0 + c * 90.0
				ey = 75.0 + r * 54.0
				ehp = 20 + (wave // 3) * 10
				enemies.append({'x': ex, 'y': ey, 'vx': 1.8 + wave * 0.15, 'hp': ehp, 'cool': random.randint(40, 140)})
	return enemies, boss


def run_pixel_blaster_dx():
	if pygame is None:
		print('pygame-ce is not installed! Run: pip install pygame-ce')
		return
	pygame.init()
	screen = pygame.display.set_mode((WIDTH, HEIGHT))
	pygame.display.set_caption('Pixel Blaster DX - Arcade Space Shooter by Muhammad Ali')
	clock = pygame.time.Clock()
	font_big = pygame.font.SysFont('Segoe UI', 34, bold=True)
	font_hud = pygame.font.SysFont('Segoe UI', 18, bold=True)
	font_small = pygame.font.SysFont('Segoe UI', 14, bold=True)
	state = 'menu'
	px, py = WIDTH / 2.0, HEIGHT - 70.0
	hp, shield, spread_timer, shoot_cool = 100, 0, 0, 0
	wave, score = 1, 0
	bullets, enemy_bullets, drops = [], [], []
	enemies, boss = [], None
	stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3)) for _ in range(55)]

	def start_wave(w_num):
		nonlocal wave, enemies, boss, enemy_bullets
		wave = w_num
		enemy_bullets = []
		enemies, boss = spawn_wave(wave)
		if boss is not None:
			play_boss_music()
		else:
			play_game_music()

	def start_new_game():
		nonlocal px, py, hp, shield, spread_timer, shoot_cool, score, bullets, drops, state
		px, py = WIDTH / 2.0, HEIGHT - 70.0
		hp, shield, spread_timer, shoot_cool, score = 100, 1, 0, 0, 0
		bullets, drops = [], []
		state = 'play'
		start_wave(1)

	play_menu_music()
	running = True
	while running:
		clock.tick(FPS)
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
			elif event.type == pygame.KEYDOWN:
				if event.key == pygame.K_ESCAPE:
					if state == 'play':
						state = 'menu'
						play_menu_music()
					else:
						running = False
				elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and state != 'play':
					start_new_game()
			elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and state != 'play':
				start_new_game()
		for i, (sx, sy, spd) in enumerate(stars):
			ny = sy + spd
			if ny > HEIGHT:
				ny = 0
				sx = random.randint(0, WIDTH)
			stars[i] = (sx, ny, spd)
		if state == 'play':
			keys = pygame.key.get_pressed()
			if keys[pygame.K_a] or keys[pygame.K_LEFT]:
				px = max(28.0, px - 6.0)
			if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
				px = min(WIDTH - 28.0, px + 6.0)
			if keys[pygame.K_w] or keys[pygame.K_UP]:
				py = max(HEIGHT * 0.45, py - 5.2)
			if keys[pygame.K_s] or keys[pygame.K_DOWN]:
				py = min(HEIGHT - 36.0, py + 5.2)
			if shoot_cool > 0:
				shoot_cool -= 1
			if spread_timer > 0:
				spread_timer -= 1
			if (keys[pygame.K_SPACE] or keys[pygame.K_f] or pygame.mouse.get_pressed()[0]) and shoot_cool == 0:
				shoot_cool = 10
				play_sfx('shoot')
				bullets.append([px, py - 24.0, 0.0, -11.0])
				if spread_timer > 0:
					bullets.append([px - 10.0, py - 20.0, -2.2, -10.5])
					bullets.append([px + 10.0, py - 20.0, 2.2, -10.5])
			for b in list(bullets):
				b.__setitem__(0, b.__getitem__(0) + b.__getitem__(2))
				b.__setitem__(1, b.__getitem__(1) + b.__getitem__(3))
				if b.__getitem__(1) < -20:
					bullets.remove(b)
			edge_hit = False
			for e in enemies:
				e['x'] += e['vx']
				if e['x'] < 36 or e['x'] > WIDTH - 36:
					edge_hit = True
				e['cool'] -= 1
				if e['cool'] <= 0:
					enemy_bullets.append([e['x'], e['y'] + 18.0, 0.0, 5.2])
					e['cool'] = random.randint(90, 190)
			if edge_hit:
				for e in enemies:
					e['vx'] *= -1
					e['y'] += 14.0
			if boss is not None:
				boss['x'] += boss['vx']
				if boss['x'] < 90 or boss['x'] > WIDTH - 90:
					boss['vx'] *= -1
				boss['cool'] -= 1
				if boss['cool'] <= 0:
					for ang in (-0.35, 0.0, 0.35):
						enemy_bullets.append([boss['x'], boss['y'] + 34.0, math.sin(ang) * 5.4, math.cos(ang) * 5.4])
					boss['cool'] = 52 if wave == 10 else 68
			for b in list(bullets):
				hit = False
				for e in list(enemies):
					if abs(b[0] - e['x']) < 24 and abs(b[1] - e['y']) < 20:
						e['hp'] -= 15
						hit = True
						if e['hp'] <= 0:
							score += 100
							play_sfx('boom')
							if random.random() < 0.22:
								drops.append([e['x'], e['y'], random.choice(('spread', 'shield', 'heal'))])
							enemies.remove(e)
						break
				if not hit and boss is not None:
					if abs(b[0] - boss['x']) < 68 and abs(b[1] - boss['y']) < 38:
						boss['hp'] -= 15
						hit = True
						if boss['hp'] <= 0:
							score += 1500
							play_sfx('boom')
							boss = None
				if hit and b in bullets:
					bullets.remove(b)
			for eb in list(enemy_bullets):
				eb.__setitem__(0, eb.__getitem__(0) + eb.__getitem__(2))
				eb.__setitem__(1, eb.__getitem__(1) + eb.__getitem__(3))
				if eb.__getitem__(1) > HEIGHT + 20:
					enemy_bullets.remove(eb)
				elif abs(eb[0] - px) < 20 and abs(eb[1] - py) < 22:
					enemy_bullets.remove(eb)
					if shield > 0:
						shield -= 1
						play_sfx('power')
					else:
						hp = max(0, hp - 20)
						play_sfx('hit')
			for dr in list(drops):
				dr.__setitem__(1, dr.__getitem__(1) + 2.8)
				if dr.__getitem__(1) > HEIGHT + 20:
					drops.remove(dr)
				elif abs(dr[0] - px) < 26 and abs(dr[1] - py) < 26:
					if dr[2] == 'spread':
						spread_timer = 420
					elif dr[2] == 'shield':
						shield = 1
					else:
						hp = min(100, hp + 35)
					play_sfx("power")
					drops.remove(dr)
			if hp <= 0:
				state = 'gameover'
				play_menu_music()
			elif not enemies and boss is None:
				if wave >= 10:
					state = 'victory'
					play_menu_music()
				else:
					start_wave(wave + 1)
		screen.fill((10, 14, 26))
		for sx, sy, spd in stars:
			pygame.draw.circle(screen, (180, 210, 245), (sx, sy), spd)
		if state == 'menu':
			t1 = font_big.render('PIXEL BLASTER DX', True, (255, 233, 166))
			t2 = font_hud.render('10-WAVE ARCADE STARFIGHTER SHOOTER', True, (168, 236, 241))
			t3 = font_hud.render('Press SPACE or Click to Launch!', True, (158, 255, 200))
			t4 = font_small.render('WASD/Arrows: Fly  |  Space/Click: Fire  |  Esc: Menu', True, (190, 204, 224))
			screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, 200))
			screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, 255))
			screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, 340))
			screen.blit(t4, (WIDTH // 2 - t4.get_width() // 2, 395))
		else:
			for b in bullets:
				pygame.draw.rect(screen, (127, 255, 180), (int(b[0] - 3), int(b[1] - 10), 6, 16))
			for eb in enemy_bullets:
				pygame.draw.circle(screen, (255, 95, 110), (int(eb[0]), int(eb[1])), 6)
			for dr in drops:
				dc = (92, 200, 255) if dr[2] == 'spread' else ((255, 215, 80) if dr[2] == 'shield' else (127, 255, 127))
				pygame.draw.circle(screen, dc, (int(dr[0]), int(dr[1])), 10)
			for e in enemies:
				pygame.draw.polygon(screen, (245, 130, 89), [(int(e['x'] - 18), int(e['y'] - 14)), (int(e['x'] + 18), int(e['y'] - 14)), (int(e['x']), int(e['y'] + 16))])
			if boss is not None:
				bx, by = int(boss['x']), int(boss['y'])
				pygame.draw.rect(screen, (231, 76, 60), (bx - 68, by - 32, 136, 64), border_radius=10)
				pygame.draw.rect(screen, (255, 233, 166), (bx - 68, by - 32, 136, 64), 3, border_radius=10)
				pygame.draw.rect(screen, (16, 24, 39), (WIDTH // 2 - 140, 44, 280, 18))
				pygame.draw.rect(screen, (231, 76, 60), (WIDTH // 2 - 138, 46, int(276 * (boss['hp'] / boss['max_hp'])), 14))
				bl = font_small.render(boss['name'], True, (255, 244, 214))
				screen.blit(bl, (WIDTH // 2 - bl.get_width() // 2, 65))
			pygame.draw.polygon(screen, (77, 184, 255), [(int(px), int(py - 24)), (int(px - 22), int(py + 20)), (int(px + 22), int(py + 20))])
			if shield > 0:
				pygame.draw.circle(screen, (255, 215, 80), (int(px), int(py)), 30, 2)
			screen.blit(font_hud.render(f'WAVE {wave:02d}/10   SCORE: {score}   HP: {hp}', True, (255, 233, 166)), (14, 12))
			if state in ('gameover', 'victory'):
				pygame.draw.rect(screen, (16, 24, 39), (70, 250, WIDTH - 140, 180))
				pygame.draw.rect(screen, (216, 173, 93), (70, 250, WIDTH - 140, 180), 3)
				g1 = font_big.render('GALAXY SAVED!' if state == 'victory' else 'SHIP DESTROYED!', True, (158, 255, 200) if state == 'victory' else (255, 110, 120))
				g2 = font_hud.render(f'Final Score: {score}', True, (255, 233, 166))
				g3 = font_hud.render('Press SPACE or Click to Play Again', True, (168, 236, 241))
				screen.blit(g1, (WIDTH // 2 - g1.get_width() // 2, 270))
				screen.blit(g2, (WIDTH // 2 - g2.get_width() // 2, 325))
				screen.blit(g3, (WIDTH // 2 - g3.get_width() // 2, 372))
		pygame.display.flip()
	stop_audio()
	pygame.quit()


if __name__ == '__main__':
	run_pixel_blaster_dx()