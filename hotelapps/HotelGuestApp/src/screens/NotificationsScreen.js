import React, { useEffect } from 'react';
import {
  View,
  Text,
  FlatList,
  StyleSheet,
  SafeAreaView,
  TouchableOpacity,
  I18nManager,
} from 'react-native';
import { useTranslation } from 'react-i18next';
import { useSelector, useDispatch } from 'react-redux';
import { Ionicons } from '@expo/vector-icons';
import { markAsRead, markAllAsRead } from '../store/store';
import { socketService } from '../services/socketService';

export default function NotificationsScreen({ navigation }) {
  const { t } = useTranslation();
  const dispatch = useDispatch();
  const { notifications } = useSelector((state) => state.notifications);

  useEffect(() => {
    // Notifications are now handled in App.js and stored in Redux
    // This component just displays them from the store
  }, []);


  const getNotificationIcon = (type) => {
    switch (type) {
      case 'success': return 'checkmark-circle';
      case 'update': return 'sync-circle';
      case 'status': return 'information-circle';
      case 'warning': return 'warning';
      default: return 'notifications';
    }
  };

  const getNotificationColor = (type) => {
    switch (type) {
      case 'success': return '#10b981';
      case 'update': return '#3b82f6';
      case 'status': return '#8b5cf6';
      case 'warning': return '#f59e0b';
      default: return '#64748b';
    }
  };

  const handleMarkAsRead = (id) => {
    dispatch(markAsRead(id));
  };

  const handleClearAll = () => {
    dispatch(markAllAsRead());
  };

  const renderNotification = ({ item }) => {
    const color = getNotificationColor(item.type);
    const icon = getNotificationIcon(item.type);

    return (
      <TouchableOpacity
        style={[
          styles.notificationCard,
          !item.read && styles.unreadCard,
          I18nManager.isRTL && styles.notificationCardRTL,
        ]}
        onPress={() => handleMarkAsRead(item.id)}
      >
        <View style={[styles.iconContainer, { backgroundColor: color + '15' }]}>
          <Ionicons name={icon} size={24} color={color} />
        </View>
        <View style={styles.notificationContent}>
          <Text style={[styles.notificationTitle, I18nManager.isRTL && styles.textRTL]}>
            {item.title}
          </Text>
          <Text style={[styles.notificationMessage, I18nManager.isRTL && styles.textRTL]} numberOfLines={3}>
            {item.message}
          </Text>
          {item.scheduled_time && (
            <View style={styles.scheduledTimeContainer}>
              <Ionicons name="time-outline" size={14} color="#6366f1" />
              <Text style={styles.scheduledTimeText}>
                {new Date(item.scheduled_time).toLocaleString(undefined, {
                  month: 'short',
                  day: 'numeric',
                  hour: '2-digit',
                  minute: '2-digit',
                })}
              </Text>
            </View>
          )}
          <Text style={[styles.notificationTime, I18nManager.isRTL && styles.textRTL]}>
            {new Date(item.timestamp).toLocaleTimeString(undefined, {
              hour: '2-digit',
              minute: '2-digit',
            })}
          </Text>
        </View>
        {!item.read && <View style={styles.unreadDot} />}
      </TouchableOpacity>
    );
  };

  const renderEmpty = () => (
    <View style={styles.emptyState}>
      <Ionicons name="notifications-off-outline" size={64} color="#94a3b8" />
      <Text style={[styles.emptyTitle, I18nManager.isRTL && styles.textRTL]}>
        {t('notifications.noNotifications', 'No notifications')}
      </Text>
      <Text style={[styles.emptyText, I18nManager.isRTL && styles.textRTL]}>
        {t('notifications.noNotificationsDesc', 'You will see notifications here')}
      </Text>
    </View>
  );

  return (
    <SafeAreaView style={styles.container}>
      <FlatList
        data={notifications}
        keyExtractor={(item) => item.id.toString()}
        renderItem={renderNotification}
        contentContainerStyle={notifications.length === 0 ? styles.emptyContainer : styles.list}
        ListEmptyComponent={renderEmpty}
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
    padding: 16,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  notificationCard: {
    flexDirection: 'row',
    backgroundColor: 'white',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  notificationCardRTL: {
    flexDirection: 'row-reverse',
  },
  unreadCard: {
    borderLeftWidth: 3,
    borderLeftColor: '#2563eb',
  },
  iconContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: I18nManager.isRTL ? 0 : 12,
    marginLeft: I18nManager.isRTL ? 12 : 0,
  },
  notificationContent: {
    flex: 1,
  },
  notificationTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 4,
  },
  notificationMessage: {
    fontSize: 14,
    color: '#64748b',
    marginBottom: 6,
    lineHeight: 20,
  },
  notificationTime: {
    fontSize: 12,
    color: '#94a3b8',
  },
  textRTL: {
    textAlign: 'right',
    writingDirection: 'rtl',
  },
  unreadDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#2563eb',
    position: 'absolute',
    top: 16,
    right: I18nManager.isRTL ? undefined : 16,
    left: I18nManager.isRTL ? 16 : undefined,
  },
  emptyState: {
    alignItems: 'center',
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
  },
  scheduledTimeContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#eef2ff',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    marginTop: 6,
    marginBottom: 4,
    alignSelf: 'flex-start',
    gap: 4,
  },
  scheduledTimeText: {
    fontSize: 12,
    color: '#6366f1',
    fontWeight: '600',
  },
});
