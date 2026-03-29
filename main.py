from ursina import *
from planet_data import planets
import math
import random
from PIL import Image
import os
import pyttsx3
import threading
from ursina.shaders import lit_with_shadows_shader, unlit_shader
from deep_translator import GoogleTranslator
from gtts import gTTS

app = Ursina(title="3D NASA Explorer")

current_lang = 'en'

def speak_threaded(text_str):
    tgt = current_lang
    def _speak():
        try:
            if tgt == 'en':
                engine = pyttsx3.init()
                engine.say(text_str)
                engine.runAndWait()
            else:
                tr = GoogleTranslator(source='en', target=tgt).translate(text_str)
                tts = gTTS(text=tr, lang=tgt)
                os.makedirs('cache', exist_ok=True)
                fn = f"cache/voice_{random.randint(100,999)}.mp3"
                tts.save(fn)
                invoke(Audio, fn, autoplay=True)
        except Exception as e:
            print("Audio Fallback Hit")
    threading.Thread(target=_speak, daemon=True).start()

Sky(color=color.black)

print("Generating FTL Starfield...")
stars = []
for _ in range(1200):
   s = Entity(model='cube', color=color.white.tint(random.uniform(-0.5, 0)),
        scale=(random.uniform(0.1, 0.4), random.uniform(0.1, 0.4), random.uniform(0.1, 1.0)), 
        position=(random.uniform(-800, 800), random.uniform(-300, 300), random.uniform(50, 1000)))
   stars.append(s)

planet_entities = []
asteroids = []
t = 0 
time_scale = 1.0
last_spoken_planet = None

hud_container = Entity(parent=camera.ui, enabled=False)
flex_card_bg = Entity(parent=hud_container, model=Quad(radius=0.03), color=color.rgba(10, 20, 40, 230), scale=(0.7, 0.45), position=(0.50, 0.20), z=1)
title_txt = Text(parent=hud_container, text=' ', scale=2.5, position=(0.20, 0.38), color=color.cyan, z=-1)
dist_txt = Text(parent=hud_container, text=' ', scale=1.3, position=(0.20, 0.25), color=color.light_gray, z=-1)
comp_txt = Text(parent=hud_container, text=' ', scale=1.1, position=(0.20, 0.15), color=color.lime, z=-1)
desc_txt = Text(parent=hud_container, text=' ', scale=1.2, position=(0.20, 0.05), wordwrap=24, color=color.white, z=-1)

warp_ui_txt = Text(parent=camera.ui, text='HYPERDRIVE ENGAGED', scale=3.5, position=(0.0, 0.35), origin=(0,0), color=color.clear, z=-5)
warp_flash = Entity(parent=camera.ui, model='quad', color=color.white, scale=(2,2), z=-10, alpha=0)

text_targets = {title_txt: "", dist_txt: "", comp_txt: "", desc_txt: ""}
inspection_globe = Entity(parent=hud_container, model='sphere', scale=0.25, position=(0.0, 0.20), color=color.white, double_sided=True, z=-2, shader=unlit_shader)
locked_planet = None

AmbientLight(color=color.rgba(30, 30, 40, 0.5)) 
PointLight(position=(0,0,0), color=color.white) 

pivot_solar = Entity(position=(0,0,0)) 
available_systems = ['solar', 'trappist', 'cancri', 'sagittarius', 'hd189733', 'pulsar']
sys_names = {
    'solar': 'MILKY WAY: SOLAR SYSTEM',
    'trappist': 'TRAPPIST-1 EXOPLANETS',
    'cancri': '55 CANCRI BINARY SYSTEM',
    'sagittarius': 'SAGITTARIUS A* (GALAXY CORE)',
    'hd189733': 'HD 189733 B (NIGHTMARE)',
    'pulsar': 'PSR B1257+12 (DEAD PULSAR)'
}
current_system_idx = 0
is_warping = False

# --- HYPERDRIVE NAVIGATION UI ---
def warp_next():
    global current_system_idx
    i = (current_system_idx + 1) % len(available_systems)
    trigger_warp(available_systems[i])

def warp_prev():
    global current_system_idx
    i = (current_system_idx - 1) % len(available_systems)
    trigger_warp(available_systems[i])

