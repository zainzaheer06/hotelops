import React, { useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  SafeAreaView,
} from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { setServices } from '../store/store';

export default function HomeScreen({ navigation }) {
  const { user } = useSelector((state) => state.auth);
  const { services } = useSelector((state) => state.requests);
  const dispatch = useDispatch();

  useEffect(() => {
    loadServices();
  }, []);

  const loadServices = async () => {
    try {
      const data = await apiService.getServices();
      dispatch(setServices(data.services));
    } catch (error) {
      console.error('Error loading services:', error);
    }
  };

 const menuItems = [
  {
    title: 'Request Service',
    subtitle: 'Room service, housekeeping, maintenance',
    icon: 'add-circle',  // Fixed
    color: '#2563eb',
    onPress: () => navigation.navigate('Services'),
  },
  {
    title: 'My Requests',
    subtitle: 'View your service requests',
    icon: 'list-outline',  // Fixed
    color: '#10b981',
    onPress: () => navigation.navigate('Requests'),
  },
  {
    title: 'Hotel Information',
    subtitle: 'Amenities, dining, contact',
    icon: 'information-circle',  // Fixed
    color: '#f59e0b',
    onPress: () => alert('Hotel information coming soon!'),
  },
  {
    title: 'Account',
    subtitle: 'Profile and settings',
    icon: 'person-outline',  // Fixed
    color: '#8b5cf6',
    onPress: () => alert('Account settings coming soon!'),
  },
];

  return (
    <SafeAreaView style={styles.container}>
      <ScrollView>
        <View style={styles.header}>
          <Text style={styles.welcome}>Welcome back!</Text>
          <Text style={styles.userName}>
            {user?.first_name} {user?.last_name}
          </Text>
          {user?.guest_profile?.room_id && (
            <Text style={styles.roomInfo}>
              Room: {user.guest_profile.room_id}
            </Text>
          )}
        </View>

        <View style={styles.menu}>
          {menuItems.map((item, index) => (
            <TouchableOpacity
              key={index}
              style={styles.menuItem}
              onPress={item.onPress}
            >
              <View style={[styles.iconContainer, { backgroundColor: item.color }]}>
                <Ionicons name={item.icon} size={24} color="white" />
              </View>
              <View style={styles.menuText}>
                <Text style={styles.menuTitle}>{item.title}</Text>
                <Text style={styles.menuSubtitle}>{item.subtitle}</Text>
              </View>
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
    padding: 20,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  welcome: {
    fontSize: 18,
    color: '#64748b',
  },
  userName: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
    marginTop: 5,
  },
  roomInfo: {
    fontSize: 16,
    color: '#2563eb',
    marginTop: 5,
  },
  menu: {
    padding: 20,
  },
  menuItem: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'white',
    padding: 15,
    borderRadius: 10,
    marginBottom: 10,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 2,
  },
  iconContainer: {
    width: 40,
    height: 40,
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 15,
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
});