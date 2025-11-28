import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  SafeAreaView,
  Alert,
  Switch,
} from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { logout } from '../store/store';
import { getInitials } from '../utils/helpers';
import { NotificationService } from '../services/notificationService';
import Toast from 'react-native-toast-message';

export default function ProfileScreen({ navigation }) {
  const { user } = useSelector((state) => state.auth);
  const dispatch = useDispatch();
  const [isAvailable, setIsAvailable] = useState(true);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    // Load current availability status
    loadAvailability();
    
    // Listen for availability changes from Socket.IO
    try {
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

  const toggleAvailability = async (value) => {
    setLoading(true);
    try {
      const response = await apiService.toggleAvailability();
      setIsAvailable(response.is_available);
      
      Toast.show({
        type: 'success',
        text1: response.is_available ? 'You are now Active' : 'You are now Inactive',
        text2: response.is_available ? 'You can receive task assignments' : 'You will not receive new tasks',
      });
    } catch (error) {
      Toast.show({
        type: 'error',
        text1: 'Error',
        text2: 'Failed to update availability',
      });
      // Revert the switch
      setIsAvailable(!value);
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    Alert.alert(
      'Logout',
      'Are you sure you want to logout?',
      [
        { text: 'Cancel', style: 'cancel' },
        {
          text: 'Logout',
          style: 'destructive',
          onPress: async () => {
            try {
              await apiService.logout();
              NotificationService.disconnectSocket();
              dispatch(logout());
              navigation.replace('Login');
            } catch (error) {
              console.error('Logout error:', error);
            }
          },
        },
      ]
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView>
        {/* Profile Header */}
        <View style={styles.header}>
          <View style={styles.avatarContainer}>
            <Text style={styles.avatarText}>
              {getInitials(user?.first_name, user?.last_name)}
            </Text>
          </View>
          <Text style={styles.name}>
            {user?.first_name} {user?.last_name}
          </Text>
          <Text style={styles.email}>{user?.email}</Text>
          <View style={styles.roleBadge}>
            <Text style={styles.roleText}>
              {user?.role?.replace('_', ' ').toUpperCase()}
            </Text>
          </View>
        </View>

        {/* Profile Info */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Account Information</Text>
          
          <View style={styles.infoRow}>
            <Ionicons name="mail-outline" size={20} color="#64748b" />
            <View style={styles.infoContent}>
              <Text style={styles.infoLabel}>Email</Text>
              <Text style={styles.infoValue}>{user?.email}</Text>
            </View>
          </View>

          {user?.phone && (
            <View style={styles.infoRow}>
              <Ionicons name="call-outline" size={20} color="#64748b" />
              <View style={styles.infoContent}>
                <Text style={styles.infoLabel}>Phone</Text>
                <Text style={styles.infoValue}>{user.phone}</Text>
              </View>
            </View>
          )}

          <View style={styles.infoRow}>
            <Ionicons name="briefcase-outline" size={20} color="#64748b" />
            <View style={styles.infoContent}>
              <Text style={styles.infoLabel}>Role</Text>
              <Text style={styles.infoValue}>
                {user?.role?.replace('_', ' ').toUpperCase()}
              </Text>
            </View>
          </View>

          <View style={styles.infoRow}>
            <Ionicons name="card-outline" size={20} color="#64748b" />
            <View style={styles.infoContent}>
              <Text style={styles.infoLabel}>Staff ID</Text>
              <Text style={styles.infoValue}>
                STAFF-{user?.id?.toString().padStart(4, '0')}
              </Text>
            </View>
          </View>
        </View>

        {/* Availability Toggle */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Work Status</Text>
          
          <View style={styles.availabilityCard}>
            <View style={styles.availabilityHeader}>
              <View style={[styles.statusDot, { backgroundColor: isAvailable ? '#10b981' : '#ef4444' }]} />
              <View style={styles.availabilityInfo}>
                <Text style={styles.availabilityTitle}>
                  {isAvailable ? 'Active - Ready for Tasks' : 'Inactive - Not Available'}
                </Text>
                <Text style={styles.availabilitySubtitle}>
                  {isAvailable 
                    ? 'You can receive task assignments' 
                    : 'Toggle ON to start receiving tasks'}
                </Text>
              </View>
            </View>
            <Switch
              value={isAvailable}
              onValueChange={toggleAvailability}
              disabled={loading}
              trackColor={{ false: '#cbd5e1', true: '#86efac' }}
              thumbColor={isAvailable ? '#10b981' : '#f1f5f9'}
            />
          </View>
          
          <Text style={styles.availabilityNote}>
            💡 Turn this ON at the start of your shift to receive task assignments
          </Text>
        </View>

        {/* Actions */}
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>Settings</Text>
          
          <TouchableOpacity style={styles.actionRow}>
            <Ionicons name="notifications-outline" size={20} color="#64748b" />
            <Text style={styles.actionText}>Notifications</Text>
            <Ionicons name="chevron-forward" size={20} color="#94a3b8" />
          </TouchableOpacity>

          <TouchableOpacity style={styles.actionRow}>
            <Ionicons name="language-outline" size={20} color="#64748b" />
            <Text style={styles.actionText}>Language</Text>
            <Ionicons name="chevron-forward" size={20} color="#94a3b8" />
          </TouchableOpacity>

          <TouchableOpacity style={styles.actionRow}>
            <Ionicons name="help-circle-outline" size={20} color="#64748b" />
            <Text style={styles.actionText}>Help & Support</Text>
            <Ionicons name="chevron-forward" size={20} color="#94a3b8" />
          </TouchableOpacity>
        </View>

        {/* Logout Button */}
        <View style={styles.section}>
          <TouchableOpacity style={styles.logoutButton} onPress={handleLogout}>
            <Ionicons name="log-out-outline" size={20} color="#ef4444" />
            <Text style={styles.logoutText}>Logout</Text>
          </TouchableOpacity>
        </View>

        <Text style={styles.version}>Version 1.0.0</Text>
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
    backgroundColor: 'white',
    padding: 32,
    alignItems: 'center',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  avatarContainer: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: '#2563eb',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 16,
  },
  avatarText: {
    fontSize: 32,
    fontWeight: 'bold',
    color: 'white',
  },
  name: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 4,
  },
  email: {
    fontSize: 16,
    color: '#64748b',
    marginBottom: 12,
  },
  roleBadge: {
    backgroundColor: '#eff6ff',
    paddingHorizontal: 16,
    paddingVertical: 6,
    borderRadius: 16,
  },
  roleText: {
    fontSize: 14,
    fontWeight: '600',
    color: '#2563eb',
  },
  section: {
    backgroundColor: 'white',
    marginTop: 12,
    padding: 20,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
    marginBottom: 16,
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 12,
    gap: 12,
  },
  infoContent: {
    flex: 1,
  },
  infoLabel: {
    fontSize: 12,
    color: '#94a3b8',
    marginBottom: 2,
  },
  infoValue: {
    fontSize: 16,
    color: '#1e293b',
  },
  actionRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 16,
    gap: 12,
  },
  actionText: {
    flex: 1,
    fontSize: 16,
    color: '#1e293b',
  },
  logoutButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 16,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#ef4444',
    gap: 8,
  },
  logoutText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#ef4444',
  },
  version: {
    textAlign: 'center',
    fontSize: 14,
    color: '#94a3b8',
    padding: 20,
  },
  availabilityCard: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    backgroundColor: '#f8fafc',
    padding: 16,
    borderRadius: 12,
    borderWidth: 2,
    borderColor: '#e2e8f0',
  },
  availabilityHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
    gap: 12,
  },
  statusDot: {
    width: 16,
    height: 16,
    borderRadius: 8,
  },
  availabilityInfo: {
    flex: 1,
  },
  availabilityTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 4,
  },
  availabilitySubtitle: {
    fontSize: 14,
    color: '#64748b',
  },
  availabilityNote: {
    fontSize: 14,
    color: '#64748b',
    marginTop: 12,
    fontStyle: 'italic',
  },
});
