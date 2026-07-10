---

# 📚 Exam Answer Auto-Filler - User Guide

## Complete Setup & Usage Guide for Windows & Mac

---

## 📌 What You Need

- A computer (Windows or Mac)
- The "exam-automation" folder
- Your JSON answer file
- Internet connection

---

## 🔧 FIRST TIME SETUP (Do This Once)

---

### 🪟 WINDOWS USERS

**Step 1: Open Command Prompt**

```
1. Open the "exam-automation" folder
2. Click on the address bar at the top
3. Type: cmd
4. Press Enter
   (A black window will open)
```

**Step 2: Install Dependencies**

```
In the black window, type this and press Enter:
pip install -r requirements.txt

Wait for it to finish (you'll see "Successfully installed...")
```

**Step 3: Install Browser**

```
Type this and press Enter:
playwright install chromium

Wait for it to finish (you'll see "Done")
```

**Step 4: Close the window**

```
Type: exit
Press Enter
```

✅ **First time setup is complete!**

---

### 🍎 MAC USERS

**Step 1: Open Terminal**

```
Method A (Easiest):
1. Open the "exam-automation" folder
2. Right-click on the folder background
3. Select "New Terminal at Folder"
   (A white window will open)

Method B:
1. Press Command + Space
2. Type "terminal"
3. Press Enter
4. Type: cd (space)
5. Drag the "exam-automation" folder into the terminal
6. Press Enter
```

**Step 2: Install Dependencies**

```
In the terminal, type this and press Enter:
pip3 install -r requirements.txt

Wait for it to finish (you'll see "Successfully installed...")

If you see "Permission denied", type:
sudo pip3 install -r requirements.txt
(Enter your Mac password when asked)
```

**Step 3: Install Browser**

```
Type this and press Enter:
playwright install chromium

Wait for it to finish (you'll see "Done")
```

**Step 4: Close the window**

```
Type: exit
Press Enter
```

✅ **First time setup is complete!**

---

## 🚀 START THE PROGRAM (Every Time You Use It)

---

### 🪟 WINDOWS USERS

```
1. Open the "exam-automation" folder
2. Click on the address bar at the top
3. Type: cmd
4. Press Enter
5. In the black window, type: python -m app
6. Press Enter
7. Keep this window OPEN!
```

---

### 🍎 MAC USERS

```
1. Open the "exam-automation" folder
2. Right-click on the folder background
3. Select "New Terminal at Folder"
4. In the terminal, type: python3 -m app
5. Press Enter
6. Keep this window OPEN!
```

---

### ✅ You will see this message when it works:

```
============================================================
   🚀 Exam Answer Auto-Filler - Flask Server
============================================================
📌 Access at: http://localhost:5000
============================================================
```

---

## 🌐 USE THE PROGRAM

```
1. Open your browser (Chrome, Edge, Safari, or Firefox)
2. Type this in the address bar: http://localhost:5000
3. Press Enter
4. You will see the web interface
5. Upload your JSON file (click or drag and drop)
6. Select your filters:
   - Vak: Choose subject
   - Niveau: Choose level
   - Jaar: Choose year
   - Tijdvak: Choose period
7. Click "Start Automation"
8. A browser will open and start working automatically
9. Watch the progress bar and logs update
10. Wait until all questions are done
```

---

## ⏹️ STOP THE PROGRAM

```
1. Go back to the black/terminal window
2. Press Ctrl + C on your keyboard
3. Close the window
```

---

## 🔄 QUICK COMMANDS REFERENCE

| Action | Windows | Mac |
|--------|---------|-----|
| Open command window | Type `cmd` in address bar | Right-click folder → New Terminal |
| Install dependencies | `pip install -r requirements.txt` | `pip3 install -r requirements.txt` |
| Install browser | `playwright install chromium` | `playwright install chromium` |
| Start program | `python -m app` | `python3 -m app` |
| Stop program | `Ctrl + C` | `Ctrl + C` |

