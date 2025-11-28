import React, { useEffect } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createStackNavigator } from '@react-navigation/stack';
import { Provider } from 'react-redux';
import { store } from './src/store/store';
import Toast from 'react-native-toast-message';
import { NotificationService } from './src/services/notificationService';

// Import screens
import LoginScreen from './src/screens/LoginScreen';
import HomeScreen from './src/screens/HomeScreen';
import TasksScreen from './src/screens/TasksScreen';
import TaskDetailScreen from './src/screens/TaskDetailScreen';
import RequestsScreen from './src/screens/RequestsScreen';
import RequestDetailScreen from './src/screens/RequestDetailScreen';
import ProfileScreen from './src/screens/ProfileScreen';
import ManagerDashboard from './src/screens/ManagerDashboard';
import SupervisorDashboard from './src/screens/SupervisorDashboard';
import AssignTaskScreen from './src/screens/AssignTaskScreen';
import TeamTasksScreen from './src/screens/TeamTasksScreen';
import StaffListScreen from './src/screens/StaffListScreen';
import RoomStatusScreen from './src/screens/RoomStatusScreen';
import NotificationsScreen from './src/screens/NotificationsScreen';

const Stack = createStackNavigator();

export default function App() {
  useEffect(() => {
    // Initialize notification service
    NotificationService.initialize();
    
    return () => {
      NotificationService.cleanup();
    };
  }, []);

  return (
    <Provider store={store}>
      <NavigationContainer>
        <Stack.Navigator 
          initialRouteName="Login"
          screenOptions={{
            headerStyle: {
              backgroundColor: '#2563eb',
            },
            headerTintColor: '#fff',
            headerTitleStyle: {
              fontWeight: 'bold',
            },
            headerTitleAlign: 'center',
            headerBackTitleVisible: false,
            headerBackTitle: '',
          }}
        >
          <Stack.Screen 
            name="Login" 
            component={LoginScreen} 
            options={{ headerShown: false }}
          />
          <Stack.Screen 
            name="Home" 
            component={HomeScreen}
            options={{ title: 'Staff Dashboard' }}
          />
          <Stack.Screen 
            name="ManagerDashboard" 
            component={ManagerDashboard}
            options={{ title: 'Manager Dashboard', headerLeft: null }}
          />
          <Stack.Screen 
            name="SupervisorDashboard" 
            component={SupervisorDashboard}
            options={{ title: 'Supervisor Dashboard', headerLeft: null }}
          />
          <Stack.Screen 
            name="Tasks" 
            component={TasksScreen}
            options={{ title: 'My Tasks' }}
          />
          <Stack.Screen 
            name="TaskDetail" 
            component={TaskDetailScreen}
            options={{ title: 'Task Details' }}
          />
          <Stack.Screen 
            name="Requests" 
            component={RequestsScreen}
            options={{ title: 'Guest Requests' }}
          />
          <Stack.Screen 
            name="RequestDetail" 
            component={RequestDetailScreen}
            options={{ title: 'Request Details' }}
          />
          <Stack.Screen 
            name="Profile" 
            component={ProfileScreen}
            options={{ title: 'My Profile' }}
          />
          <Stack.Screen 
            name="AssignTask" 
            component={AssignTaskScreen}
            options={{ title: 'Assign Tasks' }}
          />
          <Stack.Screen 
            name="TeamTasks" 
            component={TeamTasksScreen}
            options={{ title: 'Team Tasks' }}
          />
          <Stack.Screen 
            name="StaffList" 
            component={StaffListScreen}
            options={{ title: 'Staff Management' }}
          />
          <Stack.Screen 
            name="RoomStatus" 
            component={RoomStatusScreen}
            options={{ title: 'Room Status' }}
          />
          <Stack.Screen 
            name="Notifications" 
            component={NotificationsScreen}
            options={{ title: 'Notifications' }}
          />
        </Stack.Navigator>
        <Toast />
      </NavigationContainer>
    </Provider>
  );
}
