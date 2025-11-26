# Hotel Staff App - Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
cd hotelapps/HotelStaffApp
npm install
```

### 2. Configure API Endpoints

Update the server IP address in two files:

**File: `src/services/api.js`**
```javascript
const API_BASE_URL = 'http://192.168.100.58:5000/api/v1';
// Change to your server IP
```

**File: `src/services/notificationService.js`**
```javascript
const SOCKET_URL = 'http://192.168.100.58:5000';
// Change to your server IP
```

### 3. Start the App

```bash
npm start
```

Then:
- Press `a` for Android
- Press `i` for iOS
- Scan QR code with Expo Go app

## Staff Login Credentials

Use your staff credentials from the backend:

**Example Staff Users:**
- Housekeeping: `housekeeper@hotel.com` / password
- Maintenance: `maintenance@hotel.com` / password
- Front Office: `frontoffice@hotel.com` / password
- Supervisor: `supervisor@hotel.com` / password

## Features Overview

### Dashboard
- View pending tasks count
- View in-progress tasks count
- View completed tasks today
- View pending guest requests
- Quick access to all features

### Tasks Management
- **View Tasks**: See all assigned tasks
- **Filter**: By status (All, Pending, In Progress, Completed)
- **Start Task**: Begin working on a task
- **Complete Task**: Mark task as done with notes
- **Real-time Updates**: Tasks update automatically

### Guest Requests
- **View Requests**: See all guest service requests
- **Filter**: By status
- **Acknowledge**: Let guest know you received their request
- **Start Working**: Begin fulfilling the request
- **Complete**: Mark request as fulfilled with notes
- **Priority Indicators**: Visual badges for urgent requests

### Notifications
- **Push Notifications**: Receive alerts for new tasks and requests
- **Badge Counters**: See unread counts on home screen
- **Real-time Updates**: Socket.IO integration for instant updates

### Profile
- View your account information
- Access settings
- Logout

## App Flow

```
Login Screen
    ↓
Home Dashboard
    ├── My Tasks → Task List → Task Detail
    ├── Guest Requests → Request List → Request Detail
    └── Profile → Settings & Logout
```

## Task Workflow

1. **Pending** → Staff sees new task
2. **Start Task** → Status changes to "In Progress"
3. **Complete Task** → Add notes and mark as completed

## Request Workflow

1. **Pending** → Guest submits request
2. **Acknowledge** → Staff acknowledges receipt
3. **In Progress** → Staff starts working
4. **Complete** → Staff completes with notes

## Troubleshooting

### Cannot Connect to Server
- Ensure your device is on the same network as the server
- Check the IP address in `api.js` and `notificationService.js`
- Verify the Flask server is running

### Notifications Not Working
- Grant notification permissions when prompted
- Check that Socket.IO connection is established
- Verify the backend is emitting events correctly

### Login Failed
- Verify staff credentials
- Ensure user role is one of: housekeeping, maintenance, front_office, manager, supervisor
- Check backend authentication endpoint

## Development

### File Structure
```
src/
├── screens/          # All screen components
├── services/         # API and notification services
├── store/            # Redux state management
├── utils/            # Helper functions and configs
└── components/       # Reusable components (future)
```

### Adding New Features

1. **New Screen**: Add to `src/screens/`
2. **New Route**: Update `App.js` navigation
3. **New API Call**: Add to `src/services/api.js`
4. **New State**: Update `src/store/store.js`

### Color Palette

```javascript
Primary: '#2563eb'    // Blue
Success: '#10b981'    // Green
Warning: '#f59e0b'    // Orange
Error: '#ef4444'      // Red
Purple: '#8b5cf6'     // Purple
Gray: '#64748b'       // Gray
```

## Backend Requirements

The staff app requires these backend endpoints:

### Authentication
- `POST /api/v1/auth/login` - Staff login

### Tasks
- `GET /api/v1/staff/tasks` - Get all tasks
- `GET /api/v1/staff/tasks/:id` - Get task details
- `POST /api/v1/staff/tasks/:id/start` - Start task
- `POST /api/v1/staff/tasks/:id/complete` - Complete task
- `POST /api/v1/staff/tasks/:id/status` - Update task status

### Requests
- `GET /api/v1/staff/requests` - Get all requests
- `GET /api/v1/staff/requests/:id` - Get request details
- `POST /api/v1/staff/requests/:id/acknowledge` - Acknowledge request
- `POST /api/v1/staff/requests/:id/status` - Update request status
- `POST /api/v1/staff/requests/:id/complete` - Complete request

### Profile
- `GET /api/v1/staff/profile` - Get staff profile
- `GET /api/v1/staff/stats` - Get staff statistics

### Socket.IO Events
- `new_task` - New task assigned
- `task_updated` - Task status changed
- `new_guest_request` - New guest request
- `request_updated` - Request status changed
- `notification` - General notification

## Production Build

### Android
```bash
expo build:android
```

### iOS
```bash
expo build:ios
```

## Support

For issues or questions, contact the development team.