btn_prev = Button(parent=camera.ui, text='< PREVIOUS GALAXY', scale=(0.3, 0.08), position=(-0.25, -0.42), color=color.rgba(10, 25, 50, 230), highlight_color=color.cyan.tint(-0.2), text_color=color.white, z=-20)
btn_next = Button(parent=camera.ui, text='NEXT GALAXY >', scale=(0.3, 0.08), position=(0.25, -0.42), color=color.rgba(10, 25, 50, 230), highlight_color=color.cyan.tint(-0.2), text_color=color.white, z=-20)

btn_prev.on_click = warp_prev
btn_next.on_click = warp_next

def input(key):
    global locked_planet
    if key == 'escape': application.quit()
    elif key == 'left mouse down':
        if mouse.hovered_entity and hasattr(mouse.hovered_entity, 'planet_name'):
            locked_planet = mouse.hovered_entity
        else:
            if str(type(mouse.hovered_entity)) != "<class 'ursina.prefabs.button.Button'>": 
                locked_planet = None
    elif key == 'space': trigger_warp()

def _update_ui(val_name, val_dist, val_comp, val_desc):
    title_txt.text = " "
    dist_txt.text = " "
    comp_txt.text = " "
    desc_txt.text = " "
    text_targets[title_txt] = val_name
    text_targets[dist_txt] = val_dist
    text_targets[comp_txt] = val_comp
    text_targets[desc_txt] = val_desc

def fetch_translation_threaded(planet):
    tgt = current_lang
    dist_str = f"DIST: {planet.planet_data['distance'] * 10} M KM" if planet.planet_data['system'] != 'trappist' else "DIST: 39 LIGHTYEARS"
    comp_str = f"COMP: {planet.planet_data['composition']}"
        
    if tgt == 'en':
        invoke(_update_ui, planet.planet_name.upper(), dist_str, comp_str, planet.planet_data['description'])
    else:
        try:
            tr = GoogleTranslator(source='en', target=tgt)
            n = tr.translate(planet.planet_name.upper())
            d = tr.translate(planet.planet_data['description'])
            c = tr.translate(comp_str)
            invoke(_update_ui, n, dist_str, c, d)
        except Exception as e:
            invoke(_update_ui, planet.planet_name.upper(), dist_str, comp_str, planet.planet_data['description'])

def generate_asteroids(sys_name):
    global asteroids
    count = 0 if sys_name == 'sagittarius' else 120
    for _ in range(count):
        orbit_dist = random.uniform(17, 20)
        angle = random.uniform(0, math.tau)
        rock = Entity(parent=pivot_solar, model='sphere', color=color.dark_gray, scale=random.uniform(0.05, 0.2), position=(math.cos(angle)*orbit_dist, random.uniform(-0.5, 0.5), math.sin(angle)*orbit_dist), double_sided=True, shader=lit_with_shadows_shader)
        rock.orbit_dist = orbit_dist
        rock.orbit_speed = random.uniform(0.1, 0.3)
        rock.angle = angle
        asteroids.append(rock)

def load_system(sys_name):
    global planet_entities, locked_planet, last_spoken_planet
    locked_planet = None
    last_spoken_planet = None
    hud_container.enabled = False
    
    for e in planet_entities: destroy(e)
    for a in asteroids: destroy(a)
    planet_entities.clear()
    asteroids.clear()
    
    pivot_solar.rotation_x = 0
    pivot_solar.rotation_y = 0
    camera.position = (0, 15, -60)

    for name, data in planets.items():
        if data.get('system', 'solar') == sys_name:
            tex_path = data['texture']
            if os.path.exists(tex_path):
                tex = Texture(Image.open(tex_path))
                col = color.white
            else:
                tex = None
                col = getattr(color, data['color'])

            loaded_shader = unlit_shader if data['speed'] == 0 else lit_with_shadows_shader
            p = Entity(parent=pivot_solar, model='sphere', color=col, texture=tex, scale=data['radius'], position=(data['distance'], 0, 0), collider='sphere', double_sided=True, shader=loaded_shader)
            p.planet_name = name
            p.planet_data = data
            planet_entities.append(p)
    generate_asteroids(sys_name)
    speak_threaded(f"Arrived at system {sys_names[sys_name]}")
    
# --- TARGETED FTL WARP DRIVE ARCHITECTURE ---
target_system_id = None
target_planet_entity = None

