import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  RefreshControl,
  Dimensions,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { useSelector } from 'react-redux';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import Toast from 'react-native-toast-message';

const { width } = Dimensions.get('window');

export default function ManagerDashboard({ navigation }) {
  const { user } = useSelector((state) => state.auth);
  const [refreshing, setRefreshing] = useState(false);
  const [stats, setStats] = useState({
    totalRooms: 0,
    occupancyRate: 0,
    totalStaff: 0,
    activeTasks: 0,
    completedToday: 0,
    revenue: 0,
    guestSatisfaction: 0,
    pendingRequests: 0,
  });

  useEffect(() => {
    loadManagerData();
    
    // Listen for real-time availability changes
    try {
      const { NotificationService } = require('../services/notificationService');
      const socket = NotificationService.getSocket();
      
      if (socket) {
        socket.on('staff_availability_changed', handleAvailabilityChange);
        
        return () => {
          socket.off('staff_availability_changed', handleAvailabilityChange);
        };
      }
    } catch (error) {
      console.log('Socket not available:', error);
    }
  }, []);

  const handleAvailabilityChange = (data) => {
    // Reload dashboard data to reflect changes
    loadManagerData();
    
    // Show toast notification
    Toast.show({
      type: 'info',
      text1: 'Staff Status Updated',
      text2: `${data.staff_name} is now ${data.is_available ? 'Active' : 'Inactive'}`,
      position: 'top',
      visibilityTime: 2000,
    });
  };

  const loadManagerData = async () => {
    try {
      const statsData = await apiService.getManagerStats();
      setStats(statsData);
    } catch (error) {
      console.error('Error loading manager data:', error);
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to load dashboard data',
      });
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadManagerData();
    setRefreshing(false);
  };

  const menuItems = [
    {
      title: 'All Tasks',
      subtitle: `${stats.activeTasks} active across all departments`,
      icon: 'list-outline',
      color: '#8b5cf6',
      onPress: () => navigation.navigate('TeamTasks'),
    },
    {
      title: 'Staff Management',
      subtitle: `${stats.totalStaff} staff members`,
      icon: 'people-outline',
      color: '#10b981',
      onPress: () => navigation.navigate('StaffList'),
    },
    {
      title: 'Guest Requests',
      subtitle: `${stats.pendingRequests} pending`,
      icon: 'notifications-outline',
      color: '#ef4444',
      badge: stats.pendingRequests,
      onPress: () => navigation.navigate('Requests'),
    },
    {
      title: 'Room Status',
      subtitle: `${stats.totalRooms} total rooms`,
      icon: 'bed-outline',
      color: '#06b6d4',
      onPress: () => navigation.navigate('RoomStatus'),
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
            <Text style={styles.welcome}>Manager Dashboard</Text>
            <Text style={styles.userName}>
              {user?.first_name} {user?.last_name}
            </Text>
            <Text style={styles.userRole}>HOTEL MANAGER</Text>
          </View>
          <TouchableOpacity 
            onPress={() => navigation.navigate('Profile')} 
            style={styles.profileButton}
          >
            <Ionicons name="person-circle-outline" size={40} color="#8b5cf6" />
          </TouchableOpacity>
        </View>

        {/* Key Metrics */}
        <View style={styles.metricsContainer}>
          <View style={styles.metricCard}>
            <Text style={styles.metricValue}>{stats.occupancyRate}%</Text>
            <Text style={styles.metricLabel}>Occupancy</Text>
            <View style={styles.metricTrend}>
              <Ionicons name="trending-up" size={16} color="#10b981" />
              <Text style={styles.metricTrendText}>+5%</Text>
            </View>
          </View>

          <View style={styles.metricCard}>
            <Text style={styles.metricValue}>{stats.guestSatisfaction}</Text>
            <Text style={styles.metricLabel}>Guest Rating</Text>
            <View style={styles.metricTrend}>
              <Ionicons name="star" size={16} color="#f59e0b" />
              <Text style={styles.metricTrendText}>4.5/5</Text>
            </View>
          </View>
        </View>

        {/* Stats Grid */}
        <View style={styles.statsGrid}>
          <View style={styles.statItem}>
            <Ionicons name="bed-outline" size={24} color="#2563eb" />
            <Text style={styles.statItemValue}>{stats.totalRooms}</Text>
            <Text style={styles.statItemLabel}>Total Rooms</Text>
          </View>

          <View style={styles.statItem}>
            <Ionicons name="people-outline" size={24} color="#10b981" />
            <Text style={styles.statItemValue}>{stats.totalStaff}</Text>
            <Text style={styles.statItemLabel}>Staff</Text>
          </View>

          <View style={styles.statItem}>
            <Ionicons name="checkmark-done-outline" size={24} color="#8b5cf6" />
            <Text style={styles.statItemValue}>{stats.completedToday}</Text>
            <Text style={styles.statItemLabel}>Completed</Text>
          </View>

          <View style={styles.statItem}>
            <Ionicons name="time-outline" size={24} color="#f59e0b" />
            <Text style={styles.statItemValue}>{stats.activeTasks}</Text>
            <Text style={styles.statItemLabel}>Active</Text>
          </View>
        </View>

        {/* Quick Actions */}
        <View style={styles.quickActions}>
          <Text style={styles.sectionTitle}>Quick Actions</Text>
          <View style={styles.actionGrid}>
            <TouchableOpacity 
              style={[styles.actionCard, { backgroundColor: '#eff6ff' }]}
              onPress={() => navigation.navigate('TeamTasks')}
            >
              <Ionicons name="clipboard-outline" size={32} color="#2563eb" />
              <Text style={styles.actionText}>View Tasks</Text>
            </TouchableOpacity>
            
            <TouchableOpacity 
              style={[styles.actionCard, { backgroundColor: '#f0fdf4' }]}
              onPress={() => navigation.navigate('AssignTask')}
            >
              <Ionicons name="add-circle-outline" size={32} color="#10b981" />
              <Text style={styles.actionText}>Assign Task</Text>
            </TouchableOpacity>
            
            <TouchableOpacity 
              style={[styles.actionCard, { backgroundColor: '#fef3c7' }]}
              onPress={() => navigation.navigate('Requests')}
            >
              <Ionicons name="notifications-outline" size={32} color="#f59e0b" />
              <Text style={styles.actionText}>Requests</Text>
            </TouchableOpacity>
            
            <TouchableOpacity 
              style={[styles.actionCard, { backgroundColor: '#fce7f3' }]}
              onPress={() => navigation.navigate('RoomStatus')}
            >
              <Ionicons name="bed-outline" size={32} color="#ec4899" />
              <Text style={styles.actionText}>Room Status</Text>
            </TouchableOpacity>
          </View>
        </View>

        {/* Department Overview */}
        <View style={styles.departmentSection}>
          <Text style={styles.sectionTitle}>Department Overview</Text>
          <View style={styles.departmentGrid}>
            <View style={styles.departmentCard}>
              <View style={[styles.departmentIcon, { backgroundColor: '#dbeafe' }]}>
                <Ionicons name="home-outline" size={24} color="#2563eb" />
              </View>
              <Text style={styles.departmentName}>Housekeeping</Text>
              <Text style={styles.departmentStat}>{Math.floor(stats.activeTasks * 0.6)} tasks</Text>
            </View>
            
            <View style={styles.departmentCard}>
              <View style={[styles.departmentIcon, { backgroundColor: '#fef3c7' }]}>
                <Ionicons name="construct-outline" size={24} color="#f59e0b" />
              </View>
              <Text style={styles.departmentName}>Maintenance</Text>
              <Text style={styles.departmentStat}>{Math.floor(stats.activeTasks * 0.4)} tasks</Text>
            </View>
            
            <View style={styles.departmentCard}>
              <View style={[styles.departmentIcon, { backgroundColor: '#d1fae5' }]}>
                <Ionicons name="people-outline" size={24} color="#10b981" />
              </View>
              <Text style={styles.departmentName}>Front Office</Text>
              <Text style={styles.departmentStat}>{stats.pendingRequests} requests</Text>
            </View>
          </View>
        </View>

        {/* Menu Items */}
        <View style={styles.menu}>
          <Text style={styles.sectionTitle}>Management Tools</Text>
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

        {/* Performance Indicators */}
        <View style={styles.performanceSection}>
          <Text style={styles.sectionTitle}>Today's Performance</Text>
          <View style={styles.performanceCard}>
            <View style={styles.performanceRow}>
              <View style={styles.performanceItem}>
                <Ionicons name="checkmark-circle" size={20} color="#10b981" />
                <Text style={styles.performanceLabel}>Completed</Text>
                <Text style={styles.performanceValue}>{stats.completedToday}</Text>
              </View>
              <View style={styles.performanceDivider} />
              <View style={styles.performanceItem}>
                <Ionicons name="time" size={20} color="#f59e0b" />
                <Text style={styles.performanceLabel}>In Progress</Text>
                <Text style={styles.performanceValue}>{stats.activeTasks}</Text>
              </View>
              <View style={styles.performanceDivider} />
              <View style={styles.performanceItem}>
                <Ionicons name="alert-circle" size={20} color="#ef4444" />
                <Text style={styles.performanceLabel}>Pending</Text>
                <Text style={styles.performanceValue}>{stats.pendingRequests}</Text>
              </View>
            </View>
          </View>
        </View>

        {/* Bottom Spacing */}
        <View style={{ height: 30 }} />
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
    color: '#8b5cf6',
    marginTop: 4,
    fontWeight: '600',
  },
  profileButton: {
    padding: 8,
  },
  metricsContainer: {
    flexDirection: 'row',
    padding: 20,
    gap: 12,
  },
  metricCard: {
    flex: 1,
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  metricValue: {
    fontSize: 32,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  metricLabel: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 4,
  },
  metricTrend: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: 8,
    gap: 4,
  },
  metricTrendText: {
    fontSize: 12,
    color: '#10b981',
    fontWeight: '600',
  },
  statsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    padding: 20,
    gap: 12,
  },
  statItem: {
    width: '48%',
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
  statItemValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1e293b',
    marginTop: 8,
  },
  statItemLabel: {
    fontSize: 12,
    color: '#64748b',
    marginTop: 4,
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
  quickActions: {
    padding: 20,
  },
  actionGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  actionCard: {
    width: (width - 56) / 2,
    padding: 20,
    borderRadius: 12,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  actionText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#1e293b',
    marginTop: 8,
  },
  departmentSection: {
    padding: 20,
    paddingTop: 0,
  },
  departmentGrid: {
    flexDirection: 'row',
    gap: 12,
  },
  departmentCard: {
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
  departmentIcon: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 8,
  },
  departmentName: {
    fontSize: 12,
    color: '#64748b',
    marginBottom: 4,
    textAlign: 'center',
  },
  departmentStat: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  performanceSection: {
    padding: 20,
    paddingTop: 0,
  },
  performanceCard: {
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  performanceRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    alignItems: 'center',
  },
  performanceItem: {
    flex: 1,
    alignItems: 'center',
  },
  performanceDivider: {
    width: 1,
    height: 40,
    backgroundColor: '#e2e8f0',
  },
  performanceLabel: {
    fontSize: 12,
    color: '#64748b',
    marginTop: 4,
  },
  performanceValue: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1e293b',
    marginTop: 4,
  },
});
