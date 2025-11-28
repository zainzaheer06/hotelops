# 🚀 Quick Start Guide - Hotel Staff App

## Get Started in 5 Minutes

---

## Prerequisites

✅ Python 3.8+ installed
✅ Node.js 14+ installed
✅ Expo Go app on your phone
✅ Backend server running
✅ Database set up

---

## Step 1: Start the Backend (30 seconds)

```bash
# Navigate to project root
cd hotelops

# Start Flask server
python run.py

# ✅ Server should be running on http://localhost:5000
```

**Expected Output:**
```
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
```

---

## Step 2: Start the Staff App (30 seconds)

```bash
# Navigate to staff app
cd hotelapps/HotelStaffApp

# Start Expo
npm start

# ✅ QR code should appear in terminal
```

**Expected Output:**
```
› Metro waiting on exp://192.168.x.x:8081
› Scan the QR code above with Expo Go (Android) or the Camera app (iOS)
```

---

## Step 3: Open App on Phone (30 seconds)

### Android
1. Open **Expo Go** app
2. Tap **Scan QR Code**
3. Scan the QR code from terminal
4. Wait for app to load

### iOS
1. Open **Camera** app
2. Point at QR code
3. Tap notification to open in Expo Go
4. Wait for app to load

---

## Step 4: Test Manager Role (1 minute)

### Login as Manager
```
Email: manager@hotel.com
Password: manager123
```

### What You'll See
✅ Manager Dashboard with purple theme
✅ Hotel-wide metrics (occupancy, staff, tasks)
✅ Management menu items:
   - Hotel Overview
   - All Tasks
   - Staff Management
   - Analytics & Reports
   - Guest Requests

### Try These Actions
1. ✅ View occupancy rate
2. ✅ Check active tasks count
3. ✅ Tap "All Tasks" to see all departments
4. ✅ Tap "Staff Management" to see all staff

---

## Step 5: Test Supervisor Role (1 minute)

### Logout and Login as Supervisor
```
Email: hk.supervisor@hotel.com
Password: supervisor123
```

### What You'll See
✅ Supervisor Dashboard with blue theme
✅ Team-specific metrics
✅ Quick action menu:
   - Team Tasks
   - Assign Tasks
   - Staff Performance
   - Pending Requests

### Try These Actions
1. ✅ View team member count
2. ✅ Check active tasks
3. ✅ Tap "Assign Tasks" to see assignment interface
4. ✅ Tap "Team Tasks" to see department tasks

---

## Step 6: Test Staff Role (1 minute)

### Logout and Login as Staff
```
Email: hk.staff@hotel.com
Password: staff123
```

### What You'll See
✅ Staff Dashboard with green theme
✅ Personal task metrics
✅ Simple menu:
   - My Tasks
   - My Profile

### Try These Actions
1. ✅ View pending tasks count
2. ✅ Tap "My Tasks" to see assigned tasks
3. ✅ Select a task to view details
4. ✅ Try updating task status

---

## 🎉 Success! You're All Set

If you completed all 6 steps, your role-based system is working perfectly!

---

## Common Issues & Quick Fixes

### Issue: "Cannot connect to server"
**Fix:**
```bash
# Check if backend is running
python run.py

# Check IP address matches in api.js
# File: hotelapps/HotelStaffApp/src/services/api.js
# Line: const API_BASE_URL = 'http://YOUR_IP:5000/api/v1';
```

### Issue: "Login failed"
**Fix:**
```bash
# Recreate test users
python create_role_users.py

# Try login again with correct credentials
```

### Issue: "App won't load"
**Fix:**
```bash
# Clear Expo cache
cd hotelapps/HotelStaffApp
npm start -- --clear

# Reload app on phone
```

### Issue: "No tasks showing"
**Fix:**
```bash
# Create test data
python create_guest_users.py

# Or create tasks manually through web dashboard
```

---

## Test All Features (5 minutes)

### Manager Features Test
```
✅ Login as manager
✅ View dashboard metrics
✅ Navigate to "All Tasks"
✅ Navigate to "Staff Management"
✅ Navigate to "Analytics"
✅ Check real-time updates
✅ Logout
```

