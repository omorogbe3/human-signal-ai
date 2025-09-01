# 🧠 Human-Signal AI: Where Computer Vision Meets Cognitive States

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-orange.svg)](https://opencv.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-red.svg)](https://mediapipe.dev/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Real-time AI system that tracks human attention, fatigue, stress, happiness, and sadness through live webcam input using advanced computer vision and machine learning techniques.**

## ✨ Features

### 🎯 **Cognitive State Detection**
- **Attention Monitoring**: Real-time focus and engagement tracking
- **Fatigue Detection**: Eye blink rate and facial expression analysis
- **Stress Assessment**: Facial muscle tension and micro-expressions
- **Happiness Recognition**: Smile intensity and positive emotion detection
- **Sadness Detection**: Frown patterns and negative emotion analysis
- **Confidence Scoring**: Overall detection reliability assessment

### 📹 **Advanced Camera System**
- **Live Webcam Feed**: Real-time video processing and analysis
- **Face Detection**: High-accuracy facial landmark detection using MediaPipe
- **Posture Analysis**: Shoulder and neck position monitoring
- **Camera Overlay**: Real-time cognitive state visualization on video feed
- **Fullscreen Mode**: Immersive viewing experience for monitoring
- **Transparency Controls**: Adjustable overlay opacity

### 🖥️ **Interactive Dashboard**
- **Real-time Charts**: Live plotting of cognitive state trends
- **Status Indicators**: System health and face detection status
- **Alert System**: Instant notifications for concerning states
- **Responsive Design**: Modern, mobile-friendly interface
- **WebSocket Streaming**: Real-time data updates without page refresh

### 🚀 **Performance & Reliability**
- **Local Processing**: All data processed locally for privacy
- **Optimized Pipeline**: Efficient computer vision algorithms
- **Error Handling**: Robust error recovery and logging
- **Configuration Management**: Centralized settings and customization

## 🏗️ Architecture

```
Human-Signal AI
├── 🎥 Vision Pipeline (OpenCV + MediaPipe)
│   ├── Face Detection & Landmark Extraction
│   ├── Posture Analysis & Body Position
│   └── Real-time Video Processing
├── 🧠 Cognitive Analysis (TensorFlow + NumPy)
│   ├── State Machine for Cognitive States
│   ├── Machine Learning Models
│   └── Real-time Data Processing
├── 🌐 Web Interface (FastAPI + WebSockets)
│   ├── RESTful API Endpoints
│   ├── Real-time Data Streaming
│   └── Interactive Dashboard
└── 🔧 System Management
    ├── Configuration & Logging
    ├── Error Handling & Recovery
    └── Performance Monitoring
```

## 🚀 Quick Start

### Prerequisites
- **Python 3.8+** with pip
- **Webcam** access
- **Modern web browser** (Chrome, Firefox, Safari, Edge)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/human-signal-ai.git
   cd human-signal-ai
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python main.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:8000`

### First Run
1. **Start Monitoring**: Click "🚀 Start Monitoring"
2. **Allow Camera Access**: Grant webcam permissions
3. **View Dashboard**: Monitor your cognitive states in real-time
4. **Try Fullscreen**: Click "[ ] Full Screen" for immersive view
5. **Enable Overlay**: Toggle camera overlay to see states on video

## 📱 Usage Guide

### **Basic Monitoring**
- **Start/Stop**: Use the main control buttons
- **Reset**: Clear all data and start fresh
- **Status**: Monitor system health indicators

### **Camera Controls**
- **Fullscreen**: Click "[ ] Full Screen" button for immersive view
- **Overlay Toggle**: Show/hide cognitive state indicators on video
- **Transparency**: Adjust overlay opacity with the slider
- **Exit Fullscreen**: Press Escape key or click "Exit Full Screen"

### **Dashboard Features**
- **Real-time Charts**: View cognitive state trends over time
- **Status Cards**: Monitor system components and face detection
- **Alerts**: Get notified of concerning cognitive states
- **Responsive Layout**: Works on desktop, tablet, and mobile

## 🔧 Configuration

### **System Settings** (`config.json`)
```json
{
  "camera": {
    "device_id": 0,
    "frame_width": 640,
    "frame_height": 480,
    "fps": 30
  },
  "cognitive": {
    "calibration_duration": 10,
    "alert_thresholds": {
      "attention": 0.3,
      "fatigue": 0.7,
      "stress": 0.6
    }
  },
  "ui": {
    "overlay_alpha": 0.8,
    "chart_update_interval": 1000
  }
}
```

### **Environment Variables**
```bash
# Development
export HUMAN_SIGNAL_AI_ENV=development
export LOG_LEVEL=DEBUG

# Production
export HUMAN_SIGNAL_AI_ENV=production
export LOG_LEVEL=INFO
```

## 🧪 Testing

### **Run Test Suite**
```bash
python -m pytest tests/
```

### **Test Specific Components**
```bash
# Test camera system
python -m pytest tests/test_camera.py

# Test cognitive analysis
python -m pytest tests/test_cognitive.py

# Test dashboard
python -m pytest tests/test_dashboard.py
```

### **Performance Testing**
```bash
# Benchmark cognitive analysis
python tests/benchmark_cognitive.py

# Test camera performance
python tests/benchmark_camera.py
```

## 📊 Performance

### **System Requirements**
- **CPU**: Multi-core processor (Intel i5/AMD Ryzen 5 or better)
- **RAM**: 8GB+ recommended
- **GPU**: Optional, CPU processing works well
- **Storage**: 2GB+ free space

### **Performance Metrics**
- **Frame Rate**: 25-30 FPS on modern hardware
- **Latency**: <100ms cognitive state detection
- **Accuracy**: 85%+ face detection confidence
- **Memory Usage**: <500MB typical usage

## 🔒 Security & Privacy

### **Privacy First Design**
- ✅ **Local Processing**: All data stays on your device
- ✅ **No Data Storage**: Video frames are not saved
- ✅ **No Network Transmission**: Data never leaves your computer
- ✅ **Open Source**: Transparent code for security review

### **Security Features**
- **Input Validation**: All user inputs are sanitized
- **Local Network Only**: Application runs on localhost by default
- **Dependency Scanning**: Regular security vulnerability checks
- **Secure Headers**: HTTPS-ready configuration

## 🌟 Applications

### **Education & Learning**
- **Student Engagement**: Monitor attention levels during online classes
- **Study Sessions**: Track focus and fatigue during long study periods
- **Remote Learning**: Ensure students stay engaged in virtual environments

### **Workplace Wellness**
- **Burnout Prevention**: Early detection of stress and fatigue
- **Productivity Monitoring**: Track attention and engagement levels
- **Meeting Effectiveness**: Monitor participant engagement

### **Healthcare & Research**
- **Mental Health**: Track emotional states and stress levels
- **Clinical Studies**: Research cognitive state patterns
- **Therapeutic Monitoring**: Track progress in therapy sessions

### **Driver Safety**
- **Fatigue Detection**: Monitor driver alertness
- **Attention Tracking**: Ensure focus on the road
- **Stress Monitoring**: Detect dangerous stress levels

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### **How to Contribute**
1. **Fork** the repository
2. **Create** a feature branch
3. **Make** your changes
4. **Test** thoroughly
5. **Submit** a pull request

### **Areas for Contribution**
- 🚀 **Performance Optimization**
- 🧠 **New Cognitive States**
- 📱 **Mobile App Development**
- 🎨 **UI/UX Improvements**
- 📚 **Documentation**
- 🧪 **Testing & Coverage**

## 📚 Documentation

- **[API Reference](docs/api.md)**: Complete API documentation
- **[User Guide](docs/user-guide.md)**: Detailed usage instructions
- **[Developer Guide](docs/developer-guide.md)**: Development setup and guidelines
- **[Architecture](docs/architecture.md)**: System design and components
- **[Troubleshooting](docs/troubleshooting.md)**: Common issues and solutions

## 🐛 Troubleshooting

### **Common Issues**

#### **Camera Not Working**
```bash
# Check camera permissions
# Ensure no other applications are using the camera
# Try different device IDs in config.json
```

#### **Performance Issues**
```bash
# Reduce frame resolution in config.json
# Close other applications
# Check CPU and memory usage
```

#### **Installation Problems**
```bash
# Update pip: python -m pip install --upgrade pip
# Use virtual environment
# Check Python version compatibility
```

### **Getting Help**
- 📖 **Documentation**: Check the docs folder
- 🐛 **Issues**: Search existing GitHub issues
- 💬 **Discussions**: Use GitHub Discussions
- 📧 **Contact**: Open a new issue for support

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenCV** team for computer vision capabilities
- **MediaPipe** team for facial landmark detection
- **FastAPI** team for the web framework
- **Open Source Community** for inspiration and support

## 📞 Contact

- **Project**: [GitHub Repository](https://github.com/yourusername/human-signal-ai)
- **Issues**: [GitHub Issues](https://github.com/yourusername/human-signal-ai/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/human-signal-ai/discussions)
- **Security**: [Security Policy](SECURITY.md)

---

**Made with ❤️ by the Human-Signal AI Community**

*Empowering people to understand their cognitive states through intelligent computer vision.*
