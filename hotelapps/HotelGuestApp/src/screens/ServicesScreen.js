import React, { useEffect } from 'react';
import {
  View,
  Text,
  TouchableOpacity,
  StyleSheet,
  FlatList,
  SafeAreaView,
  I18nManager,
} from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { setServices } from '../store/store';
import { REQUEST_TYPES } from '../utils/config';

export default function ServicesScreen({ navigation }) {
  const { services } = useSelector((state) => state.requests);
  const dispatch = useDispatch();
  const { t } = useTranslation();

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

  const getServiceTranslation = (type) => {
    // Convert room_service to roomService for translation key
    const typeKey = type.toLowerCase().replace(/_([a-z])/g, (match, letter) => letter.toUpperCase());
    return {
      title: t(`services.categories.${typeKey}.title`, formatServiceType(type)),
      description: t(`services.categories.${typeKey}.description`, formatServiceType(type)),
    };
  };

  const formatServiceType = (type) => {
    // Convert "room_service" to "Room Service"
    return type
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
      .join(' ');
  };

  const getServiceColor = (type) => {
    const colors = {
      housekeeping: '#10b981',
      room_service: '#f59e0b',
      maintenance: '#ef4444',
      concierge: '#8b5cf6',
      restaurant: '#ec4899',
      spa: '#14b8a6',
      transport: '#3b82f6',
      other: '#6b7280',
    };
    return colors[type] || '#2563eb';
  };

  const renderService = ({ item, index }) => {
    const serviceInfo = REQUEST_TYPES[item.type] || { name: item.name, icon: 'help' };
    const translation = getServiceTranslation(item.type);
    const serviceColor = getServiceColor(item.type);
    
    return (
      <TouchableOpacity
        style={[
          styles.serviceCard, 
          I18nManager.isRTL && styles.serviceCardRTL,
        ]}
        onPress={() => handleServiceSelect(item)}
        activeOpacity={0.8}
      >
        <View style={[styles.colorAccent, { backgroundColor: serviceColor }]} />
        
        <View style={[styles.serviceContent, I18nManager.isRTL && styles.serviceContentRTL]}>
          <View style={[styles.iconContainer, { backgroundColor: serviceColor + '15' }]}>
            <Ionicons name={serviceInfo.icon} size={32} color={serviceColor} />
          </View>
          
          <View style={styles.serviceTextContainer}>
            <Text style={[styles.serviceName, I18nManager.isRTL && styles.textRTL]}>
              {translation.title || formatServiceType(item.type)}
            </Text>
            <Text style={[styles.serviceDescription, I18nManager.isRTL && styles.textRTL]} numberOfLines={2}>
              {translation.description || item.description}
            </Text>
          </View>

          <View style={[styles.arrowContainer, { backgroundColor: serviceColor + '10' }]}>
            <Ionicons 
              name={I18nManager.isRTL ? "chevron-back" : "chevron-forward"} 
              size={22} 
              color={serviceColor} 
            />
          </View>
        </View>
      </TouchableOpacity>
    );
  };

  return (
    <SafeAreaView style={styles.container}>
      <View style={[styles.header, I18nManager.isRTL && styles.headerRTL]}>
        <Text style={[styles.title, I18nManager.isRTL && styles.textRTL]}>
          {t('services.title')}
        </Text>
        <Text style={[styles.subtitle, I18nManager.isRTL && styles.textRTL]}>
          {t('services.subtitle')}
        </Text>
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
    backgroundColor: '#f1f5f9',
  },
  header: {
    padding: 24,
    paddingTop: 16,
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e2e8f0',
  },
  headerRTL: {
    alignItems: 'flex-end',
  },
  title: {
    fontSize: 28,
    fontWeight: '800',
    color: '#0f172a',
    letterSpacing: -0.5,
  },
  subtitle: {
    fontSize: 15,
    color: '#64748b',
    marginTop: 6,
    fontWeight: '400',
  },
  textRTL: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
  list: {
    padding: 16,
    paddingBottom: 30,
  },
  serviceCard: {
    backgroundColor: 'white',
    borderRadius: 20,
    marginBottom: 14,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 12,
    elevation: 4,
    overflow: 'hidden',
  },
  serviceCardRTL: {
    // RTL handled by colorAccent position
  },
  colorAccent: {
    position: 'absolute',
    left: I18nManager.isRTL ? undefined : 0,
    right: I18nManager.isRTL ? 0 : undefined,
    top: 0,
    bottom: 0,
    width: 5,
  },
  serviceContent: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 20,
    paddingLeft: 24,
  },
  serviceContentRTL: {
    flexDirection: 'row-reverse',
    paddingLeft: 20,
    paddingRight: 24,
  },
  iconContainer: {
    width: 64,
    height: 64,
    borderRadius: 32,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: I18nManager.isRTL ? 0 : 16,
    marginLeft: I18nManager.isRTL ? 16 : 0,
  },
  serviceTextContainer: {
    flex: 1,
    marginRight: I18nManager.isRTL ? 0 : 12,
    marginLeft: I18nManager.isRTL ? 12 : 0,
  },
  serviceName: {
    fontSize: 17,
    fontWeight: '700',
    color: '#0f172a',
    marginBottom: 5,
    letterSpacing: -0.2,
  },
  serviceDescription: {
    fontSize: 14,
    color: '#64748b',
    lineHeight: 20,
    fontWeight: '400',
  },
  arrowContainer: {
    width: 36,
    height: 36,
    borderRadius: 18,
    justifyContent: 'center',
    alignItems: 'center',
  },
});