# SmartSITE - Getting Started Guide

## 🎯 Quick Start (5 minutes)

### Step 1: Activate Virtual Environment

**Windows:**
```cmd
cd SmartSITE
..\object detection\Scripts\activate
```

**Mac/Linux:**
```bash
cd SmartSITE
source ../object\ detection/bin/activate
```

### Step 2: Run Demo

```bash
python main.py --demo
```

You should see:
```
╔═══════════════════════════════════════════════════════════╗
║         🏗️  SmartSITE - Demo Mode                        ║
║    Construction Site Safety Intelligence System v1.0      ║
║                                                           ║
║  System is READY and waiting for video input...           ║
...
```

### Step 3: Process Your First Video

Place a video file in `data/raw/` then run:

```bash
python main.py --video data/raw/your_video.mp4
```

You'll see real-time processing with:
- Detection counting
- PPE compliance analysis
- Safety alert generation
- Progress updates

### Step 4: View Results

Results are saved to:
- **Database**: `data/db/smartsite.db`
- **Annotated Video**: `data/processed/output.mp4` (if --output specified)
- **Logs**: `logs/smartsite.log`

---

## 📊 Understanding the Output

### Demo Run Results

After processing completes, you'll see a summary:

```
═══════════════════════════════════════════════════════════
🏗️  SMARTSITE - ANALYSIS COMPLETE
═══════════════════════════════════════════════════════════

Session: Session_20260325_143022
Video: path/to/video.mp4
Duration: 45.3 seconds
Frames Processed: 679

📊 STATISTICS:
  • Total Detections: 2,341
  • Avg per Frame: 3.4
  • PPE Violations: 23
  • Safety Alerts: 18
  • Total Issues: 41

⚠️  CRITICAL ALERTS:
  • Unsafe proximity detected (120px < 150px)
  • Congestion detected: 4 workers in area
  • PPE violation: Missing hard hat
  ...
═══════════════════════════════════════════════════════════
```

### Key Metrics Explained

- **Total Detections**: Number of objects detected across all frames
- **PPE Violations**: People not wearing required safety gear
- **Safety Alerts**: Behavioral anomalies detected
- **Compliance Rate**: Percentage of workers with proper PPE

---

## 🎨 Interactive Dashboard

### Launch Dashboard

```bash
python src/dashboard/app.py
```

Then visit: **http://localhost:5000**

### Dashboard Features
- Real-time statistics
- Safety alerts viewer
- PPE compliance tracking
- System health monitoring

---

## 📹 Video Processing Options

### Basic Processing

```bash
python main.py --video video.mp4
```

### Save Annotated Output

```bash
python main.py --video input.mp4 --output output.mp4
```

Creates an annotated video with:
- Bounding boxes around detections
- Safety alerts displayed
- Real-time statistics overlay
- Object labels and confidence scores

### Custom Configuration

```bash
python main.py --video video.mp4 --config custom_config.yaml
```

---

## 🔧 Configuration Guide

### Edit config/config.yaml

```yaml
# Detection confidence (0-1, higher = stricter)
model:
  confidence_threshold: 0.45

# Enable/disable features
alerts:
  missing_ppe_alert: true
  unsafe_behavior_alert: true

# Video processing
video:
  target_width: 1280
  target_height: 720
  output_fps: 15
```

### Common Configurations

**For High-Quality Output** (slower processing):
```yaml
video:
  target_width: 1920
  target_height: 1080
  output_fps: 30
```

**For Fast Processing** (lower quality):
```yaml
video:
  target_width: 640
  target_height: 480
  output_fps: 5
model:
  confidence_threshold: 0.6
```

**For GPU Processing**:
```yaml
model:
  device: "cuda"
  confidence_threshold: 0.40  # Lower = more detections
```

---

## 💾 Database & Data Management

### View Database Contents

```bash
# Lists all sessions
python -c "
from src.database import DatabaseManager
db = DatabaseManager()
# Query your data here
"
```

### Backup Data

```bash
# Copy database
cp data/db/smartsite.db data/db/smartsite_backup.db
```

### Clear Old Data

```bash
# Delete old session (be careful!)
rm data/db/smartsite.db
# New database created on next run
```

---

## 🐛 Troubleshooting

### Issue: "No OpenCV"
```bash
pip install opencv-python
```

### Issue: "CUDA not found"
Edit `config/config.yaml`:
```yaml
model:
  device: "cpu"  # Use CPU instead
```

### Issue: Slow Processing
- Reduce video resolution in config
- Use CPU mode if GPU memory is low
- Lower confidence threshold

### Issue: No Detections
- Check video quality (should be clear)
- Lower confidence threshold
- Ensure YOLOv8 model was downloaded

---

## ✅ Verification Checklist

After installation, verify:

- [ ] Virtual environment activated
- [ ] All requirements installed: `pip list | grep -E "torch|ultralytics|opencv"`
- [ ] Demo runs: `python main.py --demo`
- [ ] Sample video processes: `python main.py --video data/raw/test.mp4`
- [ ] Database created: `data/db/smartsite.db` exists
- [ ] Dashboard loads: `http://localhost:5000` accessible

---

## 📚 Next Steps

1. **Explore Features**
   - Try different video files
   - Review generated reports
   - Check database contents

2. **Customize Settings**
   - Edit config/config.yaml
   - Adjust alert thresholds
   - Configure video output

3. **Advanced Usage**
   - Train custom model (see README.md)
   - Extend detection classes
   - Integrate with other systems

4. **Production Deployment**
   - Set up continuous processing
   - Configure automated alerts
   - Integrate with management systems

---

## 📞 Support & Documentation

- **Main Documentation**: See `README.md`
- **Code Examples**: Check `main.py` for usage patterns
- **Issues**: Check `logs/smartsite.log` for errors
- **Questions**: Review documentation in docstrings

---

## 🎉 You're Ready!

SmartSITE is now installed and ready to monitor construction site safety.

**Next command:**
```bash
python main.py --demo
```

**Then explore with your own videos:**
```bash
python main.py --video data/raw/your_video.mp4
```

Happy analyzing! 🏗️
