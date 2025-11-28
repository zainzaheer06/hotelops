import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  SafeAreaView,
  RefreshControl,
} from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { setTasks, setRequests, setUnreadCount, logout, setFilter } from '../store/store';
import Toast from 'react-native-toast-message';
import { NotificationService } from '../services/notificationService';

export default function HomeScreen({ navigation }) {
  const { user } = useSelector((state) => state.auth);
  const { tasks } = useSelector((state) => state.tasks);
  const { requests, unreadCount } = useSelector((state) => state.requests);
  const { unreadCount: notificationUnreadCount } = useSelector((state) => state.notifications);
  const dispatch = useDispatch();
  const [refreshing, setRefreshing] = useState(false);
  const [isAvailable, setIsAvailable] = useState(true);
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState({
    pendingTasks: 0,
    inProgressTasks: 0,
    completedToday: 0,
    pendingRequests: 0,
  });

  useEffect(() => {
    loadDashboardData();
    loadAvailability();
    
    // Listen for socket events
    try {
      const socket = NotificationService.getSocket();
      if (socket) {
        socket.on('staff_availability_changed', handleAvailabilityChange);
        socket.on('task_updated', handleTaskUpdate);
        socket.on('request_assigned', handleTaskAssigned);
        
        return () => {
          socket.off('staff_availability_changed', handleAvailabilityChange);
          socket.off('task_updated', handleTaskUpdate);
          socket.off('request_assigned', handleTaskAssigned);
        };
      }
    } catch (error) {
      console.log('Socket not available:', error);
    }
  }, []);

  const handleTaskUpdate = (data) => {
    console.log('Task updated, refreshing stats');
    loadDashboardData();
  };

  const handleTaskAssigned = (data) => {
    console.log('Task assigned, refreshing stats');
    loadDashboardData();
  };

  const handleAvailabilityChange = (data) => {
    // Update if it's for this user
    if (data.staff_id === user?.id) {
      setIsAvailable(data.is_available);
    }
  };

  const loadAvailability = async () => {
    try {
      const profile = await apiService.getProfile();
      setIsAvailable(profile.is_available !== false);
    } catch (error) {
      console.error('Load availability error:', error);
    }
  };

  const toggleAvailability = async () => {
    setLoading(true);
    try {
      const response = await apiService.toggleAvailability();
      setIsAvailable(response.is_available);
      
      Toast.show({
        type: 'success',
        text1: response.is_available ? 'You are now Active' : 'You are now Inactive',
        text2: response.is_available ? 'You can receive task assignments' : 'You will not receive new tasks',
        position: 'top',
        visibilityTime: 3000,
      });
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to update availability',
        position: 'top',
      });
    } finally {
      setLoading(false);
    }
  };

  const loadDashboardData = async () => {
    try {
      console.log('📊 Loading dashboard data...');
      
      // Load tasks
      const tasksData = await apiService.getTasks();
      const loadedTasks = tasksData.tasks || [];
      
      console.log('📋 Tasks loaded:', loadedTasks.length);
      dispatch(setTasks(loadedTasks));
      
      // Calculate stats from tasks
      const today = new Date().toDateString();
      const pending = loadedTasks.filter(t => 
        t.status === 'pending' || t.status === 'acknowledged'
      ).length;
      const inProgress = loadedTasks.filter(t => t.status === 'in_progress').length;
      const completedToday = loadedTasks.filter(t => {
        if (t.status !== 'completed') return false;
        const taskDate = new Date(t.updated_at || t.created_at).toDateString();
        return taskDate === today;
      }).length;
      
      setStats({
        pendingTasks: pending,
        inProgressTasks: inProgress,
        completedToday: completedToday,
        pendingRequests: 0,
      });
      
      console.log('📊 Stats calculated:', { pending, inProgress, completedToday });
    } catch (error) {
      console.error('❌ Error loading dashboard:', error);
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to load tasks',
        position: 'top',
      });
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadDashboardData();
    setRefreshing(false);
  };

  const handleLogout = async () => {
    try {
      await apiService.logout();
      NotificationService.disconnectSocket();
      dispatch(logout());
      navigation.replace('Login');
    } catch (error) {
      console.error('Logout error:', error);
    }
  };

  const menuItems = [
    {
      title: 'My Tasks',
      subtitle: `${stats.pendingTasks} pending, ${stats.inProgressTasks} in progress`,
      icon: 'checkbox-outline',
      color: '#2563eb',
      badge: stats.pendingTasks,
      onPress: () => navigation.navigate('Tasks'),
    },
    {
      title: 'Notifications',
      subtitle: notificationUnreadCount > 0 ? `${notificationUnreadCount} unread notifications` : 'All caught up!',
      icon: 'notifications-outline',
      color: '#f59e0b',
      badge: notificationUnreadCount,
      onPress: () => navigation.navigate('Notifications'),
    },
    {
      title: 'My Profile',
      subtitle: 'View profile and settings',
      icon: 'person-outline',
      color: '#8b5cf6',
      onPress: () => navigation.navigate('Profile'),
    },
  ];

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
      >
        {/* Header */}
        <View style={styles.header}>
          <View style={{ flex: 1 }}>
            <Text style={styles.welcome}>Welcome back!</Text>
            <Text style={styles.userName}>
              {user?.first_name} {user?.last_name}
            </Text>
            <Text style={styles.userRole}>
              {user?.role?.replace('_', ' ').toUpperCase()} • ID: {user?.id?.toString().padStart(4, '0')}
            </Text>
          </View>
          <View style={styles.headerActions}>
            <TouchableOpacity 
              onPress={() => navigation.navigate('Notifications')} 
              style={styles.notificationButton}
            >
              <Ionicons name="notifications-outline" size={24} color="#1e293b" />
              {notificationUnreadCount > 0 && (
                <View style={styles.notificationBadge}>
                  <Text style={styles.notificationBadgeText}>
                    {notificationUnreadCount > 9 ? '9+' : notificationUnreadCount}
                  </Text>
                </View>
              )}
            </TouchableOpacity>
            <TouchableOpacity onPress={handleLogout} style={styles.logoutButton}>
              <Ionicons name="log-out-outline" size={24} color="#ef4444" />
            </TouchableOpacity>
          </View>
        </View>

        {/* Work Status Toggle - Prominent on Dashboard */}
        <View style={styles.availabilitySection}>
          <TouchableOpacity 
            style={[
              styles.availabilityCard,
              { borderColor: isAvailable ? '#10b981' : '#ef4444' }
            ]}
            onPress={toggleAvailability}
            disabled={loading}
            activeOpacity={0.7}
          >
            <View style={styles.availabilityContent}>
              <View style={[
                styles.statusDot, 
                { backgroundColor: isAvailable ? '#10b981' : '#ef4444' }
              ]} />
              <View style={styles.availabilityInfo}>
                <Text style={styles.availabilityTitle}>
                  {isAvailable ? 'Active & Ready' : 'Inactive'}
                </Text>
                <Text style={styles.availabilitySubtitle}>
                  {isAvailable 
                    ? 'You can receive new task assignments' 
                    : 'Tap to become available for tasks'}
                </Text>
              </View>
              <View style={[
                styles.toggleIndicator,
                { backgroundColor: isAvailable ? '#10b981' : '#94a3b8' }
              ]}>
                <Ionicons 
                  name={isAvailable ? 'checkmark' : 'close'} 
                  size={20} 
                  color="white" 
                />
              </View>
            </View>
          </TouchableOpacity>
        </View>

        {/* Stats Cards - Compact */}
        <View style={styles.statsContainer}>
          <TouchableOpacity 
            style={styles.statCard}
            onPress={() => {
              dispatch(setFilter('pending'));
              navigation.navigate('Tasks');
            }}
            activeOpacity={0.7}
          >
            <View style={[styles.statIcon, { backgroundColor: '#fef3c7' }]}>
              <Ionicons name="hourglass-outline" size={24} color="#f59e0b" />
            </View>
            <Text style={[styles.statValue, { color: '#f59e0b' }]}>{stats.pendingTasks}</Text>
            <Text style={styles.statLabel}>Pending</Text>
          </TouchableOpacity>

          <TouchableOpacity 
            style={styles.statCard}
            onPress={() => {
              dispatch(setFilter('in_progress'));
              navigation.navigate('Tasks');
            }}
            activeOpacity={0.7}
          >
            <View style={[styles.statIcon, { backgroundColor: '#dbeafe' }]}>
              <Ionicons name="play-circle-outline" size={24} color="#3b82f6" />
            </View>
            <Text style={[styles.statValue, { color: '#3b82f6' }]}>{stats.inProgressTasks}</Text>
            <Text style={styles.statLabel}>In Progress</Text>
          </TouchableOpacity>

          <TouchableOpacity 
            style={styles.statCard}
            onPress={() => {
              dispatch(setFilter('completed'));
              navigation.navigate('Tasks');
            }}
            activeOpacity={0.7}
          >
            <View style={[styles.statIcon, { backgroundColor: '#d1fae5' }]}>
              <Ionicons name="checkmark-circle-outline" size={24} color="#10b981" />
            </View>
            <Text style={[styles.statValue, { color: '#10b981' }]}>{stats.completedToday}</Text>
            <Text style={styles.statLabel}>Completed</Text>
          </TouchableOpacity>
        </View>

        {/* My Tasks - Direct Access for Housekeeping */}
        {user?.role === 'housekeeping_staff' ? (
          <View style={styles.menu}>
            <TouchableOpacity
              style={styles.primaryTaskButton}
              onPress={() => navigation.navigate('Tasks')}
            >
              <View style={styles.primaryTaskContent}>
                <View style={styles.primaryTaskIcon}>
                  <Ionicons name="checkbox-outline" size={32} color="#fff" />
                </View>
                <View style={styles.primaryTaskInfo}>
                  <Text style={styles.primaryTaskTitle}>My Tasks</Text>
                  <Text style={styles.primaryTaskSubtitle}>
                    {stats.pendingTasks} pending • {stats.inProgressTasks} in progress
                  </Text>
                </View>
                {stats.pendingTasks > 0 && (
                  <View style={styles.primaryTaskBadge}>
                    <Text style={styles.primaryTaskBadgeText}>{stats.pendingTasks}</Text>
                  </View>
                )}
              </View>
            </TouchableOpacity>
            
            <TouchableOpacity
              style={styles.secondaryButton}
              onPress={() => navigation.navigate('Notifications')}
            >
              <Ionicons name="notifications-outline" size={20} color="#2563eb" />
              <Text style={styles.secondaryButtonText}>Notifications</Text>
              {notificationUnreadCount > 0 && (
                <View style={styles.secondaryBadge}>
                  <Text style={styles.secondaryBadgeText}>{notificationUnreadCount}</Text>
                </View>
              )}
            </TouchableOpacity>
          </View>
        ) : (
          /* Menu Items for other roles */
          <View style={styles.menu}>
            <Text style={styles.sectionTitle}>Quick Actions</Text>
            {menuItems.map((item, index) => (
              <TouchableOpacity
                key={index}
                style={styles.menuItem}
                onPress={item.onPress}
              >
                <View style={[styles.menuIconContainer, { backgroundColor: `${item.color}20` }]}>
                  <Ionicons name={item.icon} size={24} color={item.color} />
                </View>
                <View style={styles.menuText}>
                  <Text style={styles.menuTitle}>{item.title}</Text>
                  <Text style={styles.menuSubtitle}>{item.subtitle}</Text>
                </View>
                {item.badge > 0 && (
                  <View style={styles.badge}>
                    <Text style={styles.badgeText}>{item.badge}</Text>
                  </View>
                )}
                <Ionicons name="chevron-forward" size={20} color="#94a3b8" />
              </TouchableOpacity>
            ))}
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    padding: 20,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  availabilitySection: {
    padding: 16,
    backgroundColor: '#f8fafc',
  },
  availabilityCard: {
    backgroundColor: 'white',
    borderRadius: 16,
    padding: 20,
    borderWidth: 3,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.15,
    shadowRadius: 8,
    elevation: 6,
  },
  availabilityContent: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
  },
  statusDot: {
    width: 20,
    height: 20,
    borderRadius: 10,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.3,
    shadowRadius: 4,
    elevation: 3,
  },
  availabilityInfo: {
    flex: 1,
  },
  availabilityTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 4,
  },
  availabilitySubtitle: {
    fontSize: 14,
    color: '#64748b',
  },
  toggleIndicator: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.2,
    shadowRadius: 4,
    elevation: 3,
  },
  welcome: {
    fontSize: 16,
    color: '#64748b',
  },
  userName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
    marginTop: 4,
  },
  userRole: {
    fontSize: 14,
    color: '#2563eb',
    marginTop: 4,
    fontWeight: '600',
  },
  headerActions: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  notificationButton: {
    padding: 8,
    position: 'relative',
  },
  notificationBadge: {
    position: 'absolute',
    top: 4,
    right: 4,
    backgroundColor: '#ef4444',
    borderRadius: 10,
    minWidth: 20,
    height: 20,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 4,
  },
  notificationBadgeText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  logoutButton: {
    padding: 8,
  },
  statsContainer: {
    flexDirection: 'row',
    padding: 20,
    gap: 12,
  },
  statCard: {
    flex: 1,
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  statIcon: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 8,
  },
  statValue: {
    fontSize: 28,
    fontWeight: 'bold',
    marginBottom: 4,
  },
  statLabel: {
    fontSize: 12,
    color: '#64748b',
    textAlign: 'center',
    fontWeight: '600',
  },
  menu: {
    padding: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 12,
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'white',
    padding: 16,
    borderRadius: 12,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  menuIconContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  menuText: {
    flex: 1,
  },
  menuTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  menuSubtitle: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 2,
  },
  badge: {
    backgroundColor: '#ef4444',
    borderRadius: 12,
    minWidth: 24,
    height: 24,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 8,
    marginRight: 8,
  },
  badgeText: {
    color: 'white',
    fontSize: 12,
    fontWeight: 'bold',
  },
  primaryTaskButton: {
    backgroundColor: '#2563eb',
    borderRadius: 16,
    padding: 20,
    marginBottom: 16,
    shadowColor: '#2563eb',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 6,
  },
  primaryTaskContent: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
  },
  primaryTaskIcon: {
    width: 56,
    height: 56,
    borderRadius: 28,
    backgroundColor: 'rgba(255, 255, 255, 0.2)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  primaryTaskInfo: {
    flex: 1,
  },
  primaryTaskTitle: {
    fontSize: 22,
    fontWeight: 'bold',
    color: '#fff',
    marginBottom: 4,
  },
  primaryTaskSubtitle: {
    fontSize: 14,
    color: 'rgba(255, 255, 255, 0.9)',
  },
  primaryTaskBadge: {
    backgroundColor: '#ef4444',
    borderRadius: 20,
    minWidth: 40,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 12,
  },
  primaryTaskBadgeText: {
    color: '#fff',
    fontSize: 18,
    fontWeight: 'bold',
  },
  secondaryButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#eff6ff',
    padding: 16,
    borderRadius: 12,
    gap: 12,
    borderWidth: 1,
    borderColor: '#bfdbfe',
  },
  secondaryButtonText: {
    flex: 1,
    fontSize: 16,
    fontWeight: '600',
    color: '#2563eb',
  },
  secondaryBadge: {
    backgroundColor: '#ef4444',
    borderRadius: 12,
    minWidth: 24,
    height: 24,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 8,
  },
  secondaryBadgeText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: 'bold',
  },
});