def trigger_warp(target_sys=None):
    global is_warping, target_system_id, current_system_idx
    if is_warping: return
    
    if target_sys is None:
        current_system_idx = (current_system_idx + 1) % len(available_systems)
        target_system_id = available_systems[current_system_idx]
    else:
        target_system_id = target_sys
        try: current_system_idx = available_systems.index(target_sys)
        except: pass

    is_warping = True
    hud_container.enabled = False
    warp_ui_txt.text = f"HYPERSPACE JUMP..."
    warp_ui_txt.animate_color(color.red, duration=0.2)
    
    for s in stars:
        s.animate_scale_z(random.uniform(500, 800), duration=0.5, curve=curve.in_expo)
        s.animate_color(color.cyan, duration=0.5)
        
    camera.shake(duration=2, magnitude=2.5)
    camera.animate('fov', 150, duration=1.0, curve=curve.in_out_expo)
    
    warp_flash.animate_color(color.rgba(255,255,255,255), duration=0.2, delay=0.8)
    invoke(actually_swap_system, delay=1.0)
    warp_flash.animate_color(color.clear, duration=1.0, delay=1.0)
    invoke(end_warp, delay=1.5)

def actually_swap_system():
    global target_system_id
    load_system(target_system_id)
    warp_ui_txt.text = f"ARRIVING AT: {sys_names.get(target_system_id, 'UNKNOWN COORDS')}"

def __end_is_warping():
    global is_warping, target_planet_entity, locked_planet
    is_warping = False
    
    if target_planet_entity:
        for e in planet_entities:
            if e.planet_name == target_planet_entity:
                locked_planet = e
                break
        target_planet_entity = None

def end_warp():
    global is_warping
    camera.animate('fov', 40, duration=1.0, curve=curve.out_expo)
    for s in stars:
        s.animate_scale_z(random.uniform(0.1, 1.0), duration=1.0, curve=curve.out_expo)
        s.animate_color(color.white.tint(random.uniform(-0.5, 0)), duration=1.0)
    warp_ui_txt.animate_color(color.clear, duration=1.5)
    invoke(__end_is_warping, delay=1.5)

load_system('solar')

def update():
    global t, last_spoken_planet, locked_planet, time_scale
    
    if is_warping:
        camera.z += time.dt * 300 
        pivot_solar.rotation_y += time.dt * 150
    else:
        if mouse.velocity[0] != 0 or mouse.velocity[1] != 0: time_scale = lerp(time_scale, 0.0, time.dt * 15)
        else: time_scale = lerp(time_scale, 1.0, time.dt * 3)
        t += time.dt * time_scale
        
        if held_keys['w']: camera.z += time.dt * 150 
        if held_keys['s']: camera.z -= time.dt * 150 
        if mouse.left:
            pivot_solar.rotation_y += mouse.velocity[0] * 300
            pivot_solar.rotation_x = clamp(pivot_solar.rotation_x - mouse.velocity[1] * 300, -60, 60)
        
        for entity in planet_entities:
            dist = entity.planet_data['distance']
            speed = entity.planet_data['speed']
            if speed != 0:
                entity.x = math.cos(t * speed) * dist
                entity.z = math.sin(t * speed) * (dist * 0.5) if (entity.planet_data['system'] == 'sagittarius' and speed == 3.0) else math.sin(t * speed) * dist
            entity.rotation_y += time.dt * time_scale * 20 

        for rock in asteroids:
            rock.angle += time.dt * time_scale * rock.orbit_speed
            rock.x = math.cos(rock.angle) * rock.orbit_dist
            rock.z = math.sin(rock.angle) * rock.orbit_dist

        if hud_container.enabled: inspection_globe.rotation_y -= time.dt * 50

        if locked_planet:
            hud_container.enabled = True
            inspection_globe.texture = locked_planet.texture
            inspection_globe.color = locked_planet.color
            
            if last_spoken_planet != locked_planet.planet_name:
                last_spoken_planet = locked_planet.planet_name
                speak_threaded(locked_planet.planet_data['tts'])
                threading.Thread(target=fetch_translation_threaded, args=(locked_planet,), daemon=True).start()
                
            for txt_obj, target_str in text_targets.items():
                if len(txt_obj.text) < len(target_str):
                    txt_obj.text = target_str[:len(txt_obj.text) + 2]
        else:
            hud_container.enabled = False
            last_spoken_planet = None

app.run()
