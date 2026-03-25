# SmartSITE - Quick Run Commands

Copy and paste any of the commands below to run the project!

---

## 🚀 Demo Mode (No Video Required)

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" main.py --demo
```

---

## 📹 Process a Video File

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" main.py --video "path/to/your/video.mp4" --output "path/to/output.mp4"
```

**Example:**
```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" main.py --video "data/raw/construction.mp4" --output "data/processed/analyzed.mp4"
```

---

## 🌐 Launch Web Dashboard

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" src/dashboard/app.py
```

**Then open in browser:** `http://localhost:5000`

---

## 🧪 Run Unit Tests

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" tests/test_main.py
```

---

## ✅ Run System Test (Validate All Components)

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" run_system_test.py
```

---

## 🎯 Run Demo with Custom Duration

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" main.py --demo --duration 5
```

---

## 📊 Check Database Results

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && Get-Item data/db/smartsite.db
```

---

## 📋 View Recent Logs

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && Get-ChildItem logs/ -Force | Select-Object Name, Length, LastWriteTime
```

---

## 📂 View Project Structure

```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && Get-ChildItem -Recurse -Directory
```

---

## ⚙️ Advanced Options

### Process video with custom confidence threshold
```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" main.py --video "input.mp4" --output "output.mp4" --confidence 0.5
```

### Run demo with extended output
```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" main.py --demo --verbose
```

---

## 🔧 Navigation Shortcuts

### Navigate to project directory
```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE"
```

### Activate virtual environment (if needed)
```powershell
& "..\object detection\Scripts\Activate.ps1"
```

### Quick demo + dashboard combo
```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" main.py --demo && & "..\object detection\Scripts\python.exe" src/dashboard/app.py
```

---

## 📍 Output Locations

- **Database Results:** `data/db/smartsite.db`
- **Analyzed Videos:** `data/processed/`
- **Log Files:** `logs/`
- **Models:** `data/models/`
- **Config:** `config/config.yaml`

---

## 🎯 Recommended First Steps

**Step 1 - Run Demo:**
```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" main.py --demo
```

**Step 2 - Launch Dashboard:**
```powershell
cd "c:\Users\anike\Desktop\python\Object Detection\SmartSITE" && & "..\object detection\Scripts\python.exe" src/dashboard/app.py
```

**Step 3 - Open Browser:**
```
http://localhost:5000
```

---

## ❓ Help & Troubleshooting

**Command not found error?**
- Make sure you're in the correct directory
- Use the full path: `"c:\Users\anike\Desktop\python\Object Detection\SmartSITE"`

**Python not found?**
- Use the full venv path: `& "..\object detection\Scripts\python.exe"`

**Port 5000 already in use?**
- Edit `config/config.yaml` and change `dashboard.port` to a different number like `5001`

---

**Ready to run? Pick a command above and copy-paste!** 🚀
