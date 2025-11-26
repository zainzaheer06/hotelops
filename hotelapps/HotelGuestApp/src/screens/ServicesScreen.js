import React, { useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  FlatList,
  SafeAreaView,
} from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { setServices } from '../store/store';
import { REQUEST_TYPES } from '../utils/config';

export default function ServicesScreen({ navigation }) {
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
      // Use default services from config if API fails
      const defaultServices = Object.entries(REQUEST_TYPES).map(([type, info]) => ({
        type,
        name: info.name,
        description: `Request ${info.name.toLowerCase()} assistance`,
        icon: info.icon
      }));
      dispatch(setServices(defaultServices));
    }
  };

  const handleServiceSelect = (service) => {
    // Navigate to template screen first
    navigation.navigate('ServiceTemplate', { serviceType: service.type });
  };

  const renderService = ({ item }) => {
    const serviceInfo = REQUEST_TYPES[item.type] || { name: item.name, icon: 'help' };
    
    return (
      <TouchableOpacity
        style={styles.serviceCard}
        onPress={() => handleServiceSelect(item)}
      >
        <View style={styles.serviceHeader}>
          <View style={styles.iconContainer}>
            <Ionicons name={serviceInfo.icon} size={24} color="#2563eb" />
          </View>
          <Text style={styles.serviceName}>{serviceInfo.name}</Text>
        </View>
        <Text style={styles.serviceDescription}>{item.description}</Text>
        <View style={styles.serviceFooter}>
          <Ionicons name="chevron-forward" size={16} color="#94a3b8" />
        </View>
      </TouchableOpacity>
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>Select a Service</Text>
        <Text style={styles.subtitle}>Choose the type of assistance you need</Text>
      </View>

      <FlatList
        data={services}
        keyExtractor={(item) => item.type}
        renderItem={renderService}
        contentContainerStyle={styles.list}
      />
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
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#1e293b',
  },
  subtitle: {
    fontSize: 16,
    color: '#64748b',
    marginTop: 5,
  },
  list: {
    padding: 20,
  },
  serviceCard: {
    backgroundColor: 'white',
    borderRadius: 10,
    padding: 15,
    marginBottom: 15,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  serviceHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 10,
  },
  iconContainer: {
    width: 40,
    height: 40,
    backgroundColor: '#eff6ff',
    borderRadius: 20,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  serviceName: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e293b',
    flex: 1,
  },
  serviceDescription: {
    fontSize: 14,
    color: '#64748b',
    lineHeight: 20,
    marginBottom: 10,
  },
  serviceFooter: {
    alignItems: 'flex-end',
  },
});