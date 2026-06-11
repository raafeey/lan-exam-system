# 🎓 LAN Exam System

A fully offline, LAN-based examination platform for university computer labs. The teacher runs a server on their PC; students take exams via browser on the same network — no internet required.

![Tech](https://img.shields.io/badge/Vue-3-42b883) ![Tech](https://img.shields.io/badge/Flask-3-000000) ![Tech](https://img.shields.io/badge/SQLite-3-003B57) ![Tech](https://img.shields.io/badge/Socket.IO-realtime-010101)

## ✨ Features

### Teacher
- 📊 **Dashboard** with live stats and quick actions
- 👥 **Student management** — import from Excel, search, reset passwords
- 📝 **Paper builder** — drag-and-drop editor for all 6 question types
- 📥 **Excel import** with parsed preview before confirming
- 🎯 **Exam control** — create, start, end, force-submit
- 📡 **Real-time monitoring** via WebSocket — live status, progress bars, tab-switch violations
- ✅ **Auto + manual grading** — objective auto-graded, side-by-side subjective grader with keyboard shortcuts
- 📈 **Results & analytics** — ECharts score distribution, pass-rate donut, Excel/PDF export
- 👤 **Multi-teacher accounts** with admin/teacher roles
- 🌙 **Dark mode**

### Student
- 🔐 Simple login (Student ID + last 5 digits)
- ⏱️ **Per-student countdown** with red-flash warning in the last 5 minutes
- 🧭 **Question navigator** with color-coded status (answered / unanswered / marked / current)
- 💾 **Auto-save every 30 seconds** + breakpoint resume after disconnect
- ✍️ **Rich text editor** (TipTap) for short answers, **Monaco code editor** for programming
- 🛡️ **Anti-cheat** — tab-switch / window-blur detection, fullscreen enforcement, paste detection
- ✅ Double-confirm submit with unanswered count

## 🚀 Quick Start (Production)

```powershell
.\start.ps1
```

This installs everything, builds both apps, and starts the server. Then open:
- **Teacher:** http://localhost:5000/teacher
- **Students:** http://<TEACHER_IP>:5000/student

## 🛠️ Development Mode

```powershell
.\start-dev.ps1
```

Opens 3 terminals (backend :5000, teacher :3000, student :3001) with hot reload.

## 🔑 Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin Teacher | `admin` | `admin123` |
| Sample Students | `2024100101`–`2024100105` | last 5 digits (e.g. `00101`) |

## 📂 Project Structure

```
lan-exam-system/
├── server/          Flask + SocketIO + SQLAlchemy backend
├── teacher-app/     Vue 3 teacher SPA
├── student-app/     Vue 3 student SPA
├── sample-data/     Excel templates (auto-generated)
├── start.ps1        Production launcher
└── start-dev.ps1    Development launcher
```

## 🧪 Testing the Full Flow

1. Run `start.ps1`, log in as `admin`
2. **Students → Import Excel** → choose `sample-data/students_template.xlsx`
3. **Papers → Import** → choose `sample-data/paper_template.xlsx` → preview → confirm
4. **Exams → Create** → pick the paper → Create → **Start**
5. Open `/student` in another browser/tab → log in as `2024100101` / `00101`
6. Confirm name → read instructions → take the exam
7. Back on teacher **Monitor** → watch live status update
8. **End Exam** → auto-grading runs → **Grading** to score subjective answers
9. **Results** → view charts → export Excel/PDF

## 📋 Question Types

`single_choice` · `multiple_choice` · `true_false` · `fill_blank` · `short_answer` · `programming`

Objective types are auto-graded; `short_answer` and `programming` need manual grading; `fill_blank` auto-grades via keyword matching when keywords are provided.
