import { useEffect, useState } from 'react';
import {
  View,
  Text,
  FlatList,
  TouchableOpacity,
  StyleSheet,
  RefreshControl,
  ActivityIndicator,
} from 'react-native';
import { SafeAreaView } from 'react-native-safe-area-context';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import Toast from 'react-native-toast-message';

export default function StaffListScreen({ navigation }) {
  const [staff, setStaff] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);

  useEffect(() => {
    loadStaff();
    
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
    // Update the staff list in real-time
    setStaff(prevStaff => 
      prevStaff.map(member => {
        if (member.id === data.staff_id) {
          // Recalculate status indicator based on new availability
          let status_indicator = 'green';
          let can_assign = true;
          
          if (!data.is_available) {
            status_indicator = 'red';
            can_assign = false;
          } else if (member.current_assignments >= 5) {
            status_indicator = 'red';
            can_assign = false;
          } else if (member.current_assignments >= 3) {
            status_indicator = 'orange';
            can_assign = true;
          }
          
          return {
            ...member,
            is_available: data.is_available,
            status_indicator,
            can_assign
          };
        }
        return member;
      })
    );
    
    // Show toast notification
    Toast.show({
      type: 'info',
      text1: `${data.staff_name} is now ${data.is_available ? 'Active' : 'Inactive'}`,
      position: 'top',
      visibilityTime: 2000,
    });
  };

  const loadStaff = async () => {
    try {
      const data = await apiService.getStaffList();
      setStaff(data.staff || []);
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to load staff',
      });
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  const onRefresh = () => {
    setRefreshing(true);
    loadStaff();
  };

  const getRoleColor = (role) => {
    if (!role) return '#94a3b8';
    if (role.includes('supervisor')) return '#2563eb';
    if (role.includes('housekeeping')) return '#10b981';
    if (role.includes('maintenance')) return '#f59e0b';
    return '#8b5cf6';
  };

  const getRoleIcon = (role) => {
    if (!role) return 'person-outline';
    if (role.includes('supervisor')) return 'shield-checkmark-outline';
    if (role.includes('housekeeping')) return 'home-outline';
    if (role.includes('maintenance')) return 'construct-outline';
    return 'person-outline';
  };

  const getStatusColor = (indicator) => {
    switch (indicator) {
      case 'green': return '#10b981';
      case 'orange': return '#f59e0b';
      case 'red': return '#ef4444';
      default: return '#94a3b8';
    }
  };

  const getStatusText = (item) => {
    if (!item.is_available) return 'Inactive';
    if (item.current_assignments >= 5) return 'Overloaded';
    if (item.current_assignments >= 3) return 'Busy';
    return 'Available';
  };

  const handleAssign = (item) => {
    if (!item.can_assign) {
      Toast.show({
        type: 'error',
        text1: 'Cannot Assign',
        text2: item.is_available ? 'Staff member is overloaded' : 'Staff member is inactive',
      });
      return;
    }
    navigation.navigate('AssignTask', { staffId: item.id, staffName: item.name });
  };

  const renderStaff = ({ item }) => (
    <TouchableOpacity
      style={styles.staffCard}
      onPress={() => handleAssign(item)}
    >
      <View style={styles.staffHeader}>
        <View style={[styles.avatarContainer, { backgroundColor: `${getRoleColor(item.role)}20` }]}>
          <Ionicons name={getRoleIcon(item.role)} size={24} color={getRoleColor(item.role)} />
          <View style={[styles.statusDot, { backgroundColor: getStatusColor(item.status_indicator) }]} />
        </View>
        <View style={styles.staffInfo}>
          <View style={styles.nameRow}>
            <Text style={styles.staffName}>{item.name || 'Unknown'}</Text>
            <View style={[styles.statusChip, { backgroundColor: `${getStatusColor(item.status_indicator)}20` }]}>
              <Text style={[styles.statusChipText, { color: getStatusColor(item.status_indicator) }]}>
                {getStatusText(item)}
              </Text>
            </View>
          </View>
          <Text style={styles.staffRole}>{item.role?.replace(/_/g, ' ') || 'Staff'}</Text>
        </View>
        <View style={styles.staffStats}>
          <View style={[styles.statBadge, item.current_assignments >= 3 && { backgroundColor: '#fef3c7' }]}>
            <Ionicons name="clipboard-outline" size={16} color={item.current_assignments >= 3 ? '#f59e0b' : '#64748b'} />
            <Text style={[styles.statText, item.current_assignments >= 3 && { color: '#f59e0b', fontWeight: 'bold' }]}>
              {item.current_assignments || 0}
            </Text>
          </View>
        </View>
      </View>
      <View style={styles.staffFooter}>
        <View style={styles.contactInfo}>
          <Ionicons name="mail-outline" size={14} color="#64748b" />
          <Text style={styles.contactText}>{item.email || 'N/A'}</Text>
        </View>
        {item.phone && (
          <View style={styles.contactInfo}>
            <Ionicons name="call-outline" size={14} color="#64748b" />
            <Text style={styles.contactText}>{item.phone}</Text>
          </View>
        )}
      </View>
    </TouchableOpacity>
  );

  if (loading) {
    return (
      <SafeAreaView style={styles.container}>
        <View style={styles.centerContainer}>
          <ActivityIndicator size="large" color="#8b5cf6" />
        </View>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>Staff Members</Text>
        <Text style={styles.headerSubtitle}>{staff.length} total staff</Text>
      </View>

      <FlatList
        data={staff}
        renderItem={renderStaff}
        keyExtractor={(item) => item.id?.toString() || Math.random().toString()}
        contentContainerStyle={styles.listContainer}
        refreshControl={
          <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
        }
        ListEmptyComponent={
          <View style={styles.emptyContainer}>
            <Ionicons name="people-outline" size={64} color="#cbd5e1" />
            <Text style={styles.emptyText}>No staff members found</Text>
          </View>
        }
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  centerContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  header: {
    padding: 20,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  headerTitle: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  headerSubtitle: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 4,
  },
  listContainer: {
    padding: 16,
  },
  staffCard: {
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  staffHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  avatarContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  staffInfo: {
    flex: 1,
  },
  staffName: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  staffRole: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 2,
    textTransform: 'capitalize',
  },
  staffStats: {
    alignItems: 'flex-end',
  },
  statBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#f1f5f9',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 12,
    gap: 4,
  },
  statText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#64748b',
  },
  staffFooter: {
    flexDirection: 'row',
    gap: 16,
  },
  contactInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  contactText: {
    fontSize: 12,
    color: '#64748b',
  },
  emptyContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 60,
  },
  emptyText: {
    fontSize: 16,
    color: '#94a3b8',
    marginTop: 16,
  },
  statusDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
    position: 'absolute',
    bottom: 0,
    right: 0,
    borderWidth: 2,
    borderColor: 'white',
  },
  nameRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  statusChip: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 10,
  },
  statusChipText: {
    fontSize: 11,
    fontWeight: '600',
  },
});