### Supervisor Features Test
```
✅ Login as supervisor
✅ View team dashboard
✅ Navigate to "Team Tasks"
✅ Navigate to "Assign Tasks"
✅ Try selecting rooms
✅ Try selecting staff
✅ Logout
```

### Staff Features Test
```
✅ Login as staff
✅ View personal dashboard
✅ Navigate to "My Tasks"
✅ Select a task
✅ Try "Start Task"
✅ Try "Update Status"
✅ Try "Complete Task"
```

---

## Next Steps

### For Development
1. **Customize UI:** Modify colors, fonts, layouts
2. **Add Features:** Implement additional functionality
3. **Test Thoroughly:** Test all user flows
4. **Optimize Performance:** Improve load times

### For Production
1. **Configure Environment:** Set production API URL
2. **Build App:** Create production builds
3. **Deploy Backend:** Deploy to production server
4. **Submit to Stores:** Publish to App Store/Play Store

---

## Useful Commands

### Backend
```bash
# Start server
python run.py

# Create test users
python create_role_users.py

# Create guest users
python create_guest_users.py

# Database migrations
flask db upgrade
```

### Mobile App
```bash
# Start development server
npm start

# Clear cache
npm start -- --clear

# Build for Android
expo build:android

# Build for iOS
expo build:ios
```

---

## Quick Reference

### Test Credentials
| Role | Email | Password |
|------|-------|----------|
| Manager | manager@hotel.com | manager123 |
| HK Supervisor | hk.supervisor@hotel.com | supervisor123 |
| Maint Supervisor | maint.supervisor@hotel.com | supervisor123 |
| HK Staff | hk.staff@hotel.com | staff123 |
| Maint Staff | maint.staff@hotel.com | staff123 |

### Server URLs
```
Backend API: http://localhost:5000
Staff App: exp://localhost:8081
Guest App: exp://localhost:8082
Web Dashboard: http://localhost:5000/front-office/dashboard
```

### Important Files
```
Backend:
- app/api/staff.py (Staff API endpoints)
- app/api/supervisor.py (Supervisor endpoints)
- create_role_users.py (User creation script)

Mobile App:
- App.js (Navigation setup)
- src/screens/LoginScreen.js (Login & routing)
- src/screens/ManagerDashboard.js (Manager UI)
- src/screens/SupervisorDashboard.js (Supervisor UI)
- src/screens/HomeScreen.js (Staff UI)
- src/services/api.js (API service)
```

---

## Support

### Documentation
- 📖 **STAFF_APP_ROLES.md** - Complete role documentation
- 🧪 **TEST_ROLE_SYSTEM.md** - Testing guide
- 📊 **ROLE_COMPARISON.md** - Role comparison
- 📝 **IMPLEMENTATION_SUMMARY.md** - Implementation details

### Troubleshooting
1. Check backend logs: `python run.py` output
2. Check mobile logs: Expo console
3. Check database: SQLite browser
4. Check network: Verify IP addresses match

### Getting Help
- Review documentation files
- Check console logs for errors
- Verify test credentials
- Test API endpoints with curl/Postman

---

## 🎯 Success Checklist

After completing this guide, you should have:

✅ Backend server running
✅ Staff app running on phone
✅ Tested manager login and dashboard
✅ Tested supervisor login and dashboard
✅ Tested staff login and dashboard
✅ Verified role-based routing works
✅ Confirmed different UI for each role
✅ Tested basic navigation

---

## 🚀 You're Ready!

The Hotel Staff App is now running with complete role-based access control. Each user type has their own dashboard, permissions, and workflows.

**Happy Testing! 🎉**

---

## Quick Tips

💡 **Tip 1:** Use different devices/emulators to test multiple roles simultaneously

💡 **Tip 2:** Check real-time updates by having manager and staff logged in at same time

💡 **Tip 3:** Use the web dashboard for creating test data (rooms, requests, etc.)

💡 **Tip 4:** Monitor backend logs to see API calls and Socket.IO events

💡 **Tip 5:** Clear app data if you encounter login issues

---

**Total Time:** ~5 minutes to get started
**Difficulty:** Easy
**Prerequisites:** Basic command line knowledge
**Result:** Fully functional role-based hotel staff app
