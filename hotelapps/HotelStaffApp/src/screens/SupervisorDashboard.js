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
import { useSelector } from 'react-redux';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';

export default function SupervisorDashboard({ navigation }) {
  const { user } = useSelector((state) => state.auth);
  const [refreshing, setRefreshing] = useState(false);
  const [stats, setStats] = useState({
    totalStaff: 0,
    activeTasks: 0,
    completedToday: 0,
    pendingAssignment: 0,
    staffPerformance: []
  });

  useEffect(() => {
    loadSupervisorData();
    
    // Listen for real-time updates
    try {
      const { NotificationService } = require('../services/notificationService');
      const socket = NotificationService.getSocket();
      
      if (socket) {
        socket.on('task_updated', handleTaskUpdate);
        socket.on('request_assigned', handleRequestAssigned);
        socket.on('staff_availability_changed', handleStaffAvailabilityChange);
        
        return () => {
          socket.off('task_updated', handleTaskUpdate);
          socket.off('request_assigned', handleRequestAssigned);
          socket.off('staff_availability_changed', handleStaffAvailabilityChange);
        };
      }
    } catch (error) {
      console.log('Socket not available:', error);
    }
  }, []);

  const handleTaskUpdate = () => {
    loadSupervisorData();
  };

  const handleRequestAssigned = () => {
    loadSupervisorData();
  };

  const handleStaffAvailabilityChange = () => {
    loadSupervisorData();
  };

  const loadSupervisorData = async () => {
    try {
      // Load supervisor-specific data
      const statsData = await apiService.getSupervisorStats();
      setStats(statsData);
    } catch (error) {
      console.error('Error loading supervisor data:', error);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadSupervisorData();
    setRefreshing(false);
  };

  const menuItems = [
    {
      title: 'All Requests',
      subtitle: `${stats.pendingAssignment} pending assignment`,
      icon: 'notifications-outline',
      color: '#ef4444',
      badge: stats.pendingAssignment,
      onPress: () => navigation.navigate('Requests'),
    },
    {
      title: 'Team Tasks',
      subtitle: `${stats.activeTasks} active tasks`,
      icon: 'list-outline',
      color: '#2563eb',
      onPress: () => navigation.navigate('Tasks'),
    },
    {
      title: 'Staff List',
      subtitle: `${stats.totalStaff} team members`,
      icon: 'people-outline',
      color: '#10b981',
      onPress: () => navigation.navigate('StaffList'),
    },
    {
      title: 'Room Status',
      subtitle: 'View all rooms',
      icon: 'bed-outline',
      color: '#8b5cf6',
      onPress: () => navigation.navigate('RoomStatus'),
    },
    {
      title: 'Assign Tasks',
      subtitle: 'Assign work to staff',
      icon: 'add-circle-outline',
      color: '#06b6d4',
      onPress: () => navigation.navigate('AssignTask'),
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
          <View>
            <Text style={styles.welcome}>Supervisor Dashboard</Text>
            <Text style={styles.userName}>
              {user?.first_name} {user?.last_name}
            </Text>
            <Text style={styles.userRole}>
              {user?.role?.replace('_', ' ').toUpperCase()}
            </Text>
          </View>
          <TouchableOpacity 
            onPress={() => navigation.navigate('Profile')} 
            style={styles.profileButton}
          >
            <Ionicons name="person-circle-outline" size={40} color="#2563eb" />
          </TouchableOpacity>
        </View>

        {/* Stats Cards Row 1 */}
        <View style={styles.statsContainer}>
          <View style={styles.statCard}>
            <View style={[styles.statIcon, { backgroundColor: '#dbeafe' }]}>
              <Ionicons name="people" size={24} color="#2563eb" />
            </View>
            <Text style={styles.statValue}>{stats.totalStaff}</Text>
            <Text style={styles.statLabel}>Team Members</Text>
          </View>

          <View style={styles.statCard}>
            <View style={[styles.statIcon, { backgroundColor: '#fef3c7' }]}>
              <Ionicons name="time" size={24} color="#f59e0b" />
            </View>
            <Text style={styles.statValue}>{stats.activeTasks}</Text>
            <Text style={styles.statLabel}>Active Tasks</Text>
          </View>

          <View style={styles.statCard}>
            <View style={[styles.statIcon, { backgroundColor: '#d1fae5' }]}>
              <Ionicons name="checkmark-done" size={24} color="#10b981" />
            </View>
            <Text style={styles.statValue}>{stats.completedToday}</Text>
            <Text style={styles.statLabel}>Completed</Text>
          </View>
        </View>

        {/* Pending Assignment Alert */}
        {stats.pendingAssignment > 0 && (
          <View style={styles.alertContainer}>
            <View style={styles.alertCard}>
              <View style={styles.alertIcon}>
                <Ionicons name="alert-circle" size={32} color="#ef4444" />
              </View>
              <View style={styles.alertContent}>
                <Text style={styles.alertTitle}>
                  {stats.pendingAssignment} Request{stats.pendingAssignment > 1 ? 's' : ''} Need Assignment
                </Text>
                <Text style={styles.alertSubtitle}>
                  Tap to assign tasks to your team
                </Text>
              </View>
              <TouchableOpacity 
                style={styles.alertButton}
                onPress={() => navigation.navigate('Requests')}
              >
                <Text style={styles.alertButtonText}>Assign</Text>
                <Ionicons name="arrow-forward" size={16} color="white" />
              </TouchableOpacity>
            </View>
          </View>
        )}

        {/* Quick Actions */}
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
    color: '#10b981',
    marginTop: 4,
    fontWeight: '600',
  },
  profileButton: {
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
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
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
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 4,
  },
  statLabel: {
    fontSize: 12,
    color: '#64748b',
    textAlign: 'center',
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
  alertContainer: {
    paddingHorizontal: 20,
    paddingBottom: 12,
  },
  alertCard: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fef2f2',
    borderRadius: 12,
    padding: 16,
    borderWidth: 2,
    borderColor: '#fecaca',
    shadowColor: '#ef4444',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  alertIcon: {
    marginRight: 12,
  },
  alertContent: {
    flex: 1,
  },
  alertTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#991b1b',
    marginBottom: 4,
  },
  alertSubtitle: {
    fontSize: 14,
    color: '#dc2626',
  },
  alertButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#ef4444',
    paddingHorizontal: 16,
    paddingVertical: 8,
    borderRadius: 8,
    gap: 4,
  },
  alertButtonText: {
    color: 'white',
    fontSize: 14,
    fontWeight: '600',
  },
});
