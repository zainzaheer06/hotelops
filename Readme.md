# Hotel Management System

A comprehensive hotel operations management system with web dashboard and mobile apps for staff and guests.

## 🏗️ System Architecture

### Backend (Flask/Python)
- RESTful API
- Real-time updates via Socket.IO
- SQLite database
- JWT authentication

### Web Dashboard
- Front Office Management
- Room Status Tracking
- Guest Request Management
- Staff Assignment
- Real-time notifications

### Mobile Apps
- **Staff App** (React Native/Expo) - Task management for hotel staff
- **Guest App** (React Native/Expo) - Service requests for guests

## 🚀 Quick Start

### Backend Server
```bash
python run.py
```
Server runs on: http://192.168.100.58:5000

### Staff Mobile App
```bash
cd hotelapps/HotelStaffApp
npm install
npm start
```
Port: 8081

### Guest Mobile App
```bash
cd hotelapps/HotelGuestApp
npm install
npm start
```
Port: 8082

## 🔑 Login Credentials

### Web Dashboard / Staff
- Manager: `manager@hotel.com` / `staff123`
- Front Office: `frontoffice@hotel.com` / `staff123`
- Housekeeping: `alice@hotel.com` / `staff123`
- Maintenance: `maintenance@hotel.com` / `staff123`

### Guest App
- Guest 1: `guest1@example.com` / `guest123`
- Guest 2: `guest2@example.com` / `guest123`

## 📱 Features

### Staff App
- ✅ My Tasks (assigned requests)
- ✅ Real-time notifications
- ✅ Task status updates (Start, Complete)
- ✅ Unique Staff IDs
- ✅ Profile management

### Guest App
- ✅ Service request templates
- ✅ Custom requests
- ✅ Request history
- ✅ Real-time status updates

### Web Dashboard
- ✅ Room status management
- ✅ Guest request management
- ✅ Staff assignment
- ✅ Check-in/Check-out
- ✅ Real-time updates

## 🔄 Real-time Features

All platforms connected via Socket.IO:
- Guest creates request → Staff gets notification
- Staff updates status → Guest sees update
- Front office assigns task → Staff receives task
- Room status changes → Dashboard updates instantly

## 📊 Database

SQLite database: `hotelops.db`

Main tables:
- users
- guests
- rooms
- guest_requests
- properties

## 🛠️ Tech Stack

**Backend:**
- Flask
- SQLAlchemy
- Flask-SocketIO
- Flask-JWT-Extended

**Frontend:**
- React Native
- Expo
- Redux Toolkit
- Socket.IO Client

## 📝 API Endpoints

### Authentication
- POST `/api/v1/auth/login`
- POST `/api/v1/auth/register`

### Staff
- GET `/api/v1/staff/tasks`
- GET `/api/v1/staff/tasks/:id`
- POST `/api/v1/staff/tasks/:id/start`
- POST `/api/v1/staff/tasks/:id/complete`
- GET `/api/v1/staff/stats`

### Guest
- POST `/api/v1/guest/requests`
- GET `/api/v1/guest/requests`

### Front Office
- GET `/api/v1/front-office/rooms`
- POST `/api/v1/front-office/guest-requests/:id/assign`
- GET `/api/v1/front-office/dashboard`

## 🎯 Workflow

1. **Guest** creates service request via mobile app
2. **Front Office** sees request on dashboard
3. **Front Office** assigns request to staff member
4. **Staff** receives notification and sees task in "My Tasks"
5. **Staff** starts task → Guest notified
6. **Staff** completes task → Guest notified
7. All updates happen in real-time

## 📞 Support

For issues or questions, check the logs:
- Flask server logs in terminal
- Mobile app logs in Expo console
- Browser console for web dashboard

## 🔒 Security

- JWT token authentication
- Session-based web authentication
- Secure token storage in mobile apps
- Role-based access control

## 📄 License

Proprietary - Hotel Operations Management System