---

## ❓ COMMON PROBLEMS & SOLUTIONS

### Problem: "pip is not recognized" (Windows)
**Solution:** Python is not installed. Ask IT to install Python 3.8+.

### Problem: "pip3: command not found" (Mac)
**Solution:** Python is not installed. Ask IT to install Python 3.8+.

### Problem: "ModuleNotFoundError: No module named 'flask'"
**Solution:** Dependencies not installed. Run Step 2 again.

### Problem: "Cannot access http://localhost:5000"
**Solution:** 
- Make sure the black/terminal window is OPEN
- Check if you see the "Access at" message
- Restart the program

### Problem: Browser doesn't open automatically
**Solution:** 
- Check your internet connection
- Check if login information is correct
- Try manually opening: http://localhost:5000

### Problem: "Permission denied" (Mac)
**Solution:** Add "sudo" before the command:
```
sudo pip3 install -r requirements.txt
```

### Problem: Program closes unexpectedly
**Solution:** 
- Make sure your computer doesn't go to sleep
- Windows: Settings → System → Power & sleep → Never
- Mac: System Settings → Battery → Display off: Never

### Problem: Can't find "requirements.txt"
**Solution:** Create it! Open Notepad/TextEdit, paste:
```
Flask==2.3.2
Flask-CORS==4.0.0
playwright==1.35.0
```
Save as "requirements.txt" in the exam-automation folder.

---

## 💡 IMPORTANT TIPS

```
✅ Keep the black/terminal window OPEN the entire time
✅ Restart the program every time you restart your computer
✅ Your JSON file must end with .json
✅ Wait for "Upload Successful" before clicking Start
✅ Don't close the browser during automation
✅ You can see what's happening in the logs
✅ Only ONE person can use it at a time
```

---

## 🔄 HOW TO RESTART (If Something Goes Wrong)

```
1. Close all windows (Ctrl+C in black window)
2. Re-open command/terminal
3. Run: python -m app (Windows) or python3 -m app (Mac)
4. Open browser to: http://localhost:5000
5. Continue using
```

---

## 💻 FOR IT DEPARTMENT

### Windows Setup:
```
1. Install Python 3.8+ from python.org
2. Check "Add Python to PATH" during installation
3. Give users the "exam-automation" folder
4. Users follow the steps above
```

### Mac Setup:
```
1. Install Python 3.8+ from python.org
2. Give users the "exam-automation" folder
3. Users follow the steps above
```

---

## 📞 NEED HELP?

```
If something goes wrong:
1. Take a screenshot of the black/terminal window
2. Take a screenshot of the webpage
3. Send them to IT support
4. Include what you were trying to do
```

---

## 🎯 SUMMARY (One Page)

```
┌────────────────────────────────────────────────────────────┐
│                    QUICK START                             │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  FIRST TIME ONLY:                                          │
│  Windows: pip install -r requirements.txt                  │
│  Mac:     pip3 install -r requirements.txt                 │
│  Both:    playwright install chromium                     │
│                                                            │
│  EVERY TIME:                                               │
│  Windows: python -m app                                    │
│  Mac:     python3 -m app                                   │
│  Browser: http://localhost:5000                           │
│                                                            │
│  TO STOP:                                                  │
│  Press Ctrl + C                                            │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 📁 FOLDER STRUCTURE

```
exam-automation/
├── app.py              ← Main program
├── test.py             ← Automation script
├── requirements.txt    ← Dependencies list
├── templates/
│   └── index.html      ← Web interface
└── uploads/            ← Uploaded files saved here
```

---

## 🎉 THAT'S IT!

Once everything is set up, you just need to:
1. Open folder
2. Run `python -m app` (Windows) or `python3 -m app` (Mac)
3. Open browser to `http://localhost:5000`
4. Upload JSON, select filters, click Start
5. Watch it work!

---

**Enjoy using the Exam Answer Auto-Filler!** 🚀

---
