# ⏰ Clock, Stopwatch, Alarm & Timer

A simple desktop application built with **Python (Tkinter)**.  
Features a digital clock, stopwatch, alarm, and countdown timer with a pink theme.  

---

## ✨ Features
- **Digital Clock** with 12h/24h toggle  
- **Stopwatch** (Start / Stop / Reset)  
- **Alarm** with popup + sound (choose your own `alarm.wav`)  
- **Countdown Timer** with popup + sound  
- **Pink styled UI** 🎀  

---

## 🖼 Screenshot
*(You can add a screenshot here later)*

---

## 📦 Requirements
- Python 3.10+  
- Tkinter (comes with Python)  
- winsound (Windows built-in)  
- [playsound](https://pypi.org/project/playsound/) (if you want custom sounds)

Install dependencies with:
```bash
pip install -r requirements.txt
```

---

## ▶️ Usage
1. Clone or download this project.
2. Place your **`alarm.wav`** file in the same folder as `clock_app.py`.
3. Run the app:
```bash
python clock_app.py
```

---

## 📦 Build Executable
To create a standalone `.exe` with icon + sound:

```powershell
python -m PyInstaller --onefile --noconsole --icon=icon.ico --add-data "alarm.wav;." clock_app.py
```

- `icon.ico` → app icon  
- `alarm.wav` → bundled alarm sound  

The built app will appear in the **`dist/`** folder.

---

## 📝 Notes
- Works on **Windows** (uses `winsound`).  
- On other OS (Linux/macOS) replace sound with [playsound](https://pypi.org/project/playsound/) or `pygame`.  
- You can swap the alarm sound by replacing `alarm.wav` with any `.wav` file.  

---

## 📜 License
MIT License – free to use and modify.
