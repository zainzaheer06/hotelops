import React, { useEffect } from 'react';
import {
  View,
  Text,
  FlatList,
  TouchableOpacity,
  StyleSheet,
  RefreshControl,
  SafeAreaView,
  I18nManager,
} from 'react-native';
import { useSelector, useDispatch } from 'react-redux';
import { useTranslation } from 'react-i18next';
import { Ionicons } from '@expo/vector-icons';
import { apiService } from '../services/api';
import { setUserRequests, setLoading } from '../store/store';

export default function RequestsScreen() {
  const { userRequests, loading } = useSelector((state) => state.requests);
  const dispatch = useDispatch();
  const { t } = useTranslation();

  useEffect(() => {
    loadRequests();
  }, []);

  const loadRequests = async () => {
    dispatch(setLoading(true));
    try {
      const data = await apiService.getRequests();
      dispatch(setUserRequests(data.requests || []));
    } catch (error) {
      console.error('Error loading requests:', error);
    } finally {
      dispatch(setLoading(false));
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'pending': return '#f59e0b';
      case 'acknowledged': return '#3b82f6';
      case 'in_progress': return '#8b5cf6';
      case 'completed': return '#10b981';
      case 'cancelled': return '#ef4444';
      default: return '#64748b';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'pending': return 'time';
      case 'acknowledged': return 'checkmark-circle';
      case 'in_progress': return 'sync';
      case 'completed': return 'checkmark-done-circle';
      case 'cancelled': return 'close-circle';
      default: return 'help-circle';
    }
  };

  const renderRequest = ({ item }) => (
    <View style={[styles.requestCard, I18nManager.isRTL && styles.requestCardRTL]}>
      <View style={[styles.requestHeader, I18nManager.isRTL && styles.requestHeaderRTL]}>
        <Text style={[styles.requestTitle, I18nManager.isRTL && styles.textRTL]}>{item.title}</Text>
        <View style={[styles.statusBadge, { backgroundColor: getStatusColor(item.status) }]}>
          <Ionicons 
            name={getStatusIcon(item.status)} 
            size={12} 
            color="white" 
            style={styles.statusIcon}
          />
          <Text style={styles.statusText}>
            {t(`requests.status.${item.status}`).toUpperCase()}
          </Text>
        </View>
      </View>

      <Text style={[styles.requestType, I18nManager.isRTL && styles.textRTL]}>
        {item.type.replace('_', ' ').replace(/\b\w/g, l => l.toUpperCase())}
      </Text>

      <Text style={[styles.requestDescription, I18nManager.isRTL && styles.textRTL]} numberOfLines={2}>
        {item.description}
      </Text>

      <View style={[styles.requestFooter, I18nManager.isRTL && styles.requestFooterRTL]}>
        <Text style={[styles.requestDate, I18nManager.isRTL && styles.textRTL]}>
          {new Date(item.created_at).toLocaleDateString(undefined, {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit',
          })}
        </Text>
        
        <Text style={[styles.requestNumber, I18nManager.isRTL && styles.textRTL]}>#{item.request_number}</Text>
      </View>

      {item.status === 'completed' && !item.guest_rating && (
        <TouchableOpacity
          style={styles.rateButton}
          onPress={() => handleRateService(item)}
        >
          <Ionicons name="star" size={16} color="#f59e0b" />
          <Text style={styles.rateButtonText}>{t('requestDetail.rating')}</Text>
        </TouchableOpacity>
      )}
    </View>
  );

  const handleRateService = (request) => {
    // Simple rating implementation
    alert('Rating feature - coming soon!');
  };

  const renderEmptyState = () => (
    <View style={styles.emptyState}>
      <Ionicons name="clipboard" size={64} color="#94a3b8" />
      <Text style={[styles.emptyTitle, I18nManager.isRTL && styles.textRTL]}>
        {t('requests.noRequests')}
      </Text>
      <Text style={[styles.emptyText, I18nManager.isRTL && styles.textRTL]}>
        {t('requests.noRequestsDesc')}
      </Text>
    </View>
  );

  return (
    <SafeAreaView style={styles.container}>
      <FlatList
        data={userRequests}
        keyExtractor={(item) => item.id.toString()}
        renderItem={renderRequest}
        contentContainerStyle={userRequests.length === 0 ? styles.emptyContainer : styles.list}
        refreshControl={
          <RefreshControl refreshing={loading} onRefresh={loadRequests} />
        }
        ListEmptyComponent={renderEmptyState}
      />
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  list: {
    padding: 20,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  requestCard: {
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
  requestCardRTL: {
    alignItems: 'flex-end',
  },
  requestHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 8,
  },
  requestHeaderRTL: {
    flexDirection: 'row-reverse',
  },
  requestTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#1e293b',
    flex: 1,
    marginRight: 10,
  },
  statusBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
  },
  statusIcon: {
    marginRight: 4,
  },
  statusText: {
    color: 'white',
    fontSize: 10,
    fontWeight: 'bold',
  },
  requestType: {
    fontSize: 14,
    color: '#2563eb',
    marginBottom: 8,
    fontWeight: '600',
  },
  requestDescription: {
    fontSize: 14,
    color: '#64748b',
    lineHeight: 20,
    marginBottom: 12,
  },
  requestFooter: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  requestFooterRTL: {
    flexDirection: 'row-reverse',
  },
  textRTL: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
  requestDate: {
    fontSize: 12,
    color: '#94a3b8',
  },
  requestNumber: {
    fontSize: 12,
    color: '#94a3b8',
    fontWeight: '600',
  },
  rateButton: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fef3c7',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 6,
    marginTop: 10,
    alignSelf: 'flex-start',
  },
  rateButtonText: {
    color: '#d97706',
    fontSize: 12,
    fontWeight: '600',
    marginLeft: 4,
  },
  emptyState: {
    alignItems: 'center',
    justifyContent: 'center',
    padding: 40,
  },
  emptyTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#64748b',
    marginTop: 16,
    marginBottom: 8,
  },
  emptyText: {
    fontSize: 16,
    color: '#94a3b8',
    textAlign: 'center',
    lineHeight: 24,
  },
});