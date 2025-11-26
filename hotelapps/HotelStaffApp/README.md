# Hotel Staff App

A React Native mobile application for hotel staff members to manage tasks and guest requests in real-time.

## Features

### 🔐 Authentication
- Staff-only login (Housekeeping, Maintenance, Front Office, Manager, Supervisor)
- Secure token-based authentication
- Role-based access control

### 📋 Task Management
- View all assigned tasks
- Filter tasks by status (Pending, In Progress, Completed)
- Start and complete tasks
- Add completion notes
- Real-time task updates

### 🔔 Guest Request Management
- View all guest requests in real-time
- Filter by status
- Acknowledge requests
- Update request status
- Complete requests with notes
- Priority indicators (Low, Normal, High, Urgent)

### 📱 Real-time Notifications
- Push notifications for new tasks
- Push notifications for new guest requests
- Socket.IO integration for live updates
- Badge counters for unread items

### 👤 Profile Management
- View staff profile
- Account information
- Settings
- Logout functionality

## Tech Stack

- **React Native** - Mobile framework
- **Expo** - Development platform
- **Redux Toolkit** - State management
- **React Navigation** - Navigation
- **Socket.IO Client** - Real-time communication
- **Expo Notifications** - Push notifications
- **Expo Secure Store** - Secure token storage

## Installation

1. Install dependencies:
```bash
npm install
```

2. Start the development server:
```bash
npm start
```

3. Run on device:
```bash
# Android
npm run android

# iOS
npm run ios
```

## Configuration

Update the API base URL in `src/services/api.js`:
```javascript
const API_BASE_URL = 'http://YOUR_SERVER_IP:5000/api/v1';
```

Update the Socket URL in `src/services/notificationService.js`:
```javascript
const SOCKET_URL = 'http://YOUR_SERVER_IP:5000';
```

## App Structure

```
src/
├── screens/          # Screen components
│   ├── LoginScreen.js
│   ├── HomeScreen.js
│   ├── TasksScreen.js
│   ├── TaskDetailScreen.js
│   ├── RequestsScreen.js
│   ├── RequestDetailScreen.js
│   └── ProfileScreen.js
├── services/         # API and notification services
│   ├── api.js
│   └── notificationService.js
├── store/            # Redux store
│   └── store.js
└── utils/            # Utility functions
    ├── config.js
    └── helpers.js
```

## Staff Roles

- **Housekeeping** - Room cleaning and maintenance
- **Maintenance** - Technical repairs and fixes
- **Front Office** - Guest services and check-in/out
- **Supervisor** - Team management and oversight
- **Manager** - Full access to all features

## Notification Types

1. **New Task Assigned** - When a supervisor assigns a new task
2. **New Guest Request** - When a guest submits a service request
3. **Task Updated** - When task status changes
4. **Request Updated** - When request status changes

## Color Scheme

Same as Guest App for consistency:
- Primary Blue: `#2563eb`
- Success Green: `#10b981`
- Warning Orange: `#f59e0b`
- Error Red: `#ef4444`
- Purple: `#8b5cf6`
- Gray Shades: `#f8fafc`, `#e2e8f0`, `#64748b`, `#1e293b`

## License

Proprietary - Hotel Operations Management System
