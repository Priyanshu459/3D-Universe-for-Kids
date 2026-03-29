# 3D-Universe-For-Kids Explorer 🚀

Welcome to the **3D NASA Universe Explorer**, an interactive, educational space exploration application built for modern PCs. 

This application renders a high-fidelity 3D galaxy using the Ursina engine, featuring hyperdrive warp physics, dynamic planetary orbits, multilingual AI text-to-speech, and more. Explore different star systems like the Milky Way, TRAPPIST-1, 55 Cancri, and the Sagittarius A* Galaxy Core!

---

## 💻 Installation Instructions

There are two primary ways to install and run the 3D Universe Explorer on your Windows PC:

### Method 1: The MSI Setup Wizard (Recommended)
You can seamlessly install the application using the pre-compiled `.msi` setup wizard without needing to worry about Python environments, scripts, or missing dependencies.

1. Navigate to the `dist/` directory inside this project folder.
2. Locate the file named ` 3D-Universe-For-Kids Explorer-1.0.0-win64.msi`.
3. Double-click the file to launch the **Setup Wizard**.
4. Follow the on-screen instructions to install the application to your `Program Files`.
5. Once complete, you can launch the application directly from your **Windows Start Menu** (Search for "NASA 3D Universe Explorer").

### Method 2: Running from Source
If you are a developer or prefer running the raw Python scripts:

1. Ensure you have **Python 3** installed on your machine.
2. Double-click the included `installer.pyw` GUI wizard to automatically download all the required pip dependencies (`ursina`, `pillow`, `pyttsx3`, `deep-translator`, `gTTS`).
3. Alternatively, open a terminal and run:
   ```cmd
   pip install ursina pillow pyttsx3 deep-translator gTTS
   ```
4. Run the application via the terminal:
   ```cmd
   python main.py
   ```

---

## 🕹️ Controls & Features

Once you have launched the application, jump directly into exploring different sectors of the universe using these simple controls:

### Galactic Navigation
- **Left Mouse Click (Hold & Drag)**: Rotate the entire solar system dynamically.
- **W / S Keys**: Fly the camera inward (Zoom In) or outward (Zoom Out).
- **Spacebar**: Engage the FTL (Faster-Than-Light) Hyperdrive warp engine.

### On-Screen UI
- **Previous Galaxy / Next Galaxy**: Click the on-screen buttons on the bottom left and right of your HUD to plot a course for a new stellar system (e.g., TRAPPIST-1, Pulsar, Sagittarius A*).
- **Planet Inspection**: Click anywhere *off* a planet to unlock the camera, or hover over/click a planet to lock on and inspect it.
- **AI Text-To-Speech HUD**: Inspecting a planet opens a deep-space informational HUD container containing the planetary composition, distance to Earth, and a full text-to-speech audio breakdown.

---

## 🛠 Advanced Developer Details 
- **Computer Vision Hardware Tracking**: Advanced users will notice the repository includes `gesture_tracker.py` and Google MediaPipe (`.task`) neural networks. This is the foundation for upcoming real-time webcam gesture controls designed for kids.
- **Translations Engine**: The included cache relies on Google Translate AI engines to synthesize language data dynamically into the `cache/` directory.

Enjoy your cinematic flight through the galaxy!
